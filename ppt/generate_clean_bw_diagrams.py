"""Generate clean, elegant, simple black-and-white academic diagrams for slides 6, 7, 8, 9, 10."""

from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle

DIAG_DIR = Path("ppt/diagrams")
DIAG_DIR.mkdir(parents=True, exist_ok=True)

C_BG = "#FFFFFF"
C_BLACK = "#000000"
C_DARK = "#111111"
C_GRAY_BOX = "#F7F7F7"

plt.rcParams["font.family"] = "serif"
plt.rcParams["font.serif"] = ["Times New Roman", "DejaVu Serif", "serif"]


def draw_box(ax, xy, w, h, title, subtitle="", bg="#FFFFFF", border="#000000", title_size=11, sub_size=9.5, lw=1.2, radius=0.02):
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
        ax.text(cx, cy_title, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=C_BLACK)
        ax.text(cx, cy_sub, subtitle, ha="center", va="center", fontsize=sub_size, color=C_DARK)
    else:
        cy = xy[1] + h / 2
        ax.text(cx, cy, title, ha="center", va="center", fontsize=title_size, fontweight="bold", color=C_BLACK)


def draw_arrow(ax, p1, p2, lw=1.4, style="-|>"):
    ax.annotate(
        "", xy=p2, xytext=p1,
        arrowprops=dict(
            arrowstyle=style,
            color=C_BLACK,
            lw=lw,
            mutation_scale=13,
            shrinkA=2,
            shrinkB=2,
            capstyle="round"
        )
    )


