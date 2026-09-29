"""Clean, readable diagrams for the internship report (300 dpi)."""

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(parents=True, exist_ok=True)

BG = "#FFFFFF"
INK = "#1E293B"
MUTED = "#475569"
BLUE = "#E8EEF4"
BLUE_LINE = "#5C829E"
SAGE = "#E8F1EB"
SAGE_LINE = "#6B9880"
LAV = "#EEEAF4"
LAV_LINE = "#8D7FA8"
PEACH = "#F6EEE8"
PEACH_LINE = "#B08968"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["font.size"] = 10
plt.rcParams["axes.unicode_minus"] = False


def _box(ax, x, y, w, h, title, lines, fc, ec):
    patch = FancyBboxPatch(
        (x, y),
        w,
        h,
        boxstyle="round,pad=0.018,rounding_size=0.04",
        linewidth=1.2,
        facecolor=fc,
        edgecolor=ec,
    )
    ax.add_patch(patch)
    ax.text(
        x + w / 2,
        y + h - 0.22,
        title,
        ha="center",
        va="center",
        fontsize=10.5,
        fontweight="bold",
        color=INK,
    )
    body = "\n".join(lines)
    ax.text(
        x + w / 2,
        y + h / 2 - 0.08,
        body,
        ha="center",
        va="center",
        fontsize=8.6,
        color=MUTED,
        linespacing=1.35,
    )


def _arrow(ax, x1, y1, x2, y2):
    ax.add_patch(
        FancyArrowPatch(
            (x1, y1),
            (x2, y2),
            arrowstyle="-|>",
            mutation_scale=12,
            linewidth=1.1,
            color=INK,
        )
    )


