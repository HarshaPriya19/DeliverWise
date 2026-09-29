"""Executive PDF report generation for the active dataset.

Layout is flowable-based (ReportLab platypus). Do not use absolute positioning
for body content — that causes overlap and orphaned headings.
"""

from __future__ import annotations

from datetime import datetime
from io import BytesIO
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas as pdfcanvas
from reportlab.platypus import (
    CondPageBreak,
    HRFlowable,
    Image,
    KeepTogether,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from backend import data as data_service
from backend import recommend as recommend_service

NAVY = colors.HexColor("#1B2430")
MUTED = colors.HexColor("#6F6A63")
GOLD = colors.HexColor("#B8956C")
LINE = colors.HexColor("#E6E0D6")
IVORY = colors.HexColor("#FAF7F2")
BLUE = colors.HexColor("#4A6FA5")
WARN_BG = colors.HexColor("#F8F3EB")
INFO_BG = colors.HexColor("#EEF2F7")
SOFT_RED = colors.HexColor("#F7F0F0")
OK_BG = colors.HexColor("#EEF3EF")
DANGER_EDGE = colors.HexColor("#A65D5D")
WARN_EDGE = colors.HexColor("#B8956C")
INFO_EDGE = colors.HexColor("#4A6FA5")
OK_EDGE = colors.HexColor("#5F8F6B")

MPL_NAVY = "#1B2430"
MPL_BLUE = "#4A6FA5"
MPL_GOLD = "#B8956C"
MPL_MUTED = "#6F6A63"
MPL_GRID = "#E6E0D6"

PAGE_W, PAGE_H = A4
CONTENT_W = 174 * mm
_FONTS_READY = False
_CURRENCY_PREFIX = "INR "


# ---------------------------------------------------------------------------
# Fonts / formatting helpers (unchanged data semantics)
# ---------------------------------------------------------------------------

def _register_fonts() -> None:
    global _FONTS_READY, _CURRENCY_PREFIX
    if _FONTS_READY:
        return
    candidates = [
        (Path(r"C:\Windows\Fonts\arial.ttf"), Path(r"C:\Windows\Fonts\arialbd.ttf")),
        (
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        ),
        (
            Path("/System/Library/Fonts/Supplemental/Arial.ttf"),
            Path("/System/Library/Fonts/Supplemental/Arial Bold.ttf"),
        ),
    ]
    for regular, bold in candidates:
        if regular.exists() and bold.exists():
            try:
                pdfmetrics.registerFont(TTFont("DWSans", str(regular)))
                pdfmetrics.registerFont(TTFont("DWSans-Bold", str(bold)))
                _CURRENCY_PREFIX = "₹"
                _FONTS_READY = True
                return
            except Exception:  # noqa: BLE001
                continue
    _CURRENCY_PREFIX = "INR "
    _FONTS_READY = True


def _font(regular: bool = True) -> str:
    _register_fonts()
    names = set(pdfmetrics.getRegisteredFontNames())
    if regular:
        return "DWSans" if "DWSans" in names else "Helvetica"
    return "DWSans-Bold" if "DWSans-Bold" in names else "Helvetica-Bold"


def _money(value: float | None) -> str:
    if value is None:
        return "Not available"
    _register_fonts()
    return f"{_CURRENCY_PREFIX}{value:,.0f}"


def _pct(value: float | None) -> str:
    if value is None:
        return "Not available"
    return f"{value:.1f}%"


def _num(value: float | None, suffix: str = "", digits: int = 1) -> str:
    if value is None:
        return "Not available"
    return f"{value:,.{digits}f}{suffix}"


def _fmt_period(start: str | None, end: str | None) -> str | None:
    if not start or not end:
        return None
    try:
        s = datetime.fromisoformat(str(start).replace("Z", ""))
        e = datetime.fromisoformat(str(end).replace("Z", ""))
        return f"{s.strftime('%d %b %Y')} to {e.strftime('%d %b %Y')}"
    except Exception:  # noqa: BLE001
        return f"{start} to {end}"


def _empty_filters() -> dict[str, str | None]:
    return {
        "restaurant_branch": None,
        "order_source": None,
        "weather": None,
        "traffic": None,
        "weekend": None,
    }


def _styles() -> dict[str, ParagraphStyle]:
    base = getSampleStyleSheet()
    body = _font(True)
    bold = _font(False)
    return {
        "cover_brand": ParagraphStyle(
            "CoverBrand",
            parent=base["Normal"],
            fontName=bold,
            fontSize=40,
            textColor=NAVY,
            alignment=TA_CENTER,
            spaceAfter=12,
            leading=42,
        ),
        "cover_title": ParagraphStyle(
            "CoverTitle",
            parent=base["Normal"],
            fontName=bold,
            fontSize=20,
            textColor=NAVY,
            alignment=TA_CENTER,
            leading=24,
            spaceAfter=8,
        ),
        "cover_sub": ParagraphStyle(
            "CoverSub",
            parent=base["Normal"],
            fontName=body,
            fontSize=14,
            textColor=GOLD,
            alignment=TA_CENTER,
            spaceAfter=18,
        ),
        "cover_meta": ParagraphStyle(
            "CoverMeta",
            parent=base["Normal"],
            fontName=body,
            fontSize=12,
            textColor=MUTED,
            alignment=TA_CENTER,
            leading=17,
            spaceAfter=4,
        ),
        "h1": ParagraphStyle(
            "DWH1",
            parent=base["Heading1"],
            fontName=bold,
            fontSize=18,
            textColor=NAVY,
            spaceBefore=2,
            spaceAfter=6,
            keepWithNext=True,
        ),
        "h2": ParagraphStyle(
            "DWH2",
            parent=base["Heading2"],
            fontName=bold,
            fontSize=14,
            textColor=NAVY,
            spaceBefore=8,
            spaceAfter=5,
            keepWithNext=True,
        ),
        "body": ParagraphStyle(
            "DWBody",
            parent=base["BodyText"],
            fontName=body,
            fontSize=12,
            textColor=MUTED,
            leading=15,
            spaceAfter=5,
        ),
        "meta": ParagraphStyle(
            "DWMeta",
            parent=base["BodyText"],
            fontName=body,
            fontSize=11,
            textColor=MUTED,
            leading=13,
            spaceAfter=6,
        ),
        "bullet": ParagraphStyle(
            "DWBullet",
            parent=base["BodyText"],
            fontName=body,
            fontSize=11.5,
            textColor=MUTED,
            leading=14,
            leftIndent=6,
            spaceAfter=4,
        ),
        "takeaway": ParagraphStyle(
            "DWTakeaway",
            parent=base["BodyText"],
            fontName=body,
            fontSize=12,
            textColor=NAVY,
            leading=15,
            spaceAfter=5,
        ),
        "kpi_label": ParagraphStyle(
            "DWKpiLabel",
            parent=base["Normal"],
            fontName=body,
            fontSize=10,
            textColor=MUTED,
            alignment=TA_CENTER,
        ),
        "kpi_value": ParagraphStyle(
            "DWKpiValue",
            parent=base["Normal"],
            fontName=bold,
            fontSize=14,
            textColor=NAVY,
            alignment=TA_CENTER,
        ),
        "chart_title": ParagraphStyle(
            "DWChartTitle",
            parent=base["Normal"],
            fontName=bold,
            fontSize=13,
            textColor=NAVY,
            spaceAfter=4,
            keepWithNext=True,
        ),
        "chart_insight": ParagraphStyle(
            "DWChartInsight",
            parent=base["Normal"],
            fontName=body,
            fontSize=11,
            textColor=MUTED,
            leading=13,
            spaceBefore=3,
            spaceAfter=8,
        ),
        "card_title": ParagraphStyle(
            "DWCardTitle",
            parent=base["Normal"],
            fontName=bold,
            fontSize=13,
            textColor=NAVY,
            leading=15,
            spaceAfter=3,
            keepWithNext=True,
        ),
        "card_body": ParagraphStyle(
            "DWCardBody",
            parent=base["Normal"],
            fontName=body,
            fontSize=11.5,
            textColor=MUTED,
            leading=14,
            spaceAfter=3,
        ),
        "card_stat": ParagraphStyle(
            "DWCardStat",
            parent=base["Normal"],
            fontName=body,
            fontSize=10.5,
            textColor=NAVY,
            leading=13,
        ),
        "priority": ParagraphStyle(
            "DWPriority",
            parent=base["Normal"],
            fontName=bold,
            fontSize=9,
            textColor=colors.white,
            alignment=TA_CENTER,
        ),
        "priority_line": ParagraphStyle(
            "DWPriorityLine",
            parent=base["Normal"],
            fontName=bold,
            fontSize=10.5,
            textColor=GOLD,
            spaceAfter=3,
        ),
        "bucket_h": ParagraphStyle(
            "DWBucketH",
            parent=base["Normal"],
            fontName=bold,
            fontSize=11,
            textColor=NAVY,
            spaceBefore=0,
            spaceAfter=2,
            keepWithNext=True,
        ),
        "action_title": ParagraphStyle(
            "DWActionTitle",
            parent=base["Normal"],
            fontName=bold,
            fontSize=13,
            textColor=NAVY,
            leading=15,
            spaceAfter=2,
            keepWithNext=True,
        ),
        "action_body": ParagraphStyle(
            "DWActionBody",
            parent=base["Normal"],
            fontName=body,
            fontSize=11.5,
            textColor=MUTED,
            leading=14,
            spaceAfter=8,
        ),
    }


def _rule() -> HRFlowable:
    return HRFlowable(
        width="100%",
        thickness=1.2,
        color=GOLD,
        spaceBefore=2,
        spaceAfter=8,
    )


# ---------------------------------------------------------------------------
# Cover (dedicated page)
# ---------------------------------------------------------------------------

def _cover_page(
    status: dict[str, Any],
    kpis: dict[str, Any],
    generated: str,
    styles: dict[str, ParagraphStyle],
) -> list[Any]:
    filename = status.get("filename", "Uploaded dataset")
    rows = int(status.get("rows") or kpis.get("total_orders") or 0)
    period = _fmt_period(kpis.get("period_start"), kpis.get("period_end"))

    meta_lines = [
        f"<b>Dataset</b><br/>{filename}",
        f"<b>Records analyzed</b><br/>{rows:,}",
        f"<b>Report generated</b><br/>{generated}",
    ]
    if period:
        meta_lines.insert(1, f"<b>Analysis period</b><br/>{period}")

    meta_paras = [Paragraph(line, styles["cover_meta"]) for line in meta_lines]
    # Two-column meta grid for balance
    cells = meta_paras + ([""] if len(meta_paras) % 2 else [])
    rows_meta = []
    for i in range(0, len(cells), 2):
        rows_meta.append([cells[i], cells[i + 1] if i + 1 < len(cells) else ""])

    meta_table = Table(rows_meta, colWidths=[CONTENT_W / 2 - 4 * mm, CONTENT_W / 2 - 4 * mm])
    meta_table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 8),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("BOX", (0, 0), (0, -1), 0.4, LINE),
                ("BOX", (1, 0), (1, -1), 0.4, LINE),
                ("BACKGROUND", (0, 0), (-1, -1), IVORY),
            ]
        )
    )

    # Vertical centering via top spacer — cover is alone on the page.
    cover = [
        Spacer(1, 42 * mm),
        Paragraph("DELIVERWISE", styles["cover_brand"]),
        _rule(),
        Spacer(1, 8),
        Paragraph("Restaurant Performance &amp; Intelligence Report", styles["cover_title"]),
        Paragraph("Executive Decision Report", styles["cover_sub"]),
        Spacer(1, 16),
        meta_table,
    ]
    return [KeepTogether(cover), PageBreak()]


