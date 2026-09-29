"""Data loading, upload profiling, column mapping, and analytics aggregations."""

from __future__ import annotations

import io
import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
ACTIVE_PATH = DATA_DIR / "active_dataset.csv"
META_PATH = DATA_DIR / "active_meta.json"
ORIGINAL_META_PATH = DATA_DIR / "active_original_name.txt"

FILTER_COLUMNS = ("restaurant_branch", "order_source", "weather", "traffic", "weekend")

PREDICTION_FEATURES = [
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

# Controlled aliases only — no fuzzy guessing.
COLUMN_ALIASES: dict[str, list[str]] = {
    "order_id": ["order_id", "orderid", "order_number", "orderno", "id"],
    "datetime": [
        "datetime",
        "date_time",
        "order_datetime",
        "order_date",
        "timestamp",
        "order_time",
        "created_at",
    ],
    "order_source": [
        "order_source",
        "source",
        "channel",
        "order_channel",
        "platform",
        "order_platform",
    ],
    "restaurant_branch": [
        "restaurant_branch",
        "branch",
        "branch_name",
        "outlet",
        "store",
        "store_name",
        "location",
    ],
    "cuisine_type": ["cuisine_type", "cuisine", "food_type", "menu_type"],
    "num_items": ["num_items", "item_count", "items", "quantity", "no_of_items"],
    "distance_km": ["distance_km", "distance", "delivery_distance", "dist_km"],
    "traffic": ["traffic", "traffic_level", "traffic_condition", "congestion"],
    "weather": ["weather", "weather_condition", "weather_type"],
    "staff_count": ["staff_count", "staff", "employees", "workforce", "staff_strength"],
    "peak_hour": ["peak_hour", "is_peak", "peak", "peak_time"],
    "weekend": ["weekend", "is_weekend"],
    "prep_time_min": ["prep_time_min", "prep_time", "preparation_time", "cook_time"],
    "delivery_time_min": [
        "delivery_time_min",
        "delivery_time",
        "actual_delivery_time",
        "delivery_duration",
        "delivery_mins",
    ],
    "estimated_delivery_time_min": [
        "estimated_delivery_time_min",
        "estimated_delivery_time",
        "eta_min",
        "promised_delivery_time",
        "expected_delivery_time",
    ],
    "order_amount_rs": [
        "order_amount_rs",
        "order_amount",
        "revenue",
        "sales",
        "total_amount",
        "order_value",
        "amount",
        "bill_amount",
    ],
    "delay_status": ["delay_status", "status", "delivery_status", "order_status"],
    "discount_percent": ["discount_percent", "discount", "discount_pct"],
    "customer_type": ["customer_type", "customer_segment", "segment"],
    "customer_rating": ["customer_rating", "rating", "avg_rating"],
}

CAPABILITY_CHECKS = {
    "orders": ["order_id", "datetime", "order_source"],
    "branches": ["restaurant_branch"],
    "revenue": ["order_amount_rs"],
    "delivery": ["delivery_time_min"],
    "weather": ["weather"],
    "traffic": ["traffic"],
    "delays": ["delay_status"],
    "staff": ["staff_count"],
}


class DatasetNotReadyError(RuntimeError):
    """Raised when no active dataset has been uploaded."""


def _normalize_name(name: str) -> str:
    text = str(name).strip().lower()
    text = text.replace("-", "_").replace(" ", "_")
    text = re.sub(r"_+", "_", text)
    return text


def _read_meta() -> dict[str, Any] | None:
    if not META_PATH.exists():
        return None
    with open(META_PATH, encoding="utf-8") as f:
        return json.load(f)


def dataset_status() -> dict[str, Any]:
    meta = _read_meta()
    ready = bool(meta and ACTIVE_PATH.exists())
    if not ready:
        return {"ready": False, "prediction_available": False}
    out = {"ready": True, **meta}
    # Enrich older V1 meta files that lack capability flags.
    if "prediction_available" not in out and ACTIVE_PATH.exists():
        try:
            caps = build_capabilities(load_dataframe())
            out.update(
                {
                    "prediction_available": caps["prediction_available"],
                    "prediction_features_missing": caps["prediction_features_missing"],
                    "analytics_available": caps["analytics_available"],
                    "recommendations_available": caps["recommendations_available"],
                    "available_data": caps["available_data"],
                    "capabilities": caps,
                }
            )
        except Exception:  # noqa: BLE001
            out.setdefault("prediction_available", False)
    return out


def clear_dataframe_cache() -> None:
    load_dataframe.cache_clear()
    _chart_cache_clear()
    try:
        from backend.recommend import _cached_recommendations

        _cached_recommendations.cache_clear()
    except Exception:  # noqa: BLE001
        pass


def _chart_cache_clear() -> None:
    for fn in (
        _cached_order_source,
        _cached_revenue_weekly,
        _cached_delays,
        _cached_peak_hours,
        _cached_weather_traffic,
        _cached_branch_comparison,
        _cached_kpis,
        _cached_filter_options,
    ):
        fn.cache_clear()


def _filter_key(filters: dict[str, str | None]) -> tuple[str, ...]:
    return tuple(
        str(filters.get(col) or "All")
        for col in ("restaurant_branch", "order_source", "weather", "traffic", "weekend")
    )


def _has(df: pd.DataFrame, *cols: str) -> bool:
    return all(c in df.columns for c in cols)


def read_uploaded_file(filename: str, content: bytes) -> pd.DataFrame:
    """Read CSV / XLSX / JSON into a DataFrame."""
    name = filename.lower()
    if not content:
        raise ValueError("Uploaded file is empty.")

    try:
        if name.endswith(".csv"):
            df = pd.read_csv(io.BytesIO(content))
        elif name.endswith(".xlsx"):
            df = pd.read_excel(io.BytesIO(content), engine="openpyxl")
        elif name.endswith(".json"):
            try:
                df = pd.read_json(io.BytesIO(content))
            except ValueError:
                raw = json.loads(content.decode("utf-8"))
                if isinstance(raw, list):
                    df = pd.DataFrame(raw)
                elif isinstance(raw, dict):
                    # common shapes: {"data": [...]} or column-oriented dict
                    if "data" in raw and isinstance(raw["data"], list):
                        df = pd.DataFrame(raw["data"])
                    else:
                        df = pd.DataFrame(raw)
                else:
                    raise ValueError("JSON must be a list of records or an object.") from None
        else:
            raise ValueError("Unsupported file type. Please upload CSV, XLSX, or JSON.")
    except ValueError:
        raise
    except Exception as exc:  # noqa: BLE001
        raise ValueError(f"Could not read the uploaded file. Please check the format. ({exc})") from exc

    if df is None or df.empty:
        raise ValueError("Dataset is empty. Please upload a file with at least one row.")
    if len(df.columns) == 0:
        raise ValueError("Dataset has no usable columns.")
    return df


def map_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict[str, str]], list[str]]:
    """
    Map source columns to internal DeliverWise names using controlled aliases.
    Returns normalized frame, mapping records, and unused original columns.
    """
    normalized_to_original: dict[str, str] = {}
    for col in df.columns:
        normalized_to_original[_normalize_name(col)] = str(col)

    mapping_records: list[dict[str, str]] = []
    rename_map: dict[str, str] = {}
    used_originals: set[str] = set()

    for target, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            key = _normalize_name(alias)
            if key in normalized_to_original:
                original = normalized_to_original[key]
                if original in used_originals:
                    continue
                rename_map[original] = target
                used_originals.add(original)
                mapping_records.append(
                    {
                        "original": original,
                        "mapped_to": target,
                        "status": "Detected",
                    }
                )
                break

    out = df.rename(columns=rename_map).copy()
    # If both original and alias mapped to same name accidentally, keep first.
    out = out.loc[:, ~out.columns.duplicated()]
    unused = [c for c in df.columns if c not in used_originals]
    return out, mapping_records, unused


