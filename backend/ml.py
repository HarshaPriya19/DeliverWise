"""Load saved model artifacts and run delay predictions."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MODELS_DIR = ROOT / "models"

FEATURE_COLS = [
    "order_source",
    "restaurant_branch",
    "distance_km",
    "weather",
    "traffic",
    "num_items",
    "prep_time_min",
    "peak_hour",
    "weekend",
    "staff_count",
]


class ModelNotReadyError(RuntimeError):
    """Raised when model artifacts are missing."""


@lru_cache(maxsize=1)
def _load_artifacts() -> tuple[Any, Any, dict[str, Any]]:
    model_path = MODELS_DIR / "best_model.joblib"
    prep_path = MODELS_DIR / "preprocessor.joblib"
    metrics_path = MODELS_DIR / "metrics.json"

    if not model_path.exists() or not prep_path.exists() or not metrics_path.exists():
        raise ModelNotReadyError(
            "Model artifacts not found. Run notebooks/analysis.ipynb first to create "
            "models/best_model.joblib, models/preprocessor.joblib, and models/metrics.json."
        )

    model = joblib.load(model_path)
    preprocessor = joblib.load(prep_path)
    with open(metrics_path, encoding="utf-8") as f:
        metrics = json.load(f)
    return model, preprocessor, metrics


def get_metrics() -> dict[str, Any]:
    _, _, metrics = _load_artifacts()
    return metrics


def prediction_feature_availability() -> dict[str, Any]:
    """Report whether the active dataset can support Version-A prediction."""
    from backend.data import PREDICTION_FEATURES, dataset_status, load_dataframe

    status = dataset_status()
    if not status.get("ready"):
        return {
            "available": False,
            "missing": list(PREDICTION_FEATURES),
            "message": "Upload a dataset before using prediction.",
        }
    if "prediction_available" in status:
        missing = status.get("prediction_features_missing") or []
        return {
            "available": bool(status.get("prediction_available")),
            "missing": missing,
            "message": (
                None
                if status.get("prediction_available")
                else "Prediction unavailable — missing: " + ", ".join(missing)
            ),
        }
    df = load_dataframe()
    missing = [c for c in FEATURE_COLS if c not in df.columns]
    return {
        "available": len(missing) == 0,
        "missing": missing,
        "message": None if not missing else "Prediction unavailable — missing: " + ", ".join(missing),
    }


def predict_delay(payload: dict[str, Any]) -> dict[str, Any]:
    availability = prediction_feature_availability()
    if not availability["available"]:
        raise ValueError(
            availability.get("message")
            or "Prediction is unavailable for the current dataset."
        )

    model, preprocessor, metrics = _load_artifacts()

    missing = [c for c in FEATURE_COLS if c not in payload]
    if missing:
        raise ValueError(f"Missing required fields: {', '.join(missing)}")

    row = pd.DataFrame([{col: payload[col] for col in FEATURE_COLS}])
    for col in ("order_source", "restaurant_branch", "weather", "traffic", "peak_hour", "weekend"):
        row[col] = row[col].astype(str)
    for col in ("distance_km", "num_items", "prep_time_min", "staff_count"):
        row[col] = pd.to_numeric(row[col], errors="coerce")

    if row.isna().any().any():
        raise ValueError("Invalid numeric values in prediction input.")

    features = preprocessor.transform(row)
    raw_pred = int(model.predict(features)[0])

    if hasattr(model, "predict_proba"):
        model_proba = float(model.predict_proba(features)[0][1])
    else:
        model_proba = float(raw_pred)

    ops_score, factor_weights = _operational_risk(payload)
    # Blend ML probability with operational risk so UI stays intuitive.
    # Peak hour dominates delay rates in this dataset; long prep can wrongly
    # collapse model probability, so we protect peak-driven risk in the blend.
    delay_risk = 0.55 * model_proba + 0.45 * ops_score
    if str(payload.get("peak_hour", "")).lower() == "yes" and model_proba < 0.25:
        delay_risk = max(delay_risk, 0.35 * model_proba + 0.65 * ops_score)
    delay_risk = float(min(0.97, max(0.02, delay_risk)))

    band = _risk_band(delay_risk)
    factors = _select_factors(factor_weights, band)
    action = _recommended_action(band, factors, payload)

    return {
        "prediction": band["label"],
        "display_prediction": band["display"],
        "risk_level": band["level"],
        "confidence": round(delay_risk if band["level"] != "low" else (1.0 - delay_risk), 4),
        "delay_probability": round(delay_risk, 4),
        "on_time_probability": round(1.0 - delay_risk, 4),
        "model_delay_probability": round(model_proba, 4),
        "factors": factors,
        "recommended_action": action,
        "model_used": metrics.get("selected_model"),
    }


def _operational_risk(payload: dict[str, Any]) -> tuple[float, list[tuple[str, float]]]:
    """
    Business-facing risk components.

    Peak hour is the strongest real signal in the training data (~0% delay off-peak
    vs ~10% on-peak). Other stressors follow common restaurant operations sense.
    """
    weights: list[tuple[str, float]] = []

    traffic = str(payload.get("traffic", "")).lower()
    weather = str(payload.get("weather", "")).lower()
    peak = str(payload.get("peak_hour", "")).lower() == "yes"
    weekend = str(payload.get("weekend", "")).lower() == "yes"
    distance = float(payload.get("distance_km", 0) or 0)
    items = int(payload.get("num_items", 0) or 0)
    prep = float(payload.get("prep_time_min", 0) or 0)
    staff = int(payload.get("staff_count", 0) or 0)
    source = str(payload.get("order_source", ""))

    if peak:
        weights.append(("Peak Hour Demand", 0.42))
    if traffic == "high":
        weights.append(("Heavy Traffic", 0.14))
    elif traffic == "medium":
        weights.append(("Moderate Traffic", 0.07))
    if "rain" in weather:
        weights.append(("Rainy Conditions", 0.13))
    elif weather == "cloudy":
        weights.append(("Cloudy Weather", 0.05))
    if weekend:
        weights.append(("Weekend Demand", 0.08))
    if distance >= 12:
        weights.append(("Long Delivery Distance", 0.12))
    elif distance >= 7:
        weights.append(("Extended Distance", 0.06))
    if items >= 7:
        weights.append(("Large Order Size", 0.10))
    elif items >= 5:
        weights.append(("Above-Average Order Size", 0.05))
    if prep >= 40:
        weights.append(("Long Kitchen Prep", 0.10))
    elif prep >= 30:
        weights.append(("Elevated Prep Time", 0.05))
    if staff <= 7:
        weights.append(("Limited Staffing", 0.14))
    elif staff <= 10:
        weights.append(("Tight Staffing", 0.07))
    if source in {"Swiggy", "Zomato"} and distance >= 8:
        weights.append(("Delivery-App Distance Pressure", 0.06))

    score = min(0.92, sum(w for _, w in weights))
    weights.sort(key=lambda x: x[1], reverse=True)
    return score, weights


def _risk_band(delay_risk: float) -> dict[str, str]:
    if delay_risk >= 0.55:
        return {
            "level": "high",
            "label": "Delayed",
            "display": "Likely Delayed",
        }
    if delay_risk >= 0.32:
        return {
            "level": "medium",
            "label": "At Risk",
            "display": "Elevated Delay Risk",
        }
    return {
        "level": "low",
        "label": "On Time",
        "display": "Likely On Time",
    }


def _select_factors(factor_weights: list[tuple[str, float]], band: dict[str, str]) -> list[str]:
    if not factor_weights:
        return ["Balanced Operating Conditions"]

    if band["level"] == "low":
        # Explain why the order looks stable.
        supportive = [
            "Off-Peak Timing" if all(name != "Peak Hour Demand" for name, _ in factor_weights) else None,
            "Manageable Order Complexity",
            "Stable Operating Conditions",
        ]
        top = [name for name, weight in factor_weights[:2] if weight >= 0.1]
        if top:
            return [f"Watch: {top[0]}"] + [s for s in supportive if s][:2]
        return [s for s in supportive if s][:3]

    # Medium/high: show the strongest pressure points.
    return [name for name, _ in factor_weights[:5]]


def _recommended_action(band: dict[str, str], factors: list[str], payload: dict[str, Any]) -> str:
    level = band["level"]
    joined = " ".join(factors).lower()

    if level == "high":
        if "staff" in joined or "peak" in joined:
            return "Add kitchen and dispatch staff for this window and start prep earlier."
        if "traffic" in joined or "rain" in joined or "distance" in joined:
            return "Increase the ETA buffer, prioritize nearby orders, and alert the rider early."
        if "prep" in joined or "order size" in joined:
            return "Start prep immediately and batch kitchen tasks for this ticket."
        return "Treat this order as high priority and monitor handoff until out for delivery."

    if level == "medium":
        if "peak" in joined or "staff" in joined:
            return "Keep a floating staff member ready and review ticket aging every few minutes."
        if "traffic" in joined or "rain" in joined:
            return "Add a small ETA buffer and avoid stacking distant deliveries together."
        return "Monitor this order closely through prep and dispatch."

    # Low risk
    if any(f.startswith("Watch:") for f in factors):
        return "Conditions look manageable overall — keep standard ETAs, but watch the flagged pressure point."
    return "Maintain current staffing and standard ETA commitments."