# ---------------------------------------------------------------------------
# Data-driven narrative helpers (same metrics as before)
# ---------------------------------------------------------------------------

def _build_takeaways(
    kpis: dict[str, Any],
    order_source: dict[str, Any],
    delays: dict[str, Any],
    peak: dict[str, Any],
    branch: dict[str, Any],
    weather_impact: dict[str, Any],
    delay_by_traffic: dict[str, Any],
    tips: list[dict[str, Any]],
) -> list[str]:
    items: list[str] = []

    orders = kpis.get("total_orders")
    if orders is not None:
        parts = [f"Dataset covers {int(orders):,} orders"]
        if kpis.get("total_revenue") is not None:
            parts.append(f"generating {_money(kpis['total_revenue'])} in revenue")
        if kpis.get("delay_percentage") is not None:
            parts.append(f"with an overall delay rate of {_pct(kpis['delay_percentage'])}")
        items.append("; ".join(parts) + ".")

    if order_source.get("available") and order_source.get("labels") and order_source.get("values"):
        total = sum(order_source["values"]) or 1
        top = order_source["labels"][0]
        share = order_source["values"][0] / total * 100
        items.append(
            f"{top} is the leading order channel at {share:.1f}% of orders "
            f"({order_source['values'][0]:,} of {total:,})."
        )

    if branch.get("available") and branch.get("labels") and branch.get("delay_percentage"):
        worst_i = max(range(len(branch["labels"])), key=lambda i: branch["delay_percentage"][i])
        best_i = min(range(len(branch["labels"])), key=lambda i: branch["delay_percentage"][i])
        if branch["delay_percentage"][worst_i] - branch["delay_percentage"][best_i] >= 1:
            items.append(
                f"{branch['labels'][worst_i]} shows the highest branch delay rate "
                f"({branch['delay_percentage'][worst_i]:.1f}%) versus "
                f"{branch['labels'][best_i]} at {branch['delay_percentage'][best_i]:.1f}%."
            )

    if peak.get("available") and peak.get("labels") and peak.get("order_counts"):
        idx = max(range(len(peak["order_counts"])), key=lambda i: peak["order_counts"][i])
        msg = (
            f"Peak order volume occurs around {peak['labels'][idx]}:00 "
            f"({peak['order_counts'][idx]:,} orders"
        )
        if peak.get("delay_rates"):
            msg += f", delay rate {peak['delay_rates'][idx]:.1f}%"
        items.append(msg + ").")

    weather = (weather_impact.get("weather") or {}) if weather_impact.get("available") else {}
    if weather.get("labels") and weather.get("avg_delivery_time_min"):
        w_i = max(
            range(len(weather["avg_delivery_time_min"])),
            key=lambda i: weather["avg_delivery_time_min"][i],
        )
        items.append(
            f"Longest average delivery times occur in {weather['labels'][w_i]} weather "
            f"({weather['avg_delivery_time_min'][w_i]:.1f} min)."
        )

    if delay_by_traffic.get("available") and delay_by_traffic.get("labels"):
        t_i = max(
            range(len(delay_by_traffic["values"])),
            key=lambda i: delay_by_traffic["values"][i],
        )
        items.append(
            f"Delay rate is highest under {delay_by_traffic['labels'][t_i]} traffic "
            f"({delay_by_traffic['values'][t_i]:.1f}%)."
        )

    for tip in tips:
        if len(items) >= 5:
            break
        if tip.get("rule") in {"empty_filter", "limited_schema"}:
            continue
        title = tip.get("title")
        stat = tip.get("stat")
        if title and stat:
            candidate = f"{title}: {stat}"
            if candidate not in items and len(candidate) < 220:
                items.append(candidate)

    return items[:5]