def derive_features(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict[str, str]]]:
    """Safely derive features only when source columns exist."""
    out = df.copy()
    derived: list[dict[str, str]] = []

    if "datetime" in out.columns:
        dt = pd.to_datetime(out["datetime"], errors="coerce")
        out["datetime"] = dt
        if "weekend" not in out.columns:
            out["weekend"] = dt.dt.dayofweek.isin([5, 6]).map({True: "Yes", False: "No"})
            derived.append(
                {"feature": "weekend", "source": "datetime", "status": "Derived"}
            )
        if "peak_hour" not in out.columns:
            # Lunch 12–15 and dinner 19–22 treated as peak (common restaurant pattern).
            hour = dt.dt.hour
            peak = hour.between(12, 14) | hour.between(19, 21)
            out["peak_hour"] = peak.map({True: "Yes", False: "No"})
            derived.append(
                {"feature": "peak_hour", "source": "datetime", "status": "Derived"}
            )

    if (
        "delay_status" not in out.columns
        and "delivery_time_min" in out.columns
        and "estimated_delivery_time_min" in out.columns
    ):
        actual = pd.to_numeric(out["delivery_time_min"], errors="coerce")
        estimated = pd.to_numeric(out["estimated_delivery_time_min"], errors="coerce")
        out["delay_status"] = (actual > estimated).map({True: "Delayed", False: "On Time"})
        derived.append(
            {
                "feature": "delay_status",
                "source": "delivery_time_min + estimated_delivery_time_min",
                "status": "Derived",
            }
        )

    # Normalize Yes/No style flags if present as bool/0/1
    for flag in ("weekend", "peak_hour"):
        if flag in out.columns:
            series = out[flag]
            if series.dtype == bool:
                out[flag] = series.map({True: "Yes", False: "No"})
            else:
                mapped = (
                    series.astype(str)
                    .str.strip()
                    .str.lower()
                    .replace(
                        {
                            "true": "Yes",
                            "false": "No",
                            "1": "Yes",
                            "0": "No",
                            "yes": "Yes",
                            "no": "No",
                        }
                    )
                )
                out[flag] = mapped

    if "delay_status" in out.columns:
        out["delay_status"] = out["delay_status"].astype(str).str.strip()
        # Map common variants
        out["delay_status"] = out["delay_status"].replace(
            {
                "delayed": "Delayed",
                "Delayed": "Delayed",
                "on time": "On Time",
                "On Time": "On Time",
                "ontime": "On Time",
                "on_time": "On Time",
            }
        )

    return out, derived


