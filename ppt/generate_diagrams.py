"""Generate crisp, high-resolution academic diagrams for the DeliverWise presentation."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib.patheffects as pe

DIAG_DIR = Path("ppt/diagrams")
DIAG_DIR.mkdir(parents=True, exist_ok=True)

# Clean academic palette
C_BG = "#FFFFFF"
C_SLATE = "#1E293B"
C_DARK = "#0F172A"
C_MUTED = "#64748B"
C_BORDER = "#CBD5E1"

C_BLUE_BG = "#EFF6FF"
C_BLUE_BORDER = "#3B82F6"
C_BLUE_TEXT = "#1D4ED8"

C_TEAL_BG = "#ECFDF5"
C_TEAL_BORDER = "#10B981"
C_TEAL_TEXT = "#047857"

C_AMBER_BG = "#FFFBEB"
C_AMBER_BORDER = "#F59E0B"
C_AMBER_TEXT = "#B45309"

C_PURPLE_BG = "#F5F3FF"
C_PURPLE_BORDER = "#8B5CF6"
C_PURPLE_TEXT = "#6D28D9"

C_CARD_BG = "#F8FAFC"


def draw_box(ax, xy, w, h, title, subtitle="", bg=C_CARD_BG, border=C_BORDER, title_color=C_SLATE, sub_color=C_MUTED, title_size=10, sub_size=8, radius=0.04, lw=1.2):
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
        cy_title = xy[1] + h * 0.62
        cy_sub = xy[1] + h * 0.32
        ax.text(cx, cy_title, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=title_color)
        ax.text(cx, cy_sub, subtitle, ha="center", va="center", fontsize=sub_size, color=sub_color)
    else:
        cy = xy[1] + h / 2
        ax.text(cx, cy, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=title_color)


def draw_arrow(ax, p1, p2, color=C_MUTED, lw=1.5, style="-|>"):
    ax.annotate(
        "", xy=p2, xytext=p1,
        arrowprops=dict(
            arrowstyle=style,
            color=color,
            lw=lw,
            mutation_scale=12,
            shrinkA=2,
            shrinkB=2,
            capstyle="round"
        )
    )


def generate_system_flow():
    fig, ax = plt.subplots(figsize=(11, 4.8), dpi=220)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.8)
    ax.axis("off")

    # Pipeline stages (Top row)
    stages = [
        ("1. Data Ingestion", "CSV / XLSX / JSON upload\nMIME & encoding check", C_BLUE_BG, C_BLUE_BORDER, C_BLUE_TEXT),
        ("2. Schema Mapping", "Controlled alias detection\nSafe feature derivation", C_BLUE_BG, C_BLUE_BORDER, C_BLUE_TEXT),
        ("3. Validation & Profile", "10-feature readiness audit\nMissing value handling", C_TEAL_BG, C_TEAL_BORDER, C_TEAL_TEXT),
        ("4. Core Engines", "XGBoost ML delay model\nVectorized analytics & rules", C_PURPLE_BG, C_PURPLE_BORDER, C_PURPLE_TEXT),
        ("5. Outputs", "Interactive Plotly dashboard\nReportLab executive PDF", C_AMBER_BG, C_AMBER_BORDER, C_AMBER_TEXT),
    ]

    bw, bh = 1.85, 1.3
    y_top = 2.9
    for i, (title, sub, bg, border, tcol) in enumerate(stages):
        x = 0.35 + i * 2.15
        draw_box(ax, (x, y_top), bw, bh, title, sub, bg=bg, border=border, title_color=tcol, sub_color=C_DARK, title_size=9, sub_size=7.5)
        if i < len(stages) - 1:
            draw_arrow(ax, (x + bw, y_top + bh/2), (x + bw + 0.3, y_top + bh/2), color=C_BLUE_BORDER, lw=1.8)

    # Operational Layers (Bottom row)
    draw_box(ax, (0.35, 0.4), 3.2, 1.9, "INPUT DATA MATRIX", "• Multi-channel orders (Dine-in, Takeaway, Swiggy, Zomato)\n• Contextual features: Weather, Traffic, Peak Hours, Prep Time\n• Operational records: Branch, Items, Staff Count", bg=C_CARD_BG, border=C_BORDER, title_color=C_SLATE, sub_color=C_DARK, title_size=9.5, sub_size=8)
    draw_box(ax, (3.9, 0.4), 3.2, 1.9, "PROCESSING & INFERENCE", "• FastAPI ASGI async server & Pydantic schema validation\n• XGBoost classifier with class-weight imbalance tuning\n• Rule-based prescriptive engine for operational guidance", bg=C_CARD_BG, border=C_BORDER, title_color=C_SLATE, sub_color=C_DARK, title_size=9.5, sub_size=8)
    draw_box(ax, (7.45, 0.4), 3.2, 1.9, "BUSINESS DELIVERABLES", "• Real-time descriptive KPIs & multi-filter charts\n• Predictive delay probabilities & contributing factors\n• Downloadable management PDF report with action plan", bg=C_CARD_BG, border=C_BORDER, title_color=C_SLATE, sub_color=C_DARK, title_size=9.5, sub_size=8)

    # Vertical connectors
    draw_arrow(ax, (1.95, 2.3), (1.95, 2.9), color=C_MUTED, lw=1.2, style="<|-|>")
    draw_arrow(ax, (5.5, 2.3), (5.5, 2.9), color=C_MUTED, lw=1.2, style="<|-|>")
    draw_arrow(ax, (9.05, 2.3), (9.05, 2.9), color=C_MUTED, lw=1.2, style="<|-|>")

    plt.tight_layout()
    out = DIAG_DIR / "system_flow_clean.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_architecture():
    fig, ax = plt.subplots(figsize=(11, 5.2), dpi=220)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 5.2)
    ax.axis("off")

    # 4 Architecture Layers
    layers = [
        ("Presentation Layer (Client-Side)", "HTML5  •  CSS3  •  Bootstrap 5.3  •  Plotly.js Visualizations  •  Lucide Icons  •  Vanilla JS Async API Fetchers", 4.15, 0.85, C_BLUE_BG, C_BLUE_BORDER, C_BLUE_TEXT),
        ("REST API & Gateway Layer", "FastAPI (ASGI / Uvicorn)  •  Pydantic Schemas  •  Session-Gated Access Control  •  CORS Middleware", 2.95, 0.85, C_TEAL_BG, C_TEAL_BORDER, C_TEAL_TEXT),
        ("Core Application & Service Layer", "Data Service (data.py)  |  ML Service (ml.py)  |  Recommendation Engine (recommend.py)  |  ReportLab Service (report.py)", 1.75, 0.85, C_PURPLE_BG, C_PURPLE_BORDER, C_PURPLE_TEXT),
        ("Storage & Model Artifacts Layer", "Active In-Memory DataFrames  •  best_model.joblib (XGBoost)  •  preprocessor.joblib  •  metrics.json  •  PDF Canvas", 0.55, 0.85, C_AMBER_BG, C_AMBER_BORDER, C_AMBER_TEXT),
    ]

    for title, sub, y, h, bg, border, tcol in layers:
        draw_box(ax, (0.5, y), 10.0, h, title, sub, bg=bg, border=border, title_color=tcol, sub_color=C_DARK, title_size=10, sub_size=8.5, radius=0.03)

    # Connector arrows between layers
    draw_arrow(ax, (5.5, 4.15), (5.5, 3.8), color=C_BLUE_BORDER, lw=1.8, style="<|-|>")
    draw_arrow(ax, (5.5, 2.95), (5.5, 2.6), color=C_TEAL_BORDER, lw=1.8, style="<|-|>")
    draw_arrow(ax, (5.5, 1.75), (5.5, 1.4), color=C_PURPLE_BORDER, lw=1.8, style="<|-|>")

    plt.tight_layout()
    out = DIAG_DIR / "architecture_clean.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_data_pipeline():
    fig, ax = plt.subplots(figsize=(5.4, 4.8), dpi=220)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 4.8)
    ax.axis("off")

    steps = [
        ("1. Multi-Format Upload", "Accepts .csv, .xlsx, .json with size & MIME validation", C_BLUE_BG, C_BLUE_BORDER, C_BLUE_TEXT),
        ("2. Controlled Alias Mapping", "Resolves column variations via predefined dictionary", C_BLUE_BG, C_BLUE_BORDER, C_BLUE_TEXT),
        ("3. Safe Feature Derivation", "Computes weekend, peak_hour & delay_status safely", C_TEAL_BG, C_TEAL_BORDER, C_TEAL_TEXT),
        ("4. Dataset Profiling & Audit", "Verifies 10 prediction features & calculates readiness", C_PURPLE_BG, C_PURPLE_BORDER, C_PURPLE_TEXT),
        ("5. Fast Vectorized Aggregations", "Generates KPIs, distributions & cross-branch metrics", C_AMBER_BG, C_AMBER_BORDER, C_AMBER_TEXT),
    ]

    bw, bh = 4.8, 0.65
    for i, (title, sub, bg, border, tcol) in enumerate(steps):
        y = 4.0 - i * 0.85
        draw_box(ax, (0.3, y), bw, bh, title, sub, bg=bg, border=border, title_color=tcol, sub_color=C_DARK, title_size=9, sub_size=7.5, radius=0.04)
        if i < len(steps) - 1:
            draw_arrow(ax, (2.7, y), (2.7, y - 0.2), color=C_BLUE_BORDER, lw=1.5)

    plt.tight_layout()
    out = DIAG_DIR / "data_pipeline_clean.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_ml_pipeline():
    fig, ax = plt.subplots(figsize=(5.4, 4.8), dpi=220)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 4.8)
    ax.axis("off")

    steps = [
        ("1. Feature Preprocessing", "One-Hot categorical encoding + Standard numeric scaling", C_BLUE_BG, C_BLUE_BORDER, C_BLUE_TEXT),
        ("2. Class Imbalance Handling", "scale_pos_weight = 80.02 (Addressing ~1.2% delay rate)", C_TEAL_BG, C_TEAL_BORDER, C_TEAL_TEXT),
        ("3. Candidate Model Training", "Logistic Regression vs Random Forest vs XGBoost", C_PURPLE_BG, C_PURPLE_BORDER, C_PURPLE_TEXT),
        ("4. F1-Score Model Selection", "XGBoost selected with best test F1-score (0.2056)", C_AMBER_BG, C_AMBER_BORDER, C_AMBER_TEXT),
        ("5. Blended Inference & Attribution", "Calibrated ML probability + operational risk factors", C_BLUE_BG, C_BLUE_BORDER, C_BLUE_TEXT),
    ]

    bw, bh = 4.8, 0.65
    for i, (title, sub, bg, border, tcol) in enumerate(steps):
        y = 4.0 - i * 0.85
        draw_box(ax, (0.3, y), bw, bh, title, sub, bg=bg, border=border, title_color=tcol, sub_color=C_DARK, title_size=9, sub_size=7.5, radius=0.04)
        if i < len(steps) - 1:
            draw_arrow(ax, (2.7, y), (2.7, y - 0.2), color=C_PURPLE_BORDER, lw=1.5)

    plt.tight_layout()
    out = DIAG_DIR / "ml_pipeline_clean.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_integration_flow():
    fig, ax = plt.subplots(figsize=(10.5, 1.8), dpi=220)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 10.5)
    ax.set_ylim(0, 1.8)
    ax.axis("off")

    nodes = [
        ("Browser Client", "HTML / JS UI", C_BLUE_BG, C_BLUE_BORDER, C_BLUE_TEXT),
        ("Async Fetch", "JSON payload", C_CARD_BG, C_BORDER, C_SLATE),
        ("FastAPI Server", "Uvicorn ASGI", C_TEAL_BG, C_TEAL_BORDER, C_TEAL_TEXT),
        ("Services & ML", "data.py / ml.py", C_PURPLE_BG, C_PURPLE_BORDER, C_PURPLE_TEXT),
        ("JSON / PDF", "Response", C_AMBER_BG, C_AMBER_BORDER, C_AMBER_TEXT),
        ("Plotly Charts", "Interactive DOM", C_BLUE_BG, C_BLUE_BORDER, C_BLUE_TEXT),
    ]

    bw, bh = 1.45, 1.1
    y = 0.35
    for i, (title, sub, bg, border, tcol) in enumerate(nodes):
        x = 0.25 + i * 1.72
        draw_box(ax, (x, y), bw, bh, title, sub, bg=bg, border=border, title_color=tcol, sub_color=C_DARK, title_size=9, sub_size=7.5, radius=0.05)
        if i < len(nodes) - 1:
            draw_arrow(ax, (x + bw, y + bh/2), (x + bw + 0.27, y + bh/2), color=C_BLUE_BORDER, lw=1.6)

    plt.tight_layout()
    out = DIAG_DIR / "integration_flow_clean.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


if __name__ == "__main__":
    generate_system_flow()
    generate_architecture()
    generate_data_pipeline()
    generate_ml_pipeline()
    generate_integration_flow()