def _delay_rate_by_traffic() -> dict[str, Any]:
    try:
        df = data_service.load_dataframe()
    except data_service.DatasetNotReadyError:
        return {"available": False, "labels": [], "values": []}
    if "traffic" not in df.columns or "is_delayed" not in df.columns:
        return {
            "available": False,
            "message": "Delay rate by traffic unavailable for this dataset.",
            "labels": [],
            "values": [],
        }
    grouped = (
        df.groupby("traffic", observed=True)["is_delayed"]
        .mean()
        .sort_values(ascending=False)
    )
    return {
        "available": True,
        "labels": grouped.index.astype(str).tolist(),
        "values": (grouped * 100).round(2).tolist(),
    }


def _priority_label(rule: str | None) -> str:
    if rule in {"traffic_delay", "rain_delivery", "branch_gap"}:
        return "High"
    if rule in {"peak_staffing", "weekend_demand", "filter_context"}:
        return "Medium"
    return "Low"


def _priority_colors(priority: str) -> tuple[Any, Any]:
    if priority == "High":
        return SOFT_RED, DANGER_EDGE
    if priority == "Medium":
        return WARN_BG, WARN_EDGE
    return OK_BG, OK_EDGE


def _horizon_for_rule(rule: str | None) -> str:
    if rule in {"traffic_delay", "rain_delivery", "branch_gap"}:
        return "Immediate"
    if rule in {"peak_staffing", "weekend_demand", "filter_context"}:
        return "Short-Term"
    return "Ongoing"


# ---------------------------------------------------------------------------
# Charts — stacked full-width blocks (title + image + insight kept together)
# ---------------------------------------------------------------------------