def profile_dataframe(df_raw: pd.DataFrame, df_norm: pd.DataFrame) -> dict[str, Any]:
    missing_by_col = df_raw.isna().sum()
    cols_with_missing = int((missing_by_col > 0).sum())
    total_missing_cells = int(missing_by_col.sum())
    duplicate_rows = int(df_raw.duplicated().sum())

    dtypes = {str(c): str(t) for c, t in df_raw.dtypes.items()}
    numeric_cols = df_raw.select_dtypes(include="number").columns.tolist()
    categorical_cols = [c for c in df_raw.columns if c not in numeric_cols]

    return {
        "rows": int(len(df_raw)),
        "columns": int(len(df_raw.columns)),
        "column_names": [str(c) for c in df_raw.columns],
        "dtypes": dtypes,
        "missing_columns": cols_with_missing,
        "missing_cells": total_missing_cells,
        "duplicate_rows": duplicate_rows,
        "numeric_columns": [str(c) for c in numeric_cols],
        "categorical_columns": [str(c) for c in categorical_cols],
        "normalized_columns": [str(c) for c in df_norm.columns],
    }


def build_capabilities(df: pd.DataFrame) -> dict[str, Any]:
    available_data = []
    labels = {
        "orders": "Order information",
        "branches": "Branch information",
        "revenue": "Revenue",
        "delivery": "Delivery information",
        "weather": "Weather",
        "traffic": "Traffic",
        "delays": "Delay information",
        "staff": "Staff information",
    }
    for key, cols in CAPABILITY_CHECKS.items():
        # Capability is available if ANY primary signal column exists
        # (orders needs at least one of the listed signals).
        ok = any(c in df.columns for c in cols)
        if key == "orders":
            ok = any(c in df.columns for c in cols)
        available_data.append({"key": key, "label": labels[key], "available": bool(ok)})

    present_pred = [f for f in PREDICTION_FEATURES if f in df.columns]
    missing_pred = [f for f in PREDICTION_FEATURES if f not in df.columns]
    prediction_available = len(missing_pred) == 0

    # Analytics usable if we have at least some core business columns
    analytics_available = any(
        c in df.columns
        for c in (
            "order_amount_rs",
            "order_source",
            "restaurant_branch",
            "delay_status",
            "delivery_time_min",
            "datetime",
        )
    )
    recommendations_available = analytics_available

    return {
        "available_data": available_data,
        "prediction_available": prediction_available,
        "prediction_features_present": present_pred,
        "prediction_features_missing": missing_pred,
        "analytics_available": analytics_available,
        "recommendations_available": recommendations_available,
        "report_available": analytics_available,
    }


