"""Generate ultra-crisp, sophisticated pastel academic diagrams with cohesive design."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

DIAG_DIR = Path("ppt/diagrams")
DIAG_DIR.mkdir(parents=True, exist_ok=True)

# Cohesive Sophisticated Palette
C_BG = "#FFFFFF"
C_CHARCOAL = "#1E293B"
C_MUTED = "#475569"

# Muted Pastels
C_BLUE_FILL = "#F0F5F9"
C_BLUE_BORDER = "#5C829E"
C_BLUE_TEXT = "#20435E"

C_SAGE_FILL = "#EFF5F1"
C_SAGE_BORDER = "#6B9880"
C_SAGE_TEXT = "#28543E"

C_LAVENDER_FILL = "#F4F2F8"
C_LAVENDER_BORDER = "#8D7FA8"
C_LAVENDER_TEXT = "#4A3B66"

C_NEUTRAL_FILL = "#F8FAFC"
C_NEUTRAL_BORDER = "#94A3B8"

plt.rcParams["font.family"] = "sans-serif"
plt.rcParams["font.sans-serif"] = ["Calibri", "Arial", "DejaVu Sans", "sans-serif"]


def draw_box(ax, xy, w, h, title, subtitle="", bg=C_BLUE_FILL, border=C_BLUE_BORDER, title_color=C_CHARCOAL, sub_color=C_MUTED, title_size=10.5, sub_size=9, lw=1.3, radius=0.03):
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
        cy_title = xy[1] + h * 0.64
        cy_sub = xy[1] + h * 0.32
        ax.text(cx, cy_title, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=title_color)
        ax.text(cx, cy_sub, subtitle, ha="center", va="center", fontsize=sub_size, color=sub_color)
    else:
        cy = xy[1] + h / 2
        ax.text(cx, cy, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=title_color)


def draw_arrow(ax, p1, p2, color=C_BLUE_BORDER, lw=1.5, style="-|>"):
    ax.annotate(
        "", xy=p2, xytext=p1,
        arrowprops=dict(
            arrowstyle=style,
            color=color,
            lw=lw,
            mutation_scale=13,
            shrinkA=2,
            shrinkB=2,
            capstyle="round"
        )
    )


def generate_system_flow():
    """Slide 6: Linear system flow with pastel styling."""
    fig, ax = plt.subplots(figsize=(11.0, 3.8), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 3.8)
    ax.axis("off")

    steps = [
        ("1. Dataset Upload", "Upload CSV / Excel file\nFormat & schema checks", C_BLUE_FILL, C_BLUE_BORDER, C_BLUE_TEXT),
        ("2. Data Processing", "Column alias mapping\nFeature derivation", C_SAGE_FILL, C_SAGE_BORDER, C_SAGE_TEXT),
        ("3. Model Inference", "XGBoost classifier\nDelay risk probability", C_LAVENDER_FILL, C_LAVENDER_BORDER, C_LAVENDER_TEXT),
        ("4. Insights & Tips", "Analytics aggregations\nRule recommendations", C_BLUE_FILL, C_BLUE_BORDER, C_BLUE_TEXT),
        ("5. Output / Report", "Interactive charts\nExecutive PDF report", C_SAGE_FILL, C_SAGE_BORDER, C_SAGE_TEXT),
    ]

    bw, bh = 1.85, 1.4
    y = 1.2
    for i, (title, sub, bg, border, tcol) in enumerate(steps):
        x = 0.35 + i * 2.15
        draw_box(ax, (x, y), bw, bh, title, sub, bg=bg, border=border, title_color=tcol, sub_color=C_MUTED, lw=1.3, title_size=10.5, sub_size=8.5)
        if i < len(steps) - 1:
            draw_arrow(ax, (x + bw, y + bh/2), (x + bw + 0.3, y + bh/2), color=border, lw=1.5)

    plt.tight_layout()
    out = DIAG_DIR / "system_flow_pastel.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_architecture():
    """Slide 7: 3-Tier Architecture Diagram."""
    fig, ax = plt.subplots(figsize=(11.0, 4.6), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    # Tier 1: Client
    draw_box(ax, (0.5, 3.2), 10.0, 1.0, "Frontend (Client Layer)", "User Interface  •  HTML, CSS, JavaScript, Bootstrap 5, Plotly.js Visualizations", bg=C_BLUE_FILL, border=C_BLUE_BORDER, title_color=C_BLUE_TEXT, sub_color=C_MUTED, lw=1.3, title_size=11, sub_size=9.5)

    # Tier 2: Backend REST APIs
    draw_box(ax, (0.5, 1.7), 10.0, 1.0, "Backend API (Server Layer)", "FastAPI Framework (Python)  •  REST Endpoints  •  Data & Model Controllers", bg=C_SAGE_FILL, border=C_SAGE_BORDER, title_color=C_SAGE_TEXT, sub_color=C_MUTED, lw=1.3, title_size=11, sub_size=9.5)

    # Tier 3: Core Modules (Data, ML, Report)
    draw_box(ax, (0.5, 0.2), 3.1, 1.0, "Data Processing", "Pandas & NumPy\nColumn Mapping & KPIs", bg=C_LAVENDER_FILL, border=C_LAVENDER_BORDER, title_color=C_LAVENDER_TEXT, sub_color=C_MUTED, lw=1.3, title_size=10.5, sub_size=8.5)
    draw_box(ax, (3.95, 0.2), 3.1, 1.0, "Machine Learning", "XGBoost Classifier\nDelay Risk Estimation", bg=C_LAVENDER_FILL, border=C_LAVENDER_BORDER, title_color=C_LAVENDER_TEXT, sub_color=C_MUTED, lw=1.3, title_size=10.5, sub_size=8.5)
    draw_box(ax, (7.4, 0.2), 3.1, 1.0, "PDF Generator", "ReportLab Engine\nExecutive Report Output", bg=C_LAVENDER_FILL, border=C_LAVENDER_BORDER, title_color=C_LAVENDER_TEXT, sub_color=C_MUTED, lw=1.3, title_size=10.5, sub_size=8.5)

    # Connectors
    draw_arrow(ax, (5.5, 3.2), (5.5, 2.7), color=C_BLUE_BORDER, lw=1.5, style="<|-|>")
    draw_arrow(ax, (2.05, 1.7), (2.05, 1.2), color=C_SAGE_BORDER, lw=1.3, style="<|-|>")
    draw_arrow(ax, (5.5, 1.7), (5.5, 1.2), color=C_SAGE_BORDER, lw=1.3, style="<|-|>")
    draw_arrow(ax, (8.95, 1.7), (8.95, 1.2), color=C_SAGE_BORDER, lw=1.3, style="<|-|>")

    plt.tight_layout()
    out = DIAG_DIR / "architecture_pastel.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_data_pipeline():
    """Slide 8: Data Pipeline Diagram."""
    fig, ax = plt.subplots(figsize=(5.4, 4.6), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    steps = [
        ("1. File Upload", "Accepts CSV, XLSX, or JSON files", C_BLUE_FILL, C_BLUE_BORDER, C_BLUE_TEXT),
        ("2. Column Alias Mapping", "Standardizes different column names", C_SAGE_FILL, C_SAGE_BORDER, C_SAGE_TEXT),
        ("3. Feature Derivation", "Computes weekend, peak_hour & delay", C_LAVENDER_FILL, C_LAVENDER_BORDER, C_LAVENDER_TEXT),
        ("4. Dataset Validation", "Checks required prediction columns", C_BLUE_FILL, C_BLUE_BORDER, C_BLUE_TEXT),
        ("5. KPI & Chart Metrics", "Calculates revenue, orders & delays", C_SAGE_FILL, C_SAGE_BORDER, C_SAGE_TEXT),
    ]

    bw, bh = 4.8, 0.62
    for i, (title, sub, bg, border, tcol) in enumerate(steps):
        y = 3.8 - i * 0.8
        draw_box(ax, (0.3, y), bw, bh, title, sub, bg=bg, border=border, title_color=tcol, sub_color=C_MUTED, lw=1.2, title_size=10, sub_size=8.5)
        if i < len(steps) - 1:
            draw_arrow(ax, (2.7, y), (2.7, y - 0.18), color=border, lw=1.4)

    plt.tight_layout()
    out = DIAG_DIR / "data_pipeline_pastel.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_ml_pipeline():
    """Slide 9: ML Pipeline Diagram."""
    fig, ax = plt.subplots(figsize=(5.4, 4.6), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    steps = [
        ("1. Input Features", "10 operational conditions (weather, staff, etc.)", C_BLUE_FILL, C_BLUE_BORDER, C_BLUE_TEXT),
        ("2. Data Preprocessing", "One-Hot encoding & numeric scaling", C_SAGE_FILL, C_SAGE_BORDER, C_SAGE_TEXT),
        ("3. Imbalance Handling", "scale_pos_weight tuned for rare delays", C_LAVENDER_FILL, C_LAVENDER_BORDER, C_LAVENDER_TEXT),
        ("4. Model Selection", "XGBoost chosen based on highest F1-score", C_BLUE_FILL, C_BLUE_BORDER, C_BLUE_TEXT),
        ("5. Delay Prediction", "Outputs delay risk % & key driving factors", C_SAGE_FILL, C_SAGE_BORDER, C_SAGE_TEXT),
    ]

    bw, bh = 4.8, 0.62
    for i, (title, sub, bg, border, tcol) in enumerate(steps):
        y = 3.8 - i * 0.8
        draw_box(ax, (0.3, y), bw, bh, title, sub, bg=bg, border=border, title_color=tcol, sub_color=C_MUTED, lw=1.2, title_size=10, sub_size=8.5)
        if i < len(steps) - 1:
            draw_arrow(ax, (2.7, y), (2.7, y - 0.18), color=border, lw=1.4)

    plt.tight_layout()
    out = DIAG_DIR / "ml_pipeline_pastel.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_integration_flow():
    """Slide 10: Integration Diagram."""
    fig, ax = plt.subplots(figsize=(11.0, 1.4), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 1.4)
    ax.axis("off")

    nodes = [
        ("Web Browser", "User Interface", C_BLUE_FILL, C_BLUE_BORDER, C_BLUE_TEXT),
        ("Async Fetch", "REST Request", C_NEUTRAL_FILL, C_NEUTRAL_BORDER, C_CHARCOAL),
        ("FastAPI Server", "Route Handling", C_SAGE_FILL, C_SAGE_BORDER, C_SAGE_TEXT),
        ("Core Engine", "Pandas / ML", C_LAVENDER_FILL, C_LAVENDER_BORDER, C_LAVENDER_TEXT),
        ("JSON Response", "API Output", C_NEUTRAL_FILL, C_NEUTRAL_BORDER, C_CHARCOAL),
        ("Plotly Charts", "Render Graph", C_BLUE_FILL, C_BLUE_BORDER, C_BLUE_TEXT),
    ]

    bw, bh = 1.5, 0.95
    y = 0.22
    for i, (title, sub, bg, border, tcol) in enumerate(nodes):
        x = 0.25 + i * 1.8
        draw_box(ax, (x, y), bw, bh, title, sub, bg=bg, border=border, title_color=tcol, sub_color=C_MUTED, lw=1.2, title_size=9.5, sub_size=8)
        if i < len(nodes) - 1:
            draw_arrow(ax, (x + bw, y + bh/2), (x + bw + 0.3, y + bh/2), color=border, lw=1.4)

    plt.tight_layout()
    out = DIAG_DIR / "integration_pastel.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


if __name__ == "__main__":
    generate_system_flow()
    generate_architecture()
    generate_data_pipeline()
    generate_ml_pipeline()
    generate_integration_flow()