def _style_axes(ax: Any, title: str) -> None:
    ax.set_title(title, fontsize=11, color=MPL_NAVY, fontweight="bold", pad=8)
    ax.tick_params(colors=MPL_MUTED, labelsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(MPL_GRID)
    ax.spines["bottom"].set_color(MPL_GRID)
    ax.grid(axis="y", color=MPL_GRID, linewidth=0.6, alpha=0.8)


def _mpl_fig_to_image(fig: plt.Figure, width_mm: float = 165, height_mm: float = 70) -> Image:
    buf = BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return Image(buf, width=width_mm * mm, height=height_mm * mm)


def _chart_revenue(revenue: dict[str, Any]) -> tuple[Image | None, str]:
    if not revenue.get("available") or not revenue.get("labels"):
        return None, revenue.get("message") or "Revenue trend unavailable."
    labels = list(revenue["labels"])
    values = list(revenue["values"])
    if len(labels) > 24:
        step = max(1, len(labels) // 20)
        labels, values = labels[::step], values[::step]
    fig, ax = plt.subplots(figsize=(8.0, 3.2))
    ax.plot(labels, values, color=MPL_BLUE, linewidth=2.0, marker="o", markersize=3)
    ax.fill_between(range(len(values)), values, color=MPL_BLUE, alpha=0.12)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=30, ha="right")
    _style_axes(ax, "")
    ax.set_ylabel("Revenue", fontsize=9, color=MPL_MUTED)
    fig.tight_layout()
    peak_i = max(range(len(values)), key=lambda i: values[i]) if values else 0
    insight = (
        f"Highest weekly revenue in this view: {_money(float(values[peak_i]))} ({labels[peak_i]})."
        if values
        else ""
    )
    return _mpl_fig_to_image(fig), insight


def _chart_branch(branch: dict[str, Any]) -> tuple[Image | None, str]:
    if not branch.get("available") or not branch.get("labels") or not branch.get("orders"):
        return None, branch.get("message") or "Branch performance unavailable."
    labels = branch["labels"]
    orders = branch["orders"]
    delays = branch.get("delay_percentage") or []
    fig, ax = plt.subplots(figsize=(8.0, 3.2))
    x = range(len(labels))
    ax.bar(x, orders, color=MPL_BLUE, width=0.55)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels, fontsize=8)
    _style_axes(ax, "")
    ax.set_ylabel("Orders", fontsize=9, color=MPL_MUTED)
    if delays and len(delays) == len(labels):
        ax2 = ax.twinx()
        ax2.plot(list(x), delays, color=MPL_GOLD, marker="o", linewidth=2)
        ax2.set_ylabel("Delay %", fontsize=9, color=MPL_MUTED)
        ax2.spines["top"].set_visible(False)
        ax2.tick_params(colors=MPL_MUTED, labelsize=8)
        worst = max(range(len(delays)), key=lambda i: delays[i])
        insight = (
            f"{labels[worst]} has the highest delay rate at {delays[worst]:.1f}% "
            f"({orders[worst]:,} orders)."
        )
    else:
        insight = f"{len(labels)} branches compared by order volume."
    fig.tight_layout()
    return _mpl_fig_to_image(fig), insight


def _chart_order_source(order_source: dict[str, Any]) -> tuple[Image | None, str]:
    if not order_source.get("available") or not order_source.get("labels"):
        return None, order_source.get("message") or "Order source chart unavailable."
    labels = order_source["labels"]
    values = order_source["values"]
    fig, ax = plt.subplots(figsize=(8.0, 3.4))
    palette = [MPL_BLUE, "#6D8FB5", MPL_GOLD, "#5F8F6B", "#6B7A95", "#8A847A"]
    ax.pie(
        values,
        labels=labels,
        autopct=lambda p: f"{p:.1f}%" if p >= 5 else "",
        colors=[palette[i % len(palette)] for i in range(len(labels))],
        startangle=90,
        textprops={"fontsize": 9, "color": MPL_MUTED},
        wedgeprops={"linewidth": 1, "edgecolor": "white"},
    )
    fig.tight_layout()
    total = sum(values) or 1
    insight = f"Leading channel: {labels[0]} ({values[0] / total * 100:.1f}% of orders)."
    return _mpl_fig_to_image(fig, height_mm=74), insight


def _chart_weather_delivery(weather_impact: dict[str, Any]) -> tuple[Image | None, str]:
    weather = (weather_impact or {}).get("weather") or {}
    if not weather_impact.get("available") or not weather.get("labels"):
        return None, weather_impact.get("message") or "Weather delivery chart unavailable."
    labels = weather["labels"]
    values = weather["avg_delivery_time_min"]
    fig, ax = plt.subplots(figsize=(8.0, 3.0))
    ax.barh(labels, values, color=MPL_BLUE, height=0.55)
    _style_axes(ax, "")
    ax.set_xlabel("Minutes", fontsize=9, color=MPL_MUTED)
    fig.tight_layout()
    w_i = max(range(len(values)), key=lambda i: values[i])
    insight = f"Longest average delivery in {labels[w_i]} conditions ({values[w_i]:.1f} min)."
    return _mpl_fig_to_image(fig, height_mm=64), insight


def _chart_traffic_delay(delay_by_traffic: dict[str, Any]) -> tuple[Image | None, str]:
    if not delay_by_traffic.get("available") or not delay_by_traffic.get("labels"):
        return None, delay_by_traffic.get("message") or "Traffic delay chart unavailable."
    labels = delay_by_traffic["labels"]
    values = delay_by_traffic["values"]
    fig, ax = plt.subplots(figsize=(8.0, 3.0))
    ax.bar(labels, values, color=MPL_GOLD, width=0.55)
    _style_axes(ax, "")
    ax.set_ylabel("Delay %", fontsize=9, color=MPL_MUTED)
    fig.tight_layout()
    t_i = max(range(len(values)), key=lambda i: values[i])
    insight = f"Highest delay rate under {labels[t_i]} traffic ({values[t_i]:.1f}%)."
    return _mpl_fig_to_image(fig, height_mm=64), insight


def _chart_block(
    title: str,
    img: Image,
    insight: str,
    styles: dict[str, ParagraphStyle],
) -> KeepTogether:
    """One chart unit — title, figure, and insight never split across pages."""
    bits: list[Any] = [
        Paragraph(title, styles["chart_title"]),
        img,
    ]
    if insight:
        bits.append(Paragraph(insight, styles["chart_insight"]))
    else:
        bits.append(Spacer(1, 8))
    return KeepTogether(bits)