def generate_system_flow():
    """Slide 6: Clean, simple, easy-to-explain linear system flow."""
    fig, ax = plt.subplots(figsize=(11.0, 3.8), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 3.8)
    ax.axis("off")

    steps = [
        ("1. Dataset Upload", "Upload CSV / Excel file\nFormat & schema checks"),
        ("2. Data Processing", "Column alias mapping\nFeature derivation"),
        ("3. Model Inference", "XGBoost classifier\nDelay risk probability"),
        ("4. Insights & Tips", "Analytics aggregations\nRule recommendations"),
        ("5. Output / Report", "Interactive charts\nExecutive PDF report"),
    ]

    bw, bh = 1.85, 1.4
    y = 1.2
    for i, (title, sub) in enumerate(steps):
        x = 0.35 + i * 2.15
        draw_box(ax, (x, y), bw, bh, title, sub, bg="#FAFAFA" if i%2==0 else "#FFFFFF", border="#000000", lw=1.3, title_size=10.5, sub_size=9)
        if i < len(steps) - 1:
            draw_arrow(ax, (x + bw, y + bh/2), (x + bw + 0.3, y + bh/2), lw=1.5)

    plt.tight_layout()
    out = DIAG_DIR / "system_flow_simple.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_architecture():
    """Slide 7: Simple 3-Tier Architecture Diagram (User -> Frontend -> Backend -> Data/ML)."""
    fig, ax = plt.subplots(figsize=(11.0, 4.6), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    # Tier 1: Client
    draw_box(ax, (0.5, 3.2), 10.0, 1.0, "Frontend (Client Layer)", "User Interface  •  HTML, CSS, JavaScript, Bootstrap 5, Plotly.js Visualizations", bg="#FAFAFA", border="#000000", lw=1.3, title_size=11, sub_size=9.5)

    # Tier 2: Backend REST APIs
    draw_box(ax, (0.5, 1.7), 10.0, 1.0, "Backend API (Server Layer)", "FastAPI Framework (Python)  •  REST Endpoints  •  Data & Model Controllers", bg="#FFFFFF", border="#000000", lw=1.3, title_size=11, sub_size=9.5)

    # Tier 3: Core Modules (Data, ML, Report)
    draw_box(ax, (0.5, 0.2), 3.1, 1.0, "Data Processing", "Pandas & NumPy\nColumn Mapping & KPIs", bg="#FAFAFA", border="#000000", lw=1.3, title_size=10.5, sub_size=8.5)
    draw_box(ax, (3.95, 0.2), 3.1, 1.0, "Machine Learning", "XGBoost Classifier\nDelay Risk Estimation", bg="#FAFAFA", border="#000000", lw=1.3, title_size=10.5, sub_size=8.5)
    draw_box(ax, (7.4, 0.2), 3.1, 1.0, "PDF Generator", "ReportLab Engine\nExecutive Report Output", bg="#FAFAFA", border="#000000", lw=1.3, title_size=10.5, sub_size=8.5)

    # Connectors
    draw_arrow(ax, (5.5, 3.2), (5.5, 2.7), lw=1.5, style="<|-|>")
    draw_arrow(ax, (2.05, 1.7), (2.05, 1.2), lw=1.3, style="<|-|>")
    draw_arrow(ax, (5.5, 1.7), (5.5, 1.2), lw=1.3, style="<|-|>")
    draw_arrow(ax, (8.95, 1.7), (8.95, 1.2), lw=1.3, style="<|-|>")

    plt.tight_layout()
    out = DIAG_DIR / "architecture_simple.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_data_pipeline():
    """Slide 8: Simple Data Pipeline Diagram."""
    fig, ax = plt.subplots(figsize=(5.4, 4.6), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    steps = [
        ("1. File Upload", "Accepts CSV, XLSX, or JSON files"),
        ("2. Column Alias Mapping", "Standardizes different column names"),
        ("3. Feature Derivation", "Computes weekend, peak_hour & delay"),
        ("4. Dataset Validation", "Checks required prediction columns"),
        ("5. KPI & Chart Metrics", "Calculates revenue, orders & delays"),
    ]

    bw, bh = 4.8, 0.62
    for i, (title, sub) in enumerate(steps):
        y = 3.8 - i * 0.8
        draw_box(ax, (0.3, y), bw, bh, title, sub, bg="#FAFAFA" if i%2==0 else "#FFFFFF", border="#000000", lw=1.2, title_size=10, sub_size=8.5)
        if i < len(steps) - 1:
            draw_arrow(ax, (2.7, y), (2.7, y - 0.18), lw=1.4)

    plt.tight_layout()
    out = DIAG_DIR / "data_pipeline_simple.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_ml_pipeline():
    """Slide 9: Simple ML Pipeline Diagram."""
    fig, ax = plt.subplots(figsize=(5.4, 4.6), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 5.4)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    steps = [
        ("1. Input Features", "10 operational conditions (weather, staff, etc.)"),
        ("2. Data Preprocessing", "One-Hot encoding & numeric scaling"),
        ("3. Imbalance Handling", "scale_pos_weight tuned for rare delays"),
        ("4. Model Selection", "XGBoost chosen based on highest F1-score"),
        ("5. Delay Prediction", "Outputs delay risk % & key driving factors"),
    ]

    bw, bh = 4.8, 0.62
    for i, (title, sub) in enumerate(steps):
        y = 3.8 - i * 0.8
        draw_box(ax, (0.3, y), bw, bh, title, sub, bg="#FAFAFA" if i%2==0 else "#FFFFFF", border="#000000", lw=1.2, title_size=10, sub_size=8.5)
        if i < len(steps) - 1:
            draw_arrow(ax, (2.7, y), (2.7, y - 0.18), lw=1.4)

    plt.tight_layout()
    out = DIAG_DIR / "ml_pipeline_simple.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


def generate_integration_flow():
    """Slide 10: Simple Integration Diagram."""
    fig, ax = plt.subplots(figsize=(11.0, 1.4), dpi=300)
    fig.patch.set_facecolor(C_BG)
    ax.set_facecolor(C_BG)
    ax.set_xlim(0, 11.0)
    ax.set_ylim(0, 1.4)
    ax.axis("off")

    nodes = [
        ("Web Browser", "User Interface"),
        ("Async Fetch", "REST Request"),
        ("FastAPI Server", "Route Handling"),
        ("Core Engine", "Pandas / ML"),
        ("JSON Response", "API Output"),
        ("Plotly Charts", "Render Graph"),
    ]

    bw, bh = 1.5, 0.95
    y = 0.22
    for i, (title, sub) in enumerate(nodes):
        x = 0.25 + i * 1.8
        draw_box(ax, (x, y), bw, bh, title, sub, bg="#FAFAFA" if i%2==0 else "#FFFFFF", border="#000000", lw=1.2, title_size=9.5, sub_size=8)
        if i < len(nodes) - 1:
            draw_arrow(ax, (x + bw, y + bh/2), (x + bw + 0.3, y + bh/2), lw=1.4)

    plt.tight_layout()
    out = DIAG_DIR / "integration_simple.png"
    plt.savefig(out, bbox_inches="tight", facecolor=C_BG)
    plt.close()
    print("Generated", out)


if __name__ == "__main__":
    generate_system_flow()
    generate_architecture()
    generate_data_pipeline()
    generate_ml_pipeline()
    generate_integration_flow()