def system_flow():
    fig, ax = plt.subplots(figsize=(11.2, 3.4), dpi=300)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 3.4)
    ax.axis("off")
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    boxes = [
        (0.25, 0.7, 1.95, 2.0, "1. Dataset Upload", ["CSV / XLSX / JSON", "format and schema", "checks"], BLUE, BLUE_LINE),
        (2.45, 0.7, 1.95, 2.0, "2. Data Processing", ["column alias mapping", "feature derivation", "readiness audit"], SAGE, SAGE_LINE),
        (4.65, 0.7, 1.95, 2.0, "3. Model Inference", ["XGBoost classifier", "delay-risk", "probability"], LAV, LAV_LINE),
        (6.85, 0.7, 1.95, 2.0, "4. Insights", ["KPI aggregations", "rule-based", "recommendations"], PEACH, PEACH_LINE),
        (9.05, 0.7, 1.90, 2.0, "5. Output", ["interactive charts", "executive PDF", "report"], BLUE, BLUE_LINE),
    ]
    for x, y, w, h, title, lines, fc, ec in boxes:
        _box(ax, x, y, w, h, title, lines, fc, ec)
    for i in range(4):
        x1 = boxes[i][0] + boxes[i][2] + 0.02
        x2 = boxes[i + 1][0] - 0.02
        _arrow(ax, x1, 1.7, x2, 1.7)

    fig.savefig(OUT / "fig_system_flow.png", dpi=300, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def architecture():
    fig, ax = plt.subplots(figsize=(11.2, 6.2), dpi=300)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    _box(
        ax,
        0.4,
        4.85,
        10.4,
        1.15,
        "Presentation Layer (Client)",
        ["HTML, CSS, JavaScript, Bootstrap  •  Plotly charts  •  session-gated navigation"],
        BLUE,
        BLUE_LINE,
    )
    _box(
        ax,
        0.4,
        3.35,
        10.4,
        1.15,
        "API Layer (FastAPI)",
        ["REST endpoints  •  dataset readiness gate  •  prediction / analytics / report routes"],
        SAGE,
        SAGE_LINE,
    )
    _box(ax, 0.4, 1.55, 3.2, 1.4, "Data Service", ["data.py", "mapping, derivation,", "KPIs and charts"], LAV, LAV_LINE)
    _box(ax, 4.0, 1.55, 3.2, 1.4, "ML Service", ["ml.py", "XGBoost inference", "risk blending"], PEACH, PEACH_LINE)
    _box(ax, 7.6, 1.55, 3.2, 1.4, "Report Service", ["report.py", "ReportLab PDF", "KPI and chart embed"], BLUE, BLUE_LINE)
    _box(
        ax,
        0.4,
        0.2,
        10.4,
        1.05,
        "Storage and Artifacts",
        ["active uploaded dataset  •  best_model.joblib  •  preprocessor.joblib  •  metrics.json"],
        SAGE,
        SAGE_LINE,
    )
    for y1, y2 in ((4.85, 4.5), (3.35, 2.95), (1.55, 1.25)):
        _arrow(ax, 5.6, y1, 5.6, y2)

    fig.savefig(OUT / "fig_architecture.png", dpi=300, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def data_pipeline():
    fig, ax = plt.subplots(figsize=(11.2, 3.5), dpi=300)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 3.5)
    ax.axis("off")
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    items = [
        (0.25, "Read File", ["CSV, XLSX", "or JSON"]),
        (2.45, "Normalize Names", ["lowercase,", "strip symbols"]),
        (4.65, "Map Aliases", ["COLUMN_ALIASES", "to schema"]),
        (6.85, "Derive Features", ["weekend, peak hour,", "delay status"]),
        (9.05, "Profile Dataset", ["capabilities", "and readiness"]),
    ]
    for x, title, lines in items:
        _box(ax, x, 0.7, 1.95, 2.1, title, lines, BLUE if x < 5 else SAGE, BLUE_LINE if x < 5 else SAGE_LINE)
    for x in (2.20, 4.40, 6.60, 8.80):
        _arrow(ax, x, 1.75, x + 0.22, 1.75)

    fig.savefig(OUT / "fig_data_pipeline.png", dpi=300, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def ml_pipeline():
    fig, ax = plt.subplots(figsize=(11.2, 3.5), dpi=300)
    ax.set_xlim(0, 11.2)
    ax.set_ylim(0, 3.5)
    ax.axis("off")
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    items = [
        (0.25, "Input Vector", ["branch, source,", "distance, items"]),
        (2.45, "Preprocess", ["encode categories", "scale numbers"]),
        (4.65, "XGBoost Model", ["predict_proba", "delay class"]),
        (6.85, "Risk Blend", ["55% model +", "45% ops score"]),
        (9.05, "Output", ["risk band,", "factors, action"]),
    ]
    colors = [
        (BLUE, BLUE_LINE),
        (SAGE, SAGE_LINE),
        (LAV, LAV_LINE),
        (PEACH, PEACH_LINE),
        (BLUE, BLUE_LINE),
    ]
    for (x, title, lines), (fc, ec) in zip(items, colors):
        _box(ax, x, 0.7, 1.95, 2.1, title, lines, fc, ec)
    for x in (2.20, 4.40, 6.60, 8.80):
        _arrow(ax, x, 1.75, x + 0.22, 1.75)

    fig.savefig(OUT / "fig_ml_pipeline.png", dpi=300, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


def methodology():
    fig_w, fig_h = 6.4, 12.4
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), dpi=300)
    ax.set_xlim(0, fig_w)
    ax.set_ylim(0, fig_h)
    ax.axis("off")
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)

    steps = [
        ("1. Define Questions", "what happened, what will happen, what should be done", BLUE, BLUE_LINE),
        ("2. Inventory Columns", "required fields and column aliases", SAGE, SAGE_LINE),
        ("3. Ingest & Audit", "upload, mapping, readiness checks", LAV, LAV_LINE),
        ("4. Analytics", "KPIs, filters, Plotly charts", PEACH, PEACH_LINE),
        ("5. Train & Compare", "LR, Random Forest, XGBoost selection", PEACH, PEACH_LINE),
        ("6. Expose APIs", "predict and recommend routes", LAV, LAV_LINE),
        ("7. Executive PDF", "KPIs, charts, recommended actions", SAGE, SAGE_LINE),
        ("8. Verify", "run locally and record evidence", BLUE, BLUE_LINE),
    ]
    w, h = 4.7, 1.05
    x = (fig_w - w) / 2
    gap = 0.32
    top = fig_h - 0.15
    cx = fig_w / 2
    for i, (title, sub, fc, ec) in enumerate(steps):
        y = top - (i + 1) * h - i * gap
        _box(ax, x, y, w, h, title, [sub], fc, ec)
        if i < len(steps) - 1:
            _arrow(ax, cx, y, cx, y - gap + 0.02)

    fig.savefig(OUT / "fig_methodology.png", dpi=300, bbox_inches="tight", facecolor=BG)
    plt.close(fig)


if __name__ == "__main__":
    system_flow()
    architecture()
    data_pipeline()
    ml_pipeline()
    methodology()
    print("figures written to", OUT)