def _charts_section(
    chart_specs: list[tuple[str, Image | None, str, str | None]],
    styles: dict[str, ParagraphStyle],
) -> list[Any]:
    """
    chart_specs: (title, image_or_none, insight, missing_message)
    Stacked full-width charts so each title stays glued to its figure.
    """
    available: list[tuple[str, Image, str]] = []
    notes: list[Any] = []
    for title, img, insight, missing in chart_specs:
        if img is not None:
            available.append((title, img, insight))
        elif missing:
            notes.append(Paragraph(f"<i>{title}: {missing}</i>", styles["meta"]))

    header = [
        Paragraph("4. Business Performance Charts", styles["h1"]),
        _rule(),
        Paragraph(
            "Each chart below is included only when the required fields exist "
            "in the uploaded dataset.",
            styles["meta"],
        ),
    ]

    if not available:
        return [
            KeepTogether(
                [
                    *header,
                    Paragraph(
                        "No performance charts could be generated from the fields available "
                        "in this dataset.",
                        styles["body"],
                    ),
                    *notes,
                ]
            )
        ]

    # Heading stays with the first chart — never alone on a page.
    first_title, first_img, first_insight = available[0]
    blocks: list[Any] = [
        KeepTogether([*header, _chart_block(first_title, first_img, first_insight, styles)])
    ]
    for title, img, insight in available[1:]:
        blocks.append(CondPageBreak(85 * mm))
        blocks.append(_chart_block(title, img, insight, styles))
    blocks.extend(notes)
    return blocks


# ---------------------------------------------------------------------------
# KPI / quality / recommendations / action plan layouts
# ---------------------------------------------------------------------------

def _kpi_cards(kpis: dict[str, Any], styles: dict[str, ParagraphStyle]) -> Table | None:
    available = kpis.get("available") or {}
    cards: list[tuple[str, str]] = []
    if available.get("total_orders", True) and kpis.get("total_orders") is not None:
        cards.append(("Total Orders", f"{int(kpis['total_orders']):,}"))
    if available.get("total_revenue") and kpis.get("total_revenue") is not None:
        cards.append(("Total Revenue", _money(kpis["total_revenue"])))
    if available.get("avg_order_value") and kpis.get("avg_order_value") is not None:
        cards.append(("Avg Order Value", _money(kpis["avg_order_value"])))
    if available.get("avg_delivery_time_min") and kpis.get("avg_delivery_time_min") is not None:
        cards.append(("Avg Delivery Time", _num(kpis["avg_delivery_time_min"], " min")))
    if available.get("delay_percentage") and kpis.get("delay_percentage") is not None:
        cards.append(("Delay Rate", _pct(kpis["delay_percentage"])))
    if available.get("customer_rating") and kpis.get("customer_rating") is not None:
        cards.append(("Customer Rating", _num(kpis["customer_rating"], digits=2)))
    if not cards:
        return None

    cell_w = 54 * mm
    cells = []
    for label, value in cards:
        inner = Table(
            [
                [Paragraph(label, styles["kpi_label"])],
                [Paragraph(value, styles["kpi_value"])],
            ],
            colWidths=[cell_w - 4 * mm],
        )
        inner.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), IVORY),
                    ("BOX", (0, 0), (-1, -1), 0.7, LINE),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ]
            )
        )
        cells.append(inner)

    rows = []
    for i in range(0, len(cells), 3):
        row = cells[i : i + 3]
        while len(row) < 3:
            row.append("")
        rows.append(row)
    table = Table(rows, colWidths=[cell_w] * 3)
    table.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]
        )
    )
    return table