def save_uploaded_dataset(filename: str, content: bytes) -> dict[str, Any]:
    """Validate, profile, map, derive, and activate an uploaded dataset."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    raw = read_uploaded_file(filename, content)
    mapped, mapping_records, unused_columns = map_columns(raw)
    normalized, derived_records = derive_features(mapped)

    # Must have at least one recognized business column
    recognized = {m["mapped_to"] for m in mapping_records} | {d["feature"] for d in derived_records}
    useful = recognized.intersection(
        {
            "order_id",
            "datetime",
            "order_source",
            "restaurant_branch",
            "order_amount_rs",
            "delivery_time_min",
            "delay_status",
            "weather",
            "traffic",
            *PREDICTION_FEATURES,
        }
    )
    if not useful:
        raise ValueError(
            "No usable restaurant columns were recognized. "
            "Please include fields such as branch, revenue/sales, order source, or delivery time."
        )

    profile = profile_dataframe(raw, normalized)
    capabilities = build_capabilities(normalized)

    # Persist original bytes for audit; normalized CSV for the app pipeline.
    suffix = Path(filename).suffix.lower() or ".bin"
    original_path = DATA_DIR / f"active_original{suffix}"
    original_path.write_bytes(content)
    ORIGINAL_META_PATH.write_text(filename, encoding="utf-8")
    normalized.to_csv(ACTIVE_PATH, index=False)

    unavailable = [
        {"feature": f, "status": "Unavailable"}
        for f in PREDICTION_FEATURES
        if f not in normalized.columns
    ]

    meta = {
        "filename": filename,
        "file_format": suffix.lstrip(".").upper() or "UNKNOWN",
        "file_size_bytes": int(len(content)),
        "rows": profile["rows"],
        "columns": profile["columns"],
        "status": "Ready for Analysis",
        "profile": profile,
        "mappings": mapping_records,
        "derived": derived_records,
        "unavailable_prediction_features": unavailable,
        "unused_columns": unused_columns,
        "capabilities": capabilities,
        "prediction_available": capabilities["prediction_available"],
        "prediction_features_missing": capabilities["prediction_features_missing"],
        "analytics_available": capabilities["analytics_available"],
        "recommendations_available": capabilities["recommendations_available"],
        "available_data": capabilities["available_data"],
    }
    with open(META_PATH, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    clear_dataframe_cache()
    load_dataframe()
    return meta


@lru_cache(maxsize=1)
def load_dataframe() -> pd.DataFrame:
    """Load the normalized active dataset once and cache it."""
    if not ACTIVE_PATH.exists():
        raise DatasetNotReadyError(
            "No dataset uploaded yet. Upload a file from the Home page to continue."
        )

    df = pd.read_csv(ACTIVE_PATH)

    if "datetime" in df.columns:
        df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce")
        df["hour"] = df["datetime"].dt.hour.fillna(0).astype("int16")
        week_start = df["datetime"] - pd.to_timedelta(df["datetime"].dt.dayofweek.fillna(0), unit="D")
        df["week"] = week_start.dt.strftime("%Y-%m-%d")

    if "delay_status" in df.columns:
        df["delay_status"] = df["delay_status"].astype(str).str.strip()
        df["is_delayed"] = df["delay_status"].eq("Delayed")
    else:
        df["is_delayed"] = False

    for col in (
        "order_source",
        "restaurant_branch",
        "weather",
        "traffic",
        "weekend",
        "peak_hour",
        "cuisine_type",
        "customer_type",
        "delay_status",
    ):
        if col in df.columns:
            df[col] = df[col].astype("category")

    for col in ("order_amount_rs", "delivery_time_min", "discount_percent", "staff_count", "num_items", "distance_km", "prep_time_min"):
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if "order_amount_rs" in df.columns:
        df["order_amount_rs"] = df["order_amount_rs"].fillna(0.0)
    if "discount_percent" in df.columns:
        df["discount_percent"] = df["discount_percent"].fillna(0.0)

    return df


def _apply_filters(df: pd.DataFrame, filters: dict[str, str | None]) -> pd.DataFrame:
    out = df
    for col in FILTER_COLUMNS:
        if col not in out.columns:
            continue
        value = filters.get(col)
        if value and str(value).lower() not in {"all", ""}:
            out = out[out[col].astype(str) == str(value)]
    return out


def _unavailable(message: str) -> dict[str, Any]:
    return {"available": False, "message": message, "labels": [], "values": []}


@lru_cache(maxsize=32)
def _cached_filter_options() -> dict[str, list[str]]:
    df = load_dataframe()
    options: dict[str, list[str]] = {"weekend": ["Yes", "No"]}
    for col in ("restaurant_branch", "order_source", "weather", "traffic"):
        if col in df.columns:
            options[col] = sorted(df[col].dropna().astype(str).unique().tolist())
        else:
            options[col] = []
    return options


def get_filter_options() -> dict[str, list[str]]:
    return _cached_filter_options()


@lru_cache(maxsize=8)
def _cached_kpis() -> dict[str, Any]:
    df = load_dataframe()
    result: dict[str, Any] = {
        "total_orders": int(len(df)),
        "available": {
            "total_orders": True,
            "total_revenue": "order_amount_rs" in df.columns,
            "avg_delivery_time_min": "delivery_time_min" in df.columns,
            "delay_percentage": "delay_status" in df.columns or "is_delayed" in df.columns,
            "avg_order_value": "order_amount_rs" in df.columns,
            "customer_rating": "customer_rating" in df.columns,
        },
    }
    if "order_amount_rs" in df.columns:
        result["total_revenue"] = round(float(df["order_amount_rs"].sum()), 2)
        result["avg_order_value"] = round(float(df["order_amount_rs"].mean()), 2)
    else:
        result["total_revenue"] = None
        result["avg_order_value"] = None

    if "delivery_time_min" in df.columns:
        result["avg_delivery_time_min"] = round(float(df["delivery_time_min"].mean()), 2)
    else:
        result["avg_delivery_time_min"] = None

    if "is_delayed" in df.columns:
        result["delay_percentage"] = round(float(df["is_delayed"].mean() * 100), 2)
    else:
        result["delay_percentage"] = None

    if "customer_rating" in df.columns:
        result["customer_rating"] = round(float(pd.to_numeric(df["customer_rating"], errors="coerce").mean()), 2)
    else:
        result["customer_rating"] = None

    if "datetime" in df.columns and df["datetime"].notna().any():
        result["period_start"] = str(df["datetime"].min())
        result["period_end"] = str(df["datetime"].max())
    else:
        result["period_start"] = None
        result["period_end"] = None

    return result


def compute_kpis() -> dict[str, Any]:
    return _cached_kpis()


@lru_cache(maxsize=64)
def _cached_order_source(key: tuple[str, ...]) -> dict[str, Any]:
    df = load_dataframe()
    if "order_source" not in df.columns:
        return _unavailable("Order source analysis unavailable because order source was not found in this dataset.")
    filters = dict(zip(FILTER_COLUMNS, key))
    df = _apply_filters(df, filters)
    counts = df["order_source"].astype(str).value_counts()
    return {"available": True, "labels": counts.index.tolist(), "values": counts.astype(int).tolist()}


def chart_order_source(filters: dict[str, str | None]) -> dict[str, Any]:
    return _cached_order_source(_filter_key(filters))


@lru_cache(maxsize=64)
def _cached_revenue_weekly(key: tuple[str, ...]) -> dict[str, Any]:
    df = load_dataframe()
    if "order_amount_rs" not in df.columns or "week" not in df.columns:
        return _unavailable("Revenue trend unavailable because revenue/date information was not found in this dataset.")
    filters = dict(zip(FILTER_COLUMNS, key))
    df = _apply_filters(df, filters)
    if df.empty:
        return {"available": True, "labels": [], "values": []}
    weekly = (
        df.groupby("week", observed=True, as_index=False)["order_amount_rs"]
        .sum()
        .sort_values("week")
    )
    return {
        "available": True,
        "labels": weekly["week"].tolist(),
        "values": weekly["order_amount_rs"].round(2).tolist(),
    }


def chart_revenue_weekly(filters: dict[str, str | None]) -> dict[str, Any]:
    return _cached_revenue_weekly(_filter_key(filters))


@lru_cache(maxsize=64)
def _cached_delays(key: tuple[str, ...]) -> dict[str, Any]:
    df = load_dataframe()
    if "delay_status" not in df.columns:
        return _unavailable("Delay analysis unavailable because delay status was not found in this dataset.")
    filters = dict(zip(FILTER_COLUMNS, key))
    df = _apply_filters(df, filters)
    counts = df["delay_status"].astype(str).value_counts()
    return {"available": True, "labels": counts.index.tolist(), "values": counts.astype(int).tolist()}


def chart_delays(filters: dict[str, str | None]) -> dict[str, Any]:
    return _cached_delays(_filter_key(filters))


@lru_cache(maxsize=64)
def _cached_peak_hours(key: tuple[str, ...]) -> dict[str, Any]:
    df = load_dataframe()
    if "hour" not in df.columns:
        return {
            "available": False,
            "message": "Peak-hour analysis unavailable because date/time information was not found in this dataset.",
            "labels": [],
            "order_counts": [],
            "delay_rates": [],
        }
    filters = dict(zip(FILTER_COLUMNS, key))
    df = _apply_filters(df, filters)
    if df.empty:
        return {"available": True, "labels": [], "order_counts": [], "delay_rates": []}
    id_col = "order_id" if "order_id" in df.columns else df.columns[0]
    grouped = (
        df.groupby("hour", observed=True)
        .agg(order_count=(id_col, "count"), delay_rate=("is_delayed", "mean"))
        .reset_index()
        .sort_values("hour")
    )
    return {
        "available": True,
        "labels": grouped["hour"].astype(int).tolist(),
        "order_counts": grouped["order_count"].astype(int).tolist(),
        "delay_rates": (grouped["delay_rate"] * 100).round(2).tolist(),
    }


def chart_peak_hours(filters: dict[str, str | None]) -> dict[str, Any]:
    return _cached_peak_hours(_filter_key(filters))


@lru_cache(maxsize=64)
def _cached_weather_traffic(key: tuple[str, ...]) -> dict[str, Any]:
    df = load_dataframe()
    if "delivery_time_min" not in df.columns:
        return {
            "available": False,
            "message": "Traffic & weather impact unavailable because delivery time was not found in this dataset.",
            "weather": {"labels": [], "avg_delivery_time_min": []},
            "traffic": {"labels": [], "avg_delivery_time_min": []},
        }
    filters = dict(zip(FILTER_COLUMNS, key))
    df = _apply_filters(df, filters)
    weather_labels: list[str] = []
    weather_vals: list[float] = []
    traffic_labels: list[str] = []
    traffic_vals: list[float] = []
    messages = []
    if "weather" in df.columns and not df.empty:
        weather = df.groupby("weather", observed=True)["delivery_time_min"].mean().sort_values(ascending=False)
        weather_labels = weather.index.astype(str).tolist()
        weather_vals = weather.round(2).tolist()
    else:
        messages.append("Weather information was not found.")
    if "traffic" in df.columns and not df.empty:
        traffic = df.groupby("traffic", observed=True)["delivery_time_min"].mean().sort_values(ascending=False)
        traffic_labels = traffic.index.astype(str).tolist()
        traffic_vals = traffic.round(2).tolist()
    else:
        messages.append("Traffic information was not found.")

    available = bool(weather_labels or traffic_labels)
    return {
        "available": available,
        "message": " ".join(messages) if not available else "",
        "weather": {"labels": weather_labels, "avg_delivery_time_min": weather_vals},
        "traffic": {"labels": traffic_labels, "avg_delivery_time_min": traffic_vals},
    }


def chart_weather_traffic_impact(filters: dict[str, str | None]) -> dict[str, Any]:
    return _cached_weather_traffic(_filter_key(filters))


@lru_cache(maxsize=64)
def _cached_branch_comparison(key: tuple[str, ...]) -> dict[str, Any]:
    df = load_dataframe()
    if "restaurant_branch" not in df.columns:
        return {
            "available": False,
            "message": "Branch comparison unavailable because branch information was not found in this dataset.",
            "labels": [],
            "orders": [],
            "revenue": [],
            "avg_delivery_time_min": [],
            "delay_percentage": [],
        }
    filters = dict(zip(FILTER_COLUMNS, key))
    df = _apply_filters(df, filters)
    if df.empty:
        return {
            "available": True,
            "labels": [],
            "orders": [],
            "revenue": [],
            "avg_delivery_time_min": [],
            "delay_percentage": [],
        }
    id_col = "order_id" if "order_id" in df.columns else df.columns[0]
    aggs: dict[str, tuple[str, str]] = {"orders": (id_col, "count")}
    if "order_amount_rs" in df.columns:
        aggs["revenue"] = ("order_amount_rs", "sum")
    if "delivery_time_min" in df.columns:
        aggs["avg_delivery"] = ("delivery_time_min", "mean")
    if "is_delayed" in df.columns:
        aggs["delay_pct"] = ("is_delayed", "mean")

    grouped = df.groupby("restaurant_branch", observed=True).agg(**aggs).reset_index().sort_values("restaurant_branch")
    return {
        "available": True,
        "labels": grouped["restaurant_branch"].astype(str).tolist(),
        "orders": grouped["orders"].astype(int).tolist() if "orders" in grouped else [],
        "revenue": grouped["revenue"].round(2).tolist() if "revenue" in grouped else [],
        "avg_delivery_time_min": grouped["avg_delivery"].round(2).tolist() if "avg_delivery" in grouped else [],
        "delay_percentage": (grouped["delay_pct"] * 100).round(2).tolist() if "delay_pct" in grouped else [],
    }


def chart_branch_comparison(filters: dict[str, str | None]) -> dict[str, Any]:
    return _cached_branch_comparison(_filter_key(filters))


def filtered_frame(filters: dict[str, str | None]) -> pd.DataFrame:
    return _apply_filters(load_dataframe(), filters)


def has_prediction_features() -> bool:
    status = dataset_status()
    return bool(status.get("prediction_available"))
