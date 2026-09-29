"""Generate ultra-crisp, high-DPI black & white technical diagrams for academic presentation."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

DIAG_DIR = Path("ppt/diagrams")
DIAG_DIR.mkdir(parents=True, exist_ok=True)

# Pure Black & White Academic Palette
C_BG = "#FFFFFF"
C_BLACK = "#000000"
C_DARK = "#222222"
C_GRAY_LIGHT = "#F4F4F4"
C_GRAY_BOX = "#FAFAFA"
C_BORDER = "#000000"
C_BORDER_LIGHT = "#555555"

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif", "serif"]


def draw_box(ax, xy, w, h, title, subtitle="", bg=C_BG, border=C_BORDER, title_size=11, sub_size=9.5, lw=1.2, radius=0.03):
    patch = FancyBboxPatch(
        xy, w, h,
        boxstyle=f"round,pad=0.01,rounding_size={radius}",
        linewidth=lw,
        facecolor=bg,
        edgecolor=border
    )
    ax.add_patch(patch)
    cx = xy[0] + w / 2
    if subtitle:
        cy_title = xy[1] + h * 0.65
        cy_sub = xy[1] + h * 0.32
        ax.text(cx, cy_title, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=C_BLACK)
        ax.text(cx, cy_sub, subtitle, ha="center", va="center", fontsize=sub_size, color=C_DARK)
    else:
        cy = xy[1] + h / 2
        ax.text(cx, cy, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=C_BLACK)


def draw_arrow(ax, p1, p2, lw=1.5, style="-|>"):
    ax.annotate(
        "", xy=p2, xytext=p1,
        arrowprops=dict(
            arrowstyle=style,
            color=C_BLACK,
            lw=lw,
            mutation_scale=14,
            shrinkA=2,
            shrinkB=2,
            capstyle="round"
        )
    )


def generate_system_flow():
    fig, ax = plt.subplots(figsize=(11.5, 5.2), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    stages = [
        ("1. Data Ingestion", "Upload CSV / XLSX / JSON\nFile validation & checks"),
        ("2. Column Mapping", "Controlled alias mapping\nSafe feature derivation"),
        ("3. Quality Audit", "Feature readiness check\nMissing value handling"),
        ("4. Core Engines", "XGBoost ML delay model\nAnalytics aggregations"),
        ("5. Outputs", "Interactive charts\nExecutive PDF report"),
    ]

    bw, bh = 1.95, 1.35
    y_top = 3.35
    for i, (title, sub) in enumerate(stages):
        x = 0.35 + i * 2.25
        draw_box(ax, (x, y_top), bw, bh, title, sub, bg=C_GRAY_BOX, border=C_BORDER, lw=1.4, title_size=10.5, sub_size=9)
        if i < len(stages) - 1:
            draw_arrow(ax, (x + bw, y_top + bh/2), (x + bw + 0.3, y_top + bh/2), lw=1.6)

    # Operational Layers (Bottom row)
    draw_box(ax, (0.35, 0.4), 3.4, 2.3, "INPUT DATA", "• Multi-channel orders (Dine-in, Swiggy, Zomato)\n• Features: Weather, Traffic, Peak Hours, Distance\n• Operational logs: Prep Time, Items, Staff Count", bg=C_BG, border=C_BORDER, lw=1.2, title_size=11, sub_size=9.5)
    draw_box(ax, (4.05, 0.4), 3.4, 2.3, "PROCESSING & INFERENCE", "• FastAPI server & Pydantic validation\n• XGBoost classifier (scale_pos_weight=80.02)\n• Vectorized Pandas metrics & rule engine", bg=C_BG, border=C_BORDER, lw=1.2, title_size=11, sub_size=9.5)
    draw_box(ax, (7.75, 0.4), 3.4, 2.3, "OUTPUT DELIVERABLES", "• Real-time descriptive KPIs & Plotly charts\n• Calibrated delay risk & factor attribution\n• ReportLab executive management PDF report", bg=C_BG, border=C_BORDER, lw=1.2, title_size=11, sub_size=9.5)

    # Vertical connectors
    draw_arrow(ax, (2.05, 2.7), (2.05, 3.35), lw=1.3, style="<|-|>")
    draw_arrow(ax, (5.75, 2.7), (5.75, 3.35), lw=1.3, style="<|-|>")
    draw_arrow(ax, (9.45, 2.7), (9.45, 3.35), lw=1.3, style="<|-|>")

    plt.tight_layout()
    out = DIAG_DIR / "system_flow_bw.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_architecture():
    fig, ax = plt.subplots(figsize=(11.5, 5.5), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 5.5)
    ax.axis("off")

    layers = [
        ("Presentation Layer (Client-Side)", "HTML5  •  CSS3  •  Bootstrap 5.3  •  Plotly.js  •  Lucide Icons  •  Vanilla JS Async Fetchers", 4.3, 0.9, C_GRAY_BOX),
        ("REST API & Gateway Layer", "FastAPI (ASGI / Uvicorn)  •  Pydantic Schemas  •  Session-Gated Access  •  CORS Middleware", 3.0, 0.9, C_BG),
        ("Core Application & Service Layer", "Data Service (data.py)  |  ML Service (ml.py)  |  Recommendation Engine (recommend.py)  |  PDF Engine (report.py)", 1.7, 0.9, C_GRAY_BOX),
        ("Storage & Model Artifacts Layer", "Active In-Memory DataFrames  •  best_model.joblib (XGBoost)  •  preprocessor.joblib  •  metrics.json", 0.4, 0.9, C_BG),
    ]

    for title, sub, y, h, bg in layers:
        draw_box(ax, (0.5, y), 10.5, h, title, sub, bg=bg, border=C_BORDER, lw=1.4, title_size=11, sub_size=9.5, radius=0.02)

    draw_arrow(ax, (5.75, 4.3), (5.75, 3.9), lw=1.6, style="<|-|>")
    draw_arrow(ax, (5.75, 3.0), (5.75, 2.6), lw=1.6, style="<|-|>")
    draw_arrow(ax, (5.75, 1.7), (5.75, 1.3), lw=1.6, style="<|-|>")

    plt.tight_layout()
    out = DIAG_DIR / "architecture_bw.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_data_pipeline():
    fig, ax = plt.subplots(figsize=(5.6, 5.2), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 5.6)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    steps = [
        ("1. Multi-Format Upload", "Accepts .csv, .xlsx, .json with MIME check"),
        ("2. Controlled Column Mapping", "Resolves column aliases via controlled dictionary"),
        ("3. Safe Feature Derivation", "Computes weekend, peak_hour & delay_status"),
        ("4. Dataset Profiling & Audit", "Verifies 10 prediction features & readiness"),
        ("5. Fast Vectorized Aggregations", "Computes KPIs, distributions & branch metrics"),
    ]

    bw, bh = 5.0, 0.72
    for i, (title, sub) in enumerate(steps):
        y = 4.3 - i * 0.92
        draw_box(ax, (0.3, y), bw, bh, title, sub, bg=C_GRAY_BOX if i%2==0 else C_BG, border=C_BORDER, lw=1.3, title_size=10, sub_size=8.5, radius=0.03)
        if i < len(steps) - 1:
            draw_arrow(ax, (2.8, y), (2.8, y - 0.2), lw=1.5)

    plt.tight_layout()
    out = DIAG_DIR / "data_pipeline_bw.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_ml_pipeline():
    fig, ax = plt.subplots(figsize=(5.6, 5.2), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 5.6)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    steps = [
        ("1. Feature Preprocessing", "One-Hot categorical encoding + Standard scaling"),
        ("2. Class Imbalance Handling", "scale_pos_weight = 80.02 (for ~1.2% delay rate)"),
        ("3. Candidate Model Training", "Logistic Regression vs Random Forest vs XGBoost"),
        ("4. F1-Score Model Selection", "XGBoost selected with best test F1 (0.2056)"),
        ("5. Blended Inference & Attribution", "Calibrated ML probability + operational risk"),
    ]

    bw, bh = 5.0, 0.72
    for i, (title, sub) in enumerate(steps):
        y = 4.3 - i * 0.92
        draw_box(ax, (0.3, y), bw, bh, title, sub, bg=C_GRAY_BOX if i%2==0 else C_BG, border=C_BORDER, lw=1.3, title_size=10, sub_size=8.5, radius=0.03)
        if i < len(steps) - 1:
            draw_arrow(ax, (2.8, y), (2.8, y - 0.2), lw=1.5)

    plt.tight_layout()
    out = DIAG_DIR / "ml_pipeline_bw.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_integration_flow():
    fig, ax = plt.subplots(figsize=(11.5, 1.8), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11.5)
    ax.set_ylim(0, 1.8)
    ax.axis("off")

    nodes = [
        ("Browser Client", "HTML / JS UI"),
        ("Async Fetch", "JSON payload"),
        ("FastAPI Server", "Uvicorn ASGI"),
        ("Core Services", "data.py / ml.py"),
        ("JSON / PDF", "Response"),
        ("Plotly Charts", "Interactive DOM"),
    ]

    bw, bh = 1.55, 1.2
    y = 0.3
    for i, (title, sub) in enumerate(nodes):
        x = 0.3 + i * 1.9
        draw_box(ax, (x, y), bw, bh, title, sub, bg=C_GRAY_BOX if i%2==0 else C_BG, border=C_BORDER, lw=1.3, title_size=10, sub_size=8.5, radius=0.03)
        if i < len(nodes) - 1:
            draw_arrow(ax, (x + bw, y + bh/2), (x + bw + 0.35, y + bh/2), lw=1.5)

    plt.tight_layout()
    out = DIAG_DIR / "integration_flow_bw.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


if __name__ == "__main__":
    generate_system_flow()
    generate_architecture()
    generate_data_pipeline()
    generate_ml_pipeline()
    generate_integration_flow()