def _quality_section(status: dict[str, Any], styles: dict[str, ParagraphStyle]) -> list[Any]:
    profile = status.get("profile") or {}
    mappings = status.get("mappings") or []
    derived = status.get("derived") or []
    missing_pred = status.get("prediction_features_missing") or []
    unavailable = status.get("unavailable_prediction_features") or []

    rows = [
        ["Metric", "Value"],
        ["Records", f"{int(profile.get('rows') or status.get('rows') or 0):,}"],
        ["Columns", f"{int(profile.get('columns') or status.get('columns') or 0):,}"],
    ]
    if "missing_cells" in profile:
        rows.append(["Missing values (cells)", f"{int(profile['missing_cells']):,}"])
    if "duplicate_rows" in profile:
        rows.append(["Duplicate records", f"{int(profile['duplicate_rows']):,}"])
    rows.append(["Recognized / mapped features", str(len(mappings))])
    rows.append(["Derived features", str(len(derived))])
    rows.append(
        [
            "Prediction readiness",
            "Available" if status.get("prediction_available") else "Unavailable",
        ]
    )

    table = Table(rows, colWidths=[100 * mm, 70 * mm])
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), NAVY),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), _font(False)),
                ("FONTNAME", (0, 1), (-1, -1), _font(True)),
                ("FONTSIZE", (0, 0), (-1, -1), 11),
                ("BACKGROUND", (0, 1), (-1, -1), IVORY),
                ("TEXTCOLOR", (0, 1), (-1, -1), NAVY),
                ("GRID", (0, 0), (-1, -1), 0.4, LINE),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                ("LEFTPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )

    blocks: list[Any] = [
        KeepTogether(
            [
                Paragraph("3. Dataset Quality &amp; Readiness", styles["h1"]),
                _rule(),
                table,
                Spacer(1, 6),
            ]
        )
    ]

    if mappings:
        bits: list[Any] = [Paragraph("<b>Mapped features</b>", styles["body"])]
        for m in mappings[:12]:
            bits.append(
                Paragraph(
                    f"• <b>{m.get('original')}</b> -> {m.get('mapped_to')}",
                    styles["bullet"],
                )
            )
        if len(mappings) > 12:
            bits.append(
                Paragraph(f"• …and {len(mappings) - 12} additional mapped fields.", styles["bullet"])
            )
        blocks.append(KeepTogether(bits))

    if derived:
        bits = [Paragraph("<b>Derived features</b>", styles["body"])]
        for d in derived:
            bits.append(
                Paragraph(
                    f"• <b>{d.get('feature')}</b> from {d.get('source')}",
                    styles["bullet"],
                )
            )
        blocks.append(KeepTogether(bits))

    unavail = [u.get("feature") for u in unavailable if u.get("feature")] or list(missing_pred)
    if unavail and not status.get("prediction_available"):
        bits = [Paragraph("<b>Unavailable prediction features</b>", styles["body"])]
        for name in unavail[:10]:
            bits.append(Paragraph(f"• {name}", styles["bullet"]))
        blocks.append(KeepTogether(bits))

    return blocks


def _info_card(
    title: str,
    body: str,
    styles: dict[str, ParagraphStyle],
    *,
    stat: str | None = None,
    priority: str | None = None,
    bg: Any = IVORY,
    edge: Any = GOLD,
) -> KeepTogether:
    """Colored card with left accent; priority is a badge, not part of the title."""
    head_row: list[Any]
    if priority:
        badge = Table(
            [[Paragraph(f"{priority.upper()} PRIORITY", styles["priority"])]],
            colWidths=[36 * mm],
        )
        badge.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), edge),
                    ("TOPPADDING", (0, 0), (-1, -1), 3),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
                    ("LEFTPADDING", (0, 0), (-1, -1), 4),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                ]
            )
        )
        head = Table(
            [[Paragraph(title, styles["card_title"]), badge]],
            colWidths=[CONTENT_W - 52 * mm, 38 * mm],
        )
        head.setStyle(
            TableStyle(
                [
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("LEFTPADDING", (0, 0), (-1, -1), 0),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ]
            )
        )
        head_row = [head]
    else:
        head_row = [Paragraph(title, styles["card_title"])]

    rows: list[list[Any]] = [[bit] for bit in head_row]
    if body:
        rows.append([Paragraph(body, styles["card_body"])])
    if stat:
        rows.append([Paragraph(f"<b>Evidence:</b> {stat}", styles["card_stat"])])

    inner = Table(rows, colWidths=[CONTENT_W - 12 * mm])
    inner.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )

    accent = Table([[""]], colWidths=[2.4 * mm])
    card = Table([[accent, inner]], colWidths=[2.4 * mm, CONTENT_W - 2.4 * mm])
    card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), edge),
                ("BACKGROUND", (1, 0), (1, 0), bg),
                ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (0, 0), 0),
                ("RIGHTPADDING", (0, 0), (0, 0), 0),
                ("LEFTPADDING", (1, 0), (1, 0), 8),
                ("RIGHTPADDING", (1, 0), (1, 0), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 7),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ]
        )
    )
    return KeepTogether([card, Spacer(1, 6)])


def _recommendation_section(
    tips: list[dict[str, Any]], styles: dict[str, ParagraphStyle]
) -> list[Any]:
    usable = [t for t in tips if t.get("rule") not in {"empty_filter"}][:6]
    header_bits: list[Any] = [
        Paragraph("6. Recommendations", styles["h1"]),
        _rule(),
        Paragraph(
            "Recommendations are colour-coded by priority: "
            "<font color='#A65D5D'><b>High</b></font>, "
            "<font color='#B8956C'><b>Medium</b></font>, "
            "<font color='#5F8F6B'><b>Low</b></font>.",
            styles["meta"],
        ),
    ]
    if not usable:
        header_bits.append(
            Paragraph(
                "No recommendations could be generated from the available fields.",
                styles["body"],
            )
        )
        return [KeepTogether(header_bits)]

    # First recommendation stays with the section heading (no orphan page).
    first = usable[0]
    p0 = _priority_label(first.get("rule"))
    bg0, edge0 = _priority_colors(p0)
    header_bits.append(
        _info_card(
            str(first.get("title") or "Recommendation"),
            str(first.get("message") or ""),
            styles,
            stat=str(first.get("stat") or "") or None,
            priority=p0,
            bg=bg0,
            edge=edge0,
        )
    )
    blocks: list[Any] = [KeepTogether(header_bits)]

    for tip in usable[1:]:
        priority = _priority_label(tip.get("rule"))
        bg, edge = _priority_colors(priority)
        blocks.append(CondPageBreak(42 * mm))
        blocks.append(
            _info_card(
                str(tip.get("title") or "Recommendation"),
                str(tip.get("message") or ""),
                styles,
                stat=str(tip.get("stat") or "") or None,
                priority=priority,
                bg=bg,
                edge=edge,
            )
        )
    return blocks


