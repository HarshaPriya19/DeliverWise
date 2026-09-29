"""DeliverWise FastAPI application — APIs + static frontend."""

from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI, File, HTTPException, Query, UploadFile
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend import data as data_service
from backend import ml as ml_service
from backend import recommend as recommend_service
from backend import report as report_service

ROOT = Path(__file__).resolve().parents[1]
FRONTEND_DIR = ROOT / "frontend"

app = FastAPI(
    title="DeliverWise",
    description="AI-Powered Restaurant Analytics Platform",
    version="2.0.0",
)


@app.on_event("startup")
def warmup() -> None:
    """Warm dataset + model caches so the first user request is fast."""
    if data_service.ACTIVE_PATH.exists():
        try:
            data_service.load_dataframe()
            # Pre-compute unfiltered chart cache.
            empty = {
                "restaurant_branch": None,
                "order_source": None,
                "weather": None,
                "traffic": None,
            }
            data_service.compute_kpis()
            data_service.get_filter_options()
            data_service.chart_order_source(empty)
            data_service.chart_revenue_weekly(empty)
            data_service.chart_delays(empty)
            data_service.chart_peak_hours(empty)
            data_service.chart_weather_traffic_impact(empty)
            data_service.chart_branch_comparison(empty)
            recommend_service.generate_recommendations({**empty, "weekend": None})
        except data_service.DatasetNotReadyError:
            pass
    try:
        ml_service.get_metrics()
    except ml_service.ModelNotReadyError:
        pass


class PredictRequest(BaseModel):
    order_source: str
    restaurant_branch: str
    distance_km: float = Field(..., ge=0)
    weather: str
    traffic: str
    num_items: int = Field(..., ge=1)
    prep_time_min: float = Field(..., ge=0)
    peak_hour: str
    weekend: str
    staff_count: int = Field(..., ge=1)


def _chart_filters(
    restaurant_branch: Optional[str],
    order_source: Optional[str],
    weather: Optional[str],
    traffic: Optional[str],
) -> dict[str, str | None]:
    return {
        "restaurant_branch": restaurant_branch,
        "order_source": order_source,
        "weather": weather,
        "traffic": traffic,
    }


def _recommend_filters(
    restaurant_branch: Optional[str],
    weekend: Optional[str],
    weather: Optional[str],
    traffic: Optional[str],
    order_source: Optional[str],
) -> dict[str, str | None]:
    return {
        "restaurant_branch": restaurant_branch,
        "weekend": weekend,
        "weather": weather,
        "traffic": traffic,
        "order_source": order_source,
    }


def _require_dataset() -> None:
    if not data_service.dataset_status().get("ready"):
        raise HTTPException(
            status_code=409,
            detail="Upload a dataset from the Home page before using this feature.",
        )


@app.get("/api/dataset/status")
def api_dataset_status() -> dict[str, Any]:
    return data_service.dataset_status()