def _action_card(
    horizon: str,
    title: str,
    body: str,
    styles: dict[str, ParagraphStyle],
    *,
    stat: str | None = None,
) -> Table:
    """
    Screenshot-style action card:
    left colour bar · 'Horizon: Title' · badge · message · Evidence
    """
    bg, edge = {
        "Immediate": (SOFT_RED, DANGER_EDGE),
        "Short-Term": (WARN_BG, WARN_EDGE),
        "Ongoing": (OK_BG, OK_EDGE),
    }[horizon]

    badge_label = horizon.upper()  # IMMEDIATE / SHORT-TERM / ONGOING
    badge = Table(
        [[Paragraph(badge_label, styles["priority"])]],
        colWidths=[32 * mm],
    )
    badge.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, -1), edge),
                ("TOPPADDING", (0, 0), (-1, -1), 2),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("LEFTPADDING", (0, 0), (-1, -1), 3),
                ("RIGHTPADDING", (0, 0), (-1, -1), 3),
                ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ]
        )
    )

    head = Table(
        [
            [
                Paragraph(f"<b>{horizon}:</b> {title}", styles["card_title"]),
                badge,
            ]
        ],
        colWidths=[CONTENT_W - 46 * mm, 34 * mm],
    )
    head.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 0),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
            ]
        )
    )

    rows: list[list[Any]] = [[head]]
    if body:
        rows.append([Paragraph(body, styles["card_body"])])
    if stat:
        rows.append([Paragraph(f"<b>Evidence:</b> {stat}", styles["card_stat"])])

    inner = Table(rows, colWidths=[CONTENT_W - 10 * mm])
    inner.setStyle(
        TableStyle(
            [
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 1),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
            ]
        )
    )

    accent = Table([[""]], colWidths=[2.5 * mm])
    card = Table([[accent, inner]], colWidths=[2.5 * mm, CONTENT_W - 2.5 * mm])
    card.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (0, 0), edge),
                ("BACKGROUND", (1, 0), (1, 0), bg),
                ("BOX", (0, 0), (-1, -1), 0.5, LINE),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (0, 0), 0),
                ("RIGHTPADDING", (0, 0), (0, 0), 0),
                ("LEFTPADDING", (1, 0), (1, 0), 7),
                ("RIGHTPADDING", (1, 0), (1, 0), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    return card


def _action_plan_section(
    tips: list[dict[str, Any]], styles: dict[str, ParagraphStyle]
) -> list[Any]:
    """
    Section 7 matching the coloured action-card layout (Immediate / Short-Term / Ongoing).
    Entire section kept together on one page.
    """
    cards_by_horizon: dict[str, list[tuple[str, str, str | None]]] = {
        "Immediate": [],
        "Short-Term": [],
        "Ongoing": [],
    }
    seen: set[str] = set()
    for tip in tips:
        rule = tip.get("rule")
        if rule in {"empty_filter", "limited_schema"} or rule in seen:
            continue
        title = str(tip.get("title") or "").strip()
        message = str(tip.get("message") or "").strip()
        stat = str(tip.get("stat") or "").strip() or None
        if not title:
            continue
        seen.add(str(rule))
        horizon = _horizon_for_rule(str(rule) if rule else None)
        cards_by_horizon[horizon].append((title, message, stat))

    # Cap cards so the section stays on one page (2 per horizon max when dense)
    ordered_cards: list[tuple[str, str, str, str | None]] = []
    for horizon in ("Immediate", "Short-Term", "Ongoing"):
        for title, message, stat in cards_by_horizon[horizon][:2]:
            ordered_cards.append((horizon, title, message, stat))

    if not ordered_cards:
        return [
            KeepTogether(
                [
                    Paragraph("7. Recommended Action Plan", styles["h1"]),
                    _rule(),
                    Paragraph(
                        "No action items could be confirmed from the available analysis.",
                        styles["body"],
                    ),
                ]
            )
        ]

    section: list[Any] = [
        Paragraph("7. Recommended Action Plan", styles["h1"]),
        _rule(),
        Spacer(1, 2),
    ]
    for horizon, title, message, stat in ordered_cards:
        section.append(_action_card(horizon, title, message, styles, stat=stat))
        section.append(Spacer(1, 4))

    section.extend(
        [
            Spacer(1, 2),
            _rule(),
            Paragraph(
                "Generated dynamically from the currently uploaded dataset. "
                "Figures and actions reflect only detected, mapped, or safely derived fields.",
                styles["meta"],
            ),
        ]
    )
    return [KeepTogether(section)]


# ---------------------------------------------------------------------------
# Footer canvas
# ---------------------------------------------------------------------------

class _NumberedCanvas(pdfcanvas.Canvas):
    def __init__(self, *args, generated_label: str = "", **kwargs):
        self._generated_label = generated_label
        self._saved_page_states: list[dict[str, Any]] = []
        super().__init__(*args, **kwargs)

    def showPage(self) -> None:  # noqa: N802
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self) -> None:
        total = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self._draw_footer(total)
            pdfcanvas.Canvas.showPage(self)
        pdfcanvas.Canvas.save(self)

    def _draw_footer(self, total: int) -> None:
        page = self._pageNumber
        if page == 1:
            return  # cover stays clean
        self.saveState()
        self.setStrokeColor(LINE)
        self.setLineWidth(0.5)
        self.line(18 * mm, 14 * mm, PAGE_W - 18 * mm, 14 * mm)
        self.setFillColor(MUTED)
        self.setFont(_font(True), 9.5)
        self.drawString(18 * mm, 9 * mm, "DeliverWise | Restaurant Intelligence Platform")
        self.drawCentredString(PAGE_W / 2, 9 * mm, self._generated_label)
        self.drawRightString(PAGE_W - 18 * mm, 9 * mm, f"Page {page} of {total}")
        self.restoreState()


# ---------------------------------------------------------------------------
# Main builder
# ---------------------------------------------------------------------------

def build_report_pdf() -> bytes:
    """Generate a professional executive PDF for the current active dataset."""
    _register_fonts()
    status = data_service.dataset_status()
    if not status.get("ready"):
        raise data_service.DatasetNotReadyError("No dataset uploaded yet.")

    kpis = data_service.compute_kpis()
    empty = _empty_filters()
    tips = recommend_service.generate_recommendations(empty)
    order_source = data_service.chart_order_source(empty)
    revenue = data_service.chart_revenue_weekly(empty)
    delays = data_service.chart_delays(empty)
    peak = data_service.chart_peak_hours(empty)
    branch = data_service.chart_branch_comparison(empty)
    weather_impact = data_service.chart_weather_traffic_impact(empty)
    delay_by_traffic = _delay_rate_by_traffic()

    styles = _styles()
    generated = datetime.now().strftime("%d %b %Y, %I:%M %p")
    generated_short = datetime.now().strftime("%d %b %Y")
    filename = status.get("filename", "dataset")

    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=18 * mm,
        rightMargin=18 * mm,
        topMargin=16 * mm,
        bottomMargin=22 * mm,
        title="DeliverWise Executive Report",
        author="DeliverWise",
    )

    story: list[Any] = []

    # 1) Cover only
    story.extend(_cover_page(status, kpis, generated, styles))

    # 2) Executive Summary (new page after cover)
    takeaways = _build_takeaways(
        kpis, order_source, delays, peak, branch, weather_impact, delay_by_traffic, tips
    )
    exec_bits: list[Any] = [
        Paragraph("1. Executive Summary", styles["h1"]),
        _rule(),
        Paragraph("<b>Key Takeaways</b>", styles["h2"]),
    ]
    if takeaways:
        for i, item in enumerate(takeaways, 1):
            exec_bits.append(Paragraph(f"<b>{i}.</b>  {item}", styles["takeaway"]))
    else:
        exec_bits.append(
            Paragraph(
                "Insufficient structured fields were available to form quantified takeaways.",
                styles["body"],
            )
        )
    story.append(KeepTogether(exec_bits))

    # KPIs
    kpi_bits: list[Any] = [
        Spacer(1, 4),
        Paragraph("2. Executive KPI Dashboard", styles["h1"]),
        _rule(),
    ]
    cards = _kpi_cards(kpis, styles)
    if cards:
        kpi_bits.append(cards)
    else:
        kpi_bits.append(
            Paragraph(
                "No KPI metrics could be computed from the fields present in this dataset.",
                styles["body"],
            )
        )
    period = _fmt_period(kpis.get("period_start"), kpis.get("period_end"))
    if period:
        kpi_bits.append(Paragraph(f"Analysis period: <b>{period}</b>", styles["meta"]))
    summary = (
        f"This report summarises performance for <b>{filename}</b> across "
        f"<b>{int(kpis.get('total_orders') or status.get('rows') or 0):,}</b> records."
    )
    if kpis.get("total_revenue") is not None:
        summary += f" Total revenue: <b>{_money(kpis['total_revenue'])}</b>."
    if kpis.get("delay_percentage") is not None:
        summary += f" Delay rate: <b>{_pct(kpis['delay_percentage'])}</b>."
    kpi_bits.append(Paragraph(summary, styles["body"]))
    story.append(KeepTogether(kpi_bits))

    # 3) Dataset quality
    story.append(CondPageBreak(50 * mm))
    story.extend(_quality_section(status, styles))

    # 4) Charts (may span 2 pages — stacked KeepTogether blocks)
    story.append(PageBreak())
    rev_img, rev_insight = _chart_revenue(revenue)
    br_img, br_insight = _chart_branch(branch)
    os_img, os_insight = _chart_order_source(order_source)
    wx_img, wx_insight = _chart_weather_delivery(weather_impact)
    tr_img, tr_insight = _chart_traffic_delay(delay_by_traffic)
    story.extend(
        _charts_section(
            [
                ("Revenue Trend", rev_img, rev_insight, revenue.get("message")),
                ("Branch Performance", br_img, br_insight, branch.get("message")),
                ("Order Source Distribution", os_img, os_insight, order_source.get("message")),
                (
                    "Delivery Time by Weather",
                    wx_img,
                    wx_insight,
                    weather_impact.get("message"),
                ),
                (
                    "Delay Rate by Traffic",
                    tr_img,
                    tr_insight,
                    delay_by_traffic.get("message"),
                ),
            ],
            styles,
        )
    )

    # 5) Bottlenecks
    bottlenecks: list[str] = []
    if peak.get("available") and peak.get("delay_rates"):
        worst_peak = max(range(len(peak["delay_rates"])), key=lambda i: peak["delay_rates"][i])
        if peak["delay_rates"][worst_peak] >= 5:
            bottlenecks.append(
                f"Peak window around <b>{peak['labels'][worst_peak]}:00</b> has elevated delay risk "
                f"(<b>{peak['delay_rates'][worst_peak]:.1f}%</b>)."
            )
    if branch.get("available") and branch.get("delay_percentage"):
        worst_i = max(range(len(branch["labels"])), key=lambda i: branch["delay_percentage"][i])
        if branch["delay_percentage"][worst_i] >= 5:
            bottlenecks.append(
                f"<b>{branch['labels'][worst_i]}</b> is a branch-level delay hotspot "
                f"(<b>{branch['delay_percentage'][worst_i]:.1f}%</b> delayed)."
            )
    if delay_by_traffic.get("available") and delay_by_traffic.get("values"):
        t_i = max(range(len(delay_by_traffic["values"])), key=lambda i: delay_by_traffic["values"][i])
        if delay_by_traffic["values"][t_i] >= 3:
            bottlenecks.append(
                f"<b>{delay_by_traffic['labels'][t_i]}</b> traffic coincides with the highest "
                f"delay rate (<b>{delay_by_traffic['values'][t_i]:.1f}%</b>)."
            )
    if kpis.get("delay_percentage") is not None and kpis["delay_percentage"] >= 5:
        bottlenecks.append(
            f"Overall delay rate of <b>{kpis['delay_percentage']:.1f}%</b> warrants operational attention."
        )
    if not bottlenecks:
        bottlenecks.append(
            "No severe bottlenecks could be confirmed from the available fields in this dataset."
        )

    story.append(PageBreak())
    bn_bits: list[Any] = [
        Paragraph("5. Key Bottlenecks", styles["h1"]),
        _rule(),
    ]
    for i, item in enumerate(bottlenecks, 1):
        bn_bits.append(
            _info_card(f"Bottleneck {i}", item, styles, bg=WARN_BG)
        )
    # First card stays with heading
    story.append(KeepTogether([bn_bits[0], bn_bits[1], bn_bits[2]]))
    story.extend(bn_bits[3:])

    # 6) Recommendations — heading stays with first card
    story.append(CondPageBreak(55 * mm))
    story.extend(_recommendation_section(tips, styles))

    # 7) Compact Action Plan — entire section on one page (no orphan heading)
    story.append(CondPageBreak(110 * mm))
    story.extend(_action_plan_section(tips, styles))

    doc.build(
        story,
        canvasmaker=lambda *a, **k: _NumberedCanvas(
            *a, generated_label=generated_short, **k
        ),
    )
    return buffer.getvalue()