@app.post("/api/dataset/upload")
async def api_dataset_upload(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename.")
    lower = file.filename.lower()
    if not (lower.endswith(".csv") or lower.endswith(".xlsx") or lower.endswith(".json")):
        raise HTTPException(
            status_code=400,
            detail="Please upload a CSV, XLSX, or JSON file.",
        )
    content = await file.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    try:
        meta = data_service.save_uploaded_dataset(file.filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return {"ok": True, **meta}


@app.get("/api/dataset/profile")
def api_dataset_profile() -> dict[str, Any]:
    _require_dataset()
    status = data_service.dataset_status()
    return {
        "filename": status.get("filename"),
        "file_format": status.get("file_format"),
        "profile": status.get("profile"),
        "mappings": status.get("mappings", []),
        "derived": status.get("derived", []),
        "unavailable_prediction_features": status.get("unavailable_prediction_features", []),
        "available_data": status.get("available_data", []),
        "prediction_available": status.get("prediction_available", False),
        "prediction_features_missing": status.get("prediction_features_missing", []),
        "analytics_available": status.get("analytics_available", True),
        "recommendations_available": status.get("recommendations_available", True),
    }


@app.get("/api/kpis")
def api_kpis() -> dict[str, Any]:
    _require_dataset()
    try:
        return data_service.compute_kpis()
    except data_service.DatasetNotReadyError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/filters")
def api_filters() -> dict[str, Any]:
    _require_dataset()
    try:
        return data_service.get_filter_options()
    except data_service.DatasetNotReadyError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@app.get("/api/charts/order-source")
def api_chart_order_source(
    restaurant_branch: Optional[str] = Query(None),
    order_source: Optional[str] = Query(None),
    weather: Optional[str] = Query(None),
    traffic: Optional[str] = Query(None),
) -> dict[str, Any]:
    _require_dataset()
    return data_service.chart_order_source(
        _chart_filters(restaurant_branch, order_source, weather, traffic)
    )


@app.get("/api/charts/revenue")
def api_chart_revenue(
    restaurant_branch: Optional[str] = Query(None),
    order_source: Optional[str] = Query(None),
    weather: Optional[str] = Query(None),
    traffic: Optional[str] = Query(None),
) -> dict[str, Any]:
    _require_dataset()
    return data_service.chart_revenue_weekly(
        _chart_filters(restaurant_branch, order_source, weather, traffic)
    )


@app.get("/api/charts/delays")
def api_chart_delays(
    restaurant_branch: Optional[str] = Query(None),
    order_source: Optional[str] = Query(None),
    weather: Optional[str] = Query(None),
    traffic: Optional[str] = Query(None),
) -> dict[str, Any]:
    _require_dataset()
    return data_service.chart_delays(
        _chart_filters(restaurant_branch, order_source, weather, traffic)
    )


@app.get("/api/charts/peak-hours")
def api_chart_peak_hours(
    restaurant_branch: Optional[str] = Query(None),
    order_source: Optional[str] = Query(None),
    weather: Optional[str] = Query(None),
    traffic: Optional[str] = Query(None),
) -> dict[str, Any]:
    _require_dataset()
    return data_service.chart_peak_hours(
        _chart_filters(restaurant_branch, order_source, weather, traffic)
    )


@app.get("/api/charts/weather-impact")
def api_chart_weather_impact(
    restaurant_branch: Optional[str] = Query(None),
    order_source: Optional[str] = Query(None),
    weather: Optional[str] = Query(None),
    traffic: Optional[str] = Query(None),
) -> dict[str, Any]:
    _require_dataset()
    return data_service.chart_weather_traffic_impact(
        _chart_filters(restaurant_branch, order_source, weather, traffic)
    )


@app.get("/api/charts/branch-comparison")
def api_chart_branch_comparison(
    restaurant_branch: Optional[str] = Query(None),
    order_source: Optional[str] = Query(None),
    weather: Optional[str] = Query(None),
    traffic: Optional[str] = Query(None),
) -> dict[str, Any]:
    _require_dataset()
    return data_service.chart_branch_comparison(
        _chart_filters(restaurant_branch, order_source, weather, traffic)
    )


@app.post("/api/predict")
def api_predict(body: PredictRequest) -> dict[str, Any]:
    _require_dataset()
    availability = ml_service.prediction_feature_availability()
    if not availability["available"]:
        raise HTTPException(
            status_code=409,
            detail=availability.get("message")
            or "Prediction is unavailable for the current dataset.",
        )
    try:
        return ml_service.predict_delay(body.model_dump())
    except ml_service.ModelNotReadyError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@app.get("/api/predict/availability")
def api_predict_availability() -> dict[str, Any]:
    _require_dataset()
    return ml_service.prediction_feature_availability()


@app.get("/api/recommend")
def api_recommend(
    restaurant_branch: Optional[str] = Query(None),
    weekend: Optional[str] = Query(None),
    weather: Optional[str] = Query(None),
    traffic: Optional[str] = Query(None),
    order_source: Optional[str] = Query(None),
) -> dict[str, Any]:
    _require_dataset()
    tips = recommend_service.generate_recommendations(
        _recommend_filters(restaurant_branch, weekend, weather, traffic, order_source)
    )
    return {"recommendations": tips, "count": len(tips)}


@app.get("/api/report/pdf")
def api_report_pdf() -> Response:
    _require_dataset()
    try:
        pdf_bytes = report_service.build_report_pdf()
    except data_service.DatasetNotReadyError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    except Exception as exc:  # noqa: BLE001
        raise HTTPException(status_code=500, detail=f"Could not generate report: {exc}") from exc
    filename = "DeliverWise_Executive_Report.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@app.get("/")
def home_page() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/{page_name}.html")
def html_page(page_name: str) -> FileResponse:
    allowed = {"index", "analytics", "predict", "recommend", "report"}
    if page_name not in allowed:
        raise HTTPException(status_code=404, detail="Page not found")
    return FileResponse(FRONTEND_DIR / f"{page_name}.html")


app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")
