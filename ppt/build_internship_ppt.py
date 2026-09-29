"""Build the DeliverWise internship PPT (simple academic style)."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent
SHOTS = ROOT / "screenshots"
DIAG = ROOT / "diagrams"
OUT = ROOT / "DeliverWise_Internship_Presentation.pptx"
OUT_ALT = ROOT / "DeliverWise_Internship_Presentation_v2.pptx"

NAVY = RGBColor(0x1B, 0x3A, 0x5F)
GOLD = RGBColor(0xB8, 0x8A, 0x44)
IVORY = RGBColor(0xF6, 0xF3, 0xEC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT = RGBColor(0x2D, 0x32, 0x38)
MUTED = RGBColor(0x5C, 0x64, 0x6E)
TEAL = RGBColor(0x2E, 0x6B, 0x8A)

MN = "#1B3A5F"
MG = "#B88A44"
MI = "#F6F3EC"
MT = "#2D3238"
ML = "#E8EEF4"


def _set_run(run, size=16, bold=False, color=TEXT, name="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = name


def add_rect(slide, l, t, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
    s.shadow.inherit = False
    return s


def add_round(slide, l, t, w, h, fill, line=None):
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
    s.shadow.inherit = False
    return s


def add_tb(slide, l, t, w, h, text, size=16, bold=False, color=TEXT, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(l, t, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    _set_run(run, size=size, bold=bold, color=color)
    return box


def header_bar(slide, title, subtitle=None):
    add_rect(slide, Inches(0), Inches(0), Inches(13.333), Inches(0.92), NAVY)
    add_rect(slide, Inches(0), Inches(0.92), Inches(13.333), Inches(0.06), GOLD)
    add_tb(slide, Inches(0.45), Inches(0.18), Inches(12.4), Inches(0.42), title, 26, True, WHITE)
    if subtitle:
        add_tb(slide, Inches(0.45), Inches(0.55), Inches(12.4), Inches(0.32), subtitle, 13, False, RGBColor(0xD5, 0xDE, 0xE8))


def footer(slide, n):
    """No branded footer. Slide number only, small and unobtrusive."""
    add_tb(slide, Inches(12.55), Inches(7.18), Inches(0.55), Inches(0.22), str(n), 10, False, MUTED, PP_ALIGN.RIGHT)


BLACK = RGBColor(0x00, 0x00, 0x00)


def _center_run(p, text, size, bold=False, name="Times New Roman"):
    p.alignment = PP_ALIGN.CENTER
    run = p.add_run()
    run.text = text
    _set_run(run, size=size, bold=bold, color=BLACK, name=name)
    return run


def add_title_slide_like_friend(slide):
    """Same box positions as friend's rev2.pptx slide 1, with this intern's content."""
    add_rect(slide, Emu(0), Emu(0), Emu(12191999), Emu(6857365), WHITE)

    box = slide.shapes.add_textbox(Emu(1779639), Emu(845711), Emu(8139519), Emu(677108))
    tf = box.text_frame
    tf.word_wrap = True
    _center_run(tf.paragraphs[0], "INDUSTRIAL INTERNSHIP", 38)

    box = slide.shapes.add_textbox(Emu(1996360), Emu(1589158), Emu(7696530), Emu(1384995))
    tf = box.text_frame
    tf.word_wrap = True
    _center_run(tf.paragraphs[0], "DeliverWise", 24)
    p = tf.add_paragraph()
    _center_run(p, "Presented by", 20, True)
    p = tf.add_paragraph()
    _center_run(p, "Harsha Priya Putta  (Y23CM147)", 20, True)
    r = p.add_run()
    r.text = "  B.Tech - CSE (AI & ML)"
    _set_run(r, size=20, bold=True, color=BLACK, name="Times New Roman")

    logo = ROOT / "assets" / "user_logo.png"
    if not logo.exists():
        logo = ROOT / "assets" / "friend_logo.jpg"
    slide.shapes.add_picture(str(logo), Emu(5044786), Emu(2975226), Emu(1888920), Emu(1732345))

    box = slide.shapes.add_textbox(Emu(3050634), Emu(4509243), Emu(6104020), Emu(400110))
    tf = box.text_frame
    tf.word_wrap = True
    _center_run(tf.paragraphs[0], "R.V.R & J.C College of Engineering", 20, True)

    box = slide.shapes.add_textbox(Emu(2846353), Emu(4903063), Emu(6694447), Emu(1108532))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = "Internship Organization: "
    _set_run(r, size=20, bold=False, color=BLACK, name="Times New Roman")
    r = p.add_run()
    r.text = "Eduskills"
    _set_run(r, size=22, bold=False, color=BLACK, name="Times New Roman")
    p = tf.add_paragraph()
    _center_run(p, "02 April 2026 – 04 June 2026", 20, True)


def set_cell(cell, text, size=12, bold=False, fill=None, color=TEXT, align=PP_ALIGN.LEFT):
    cell.text = ""
    tf = cell.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    _set_run(run, size=size, bold=bold, color=color)
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill


def fill_table(table, rows, header=True):
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            is_h = header and r == 0
            set_cell(
                table.cell(r, c),
                val,
                size=12 if not is_h else 13,
                bold=is_h or c == 0,
                fill=NAVY if is_h else (IVORY if r % 2 == 0 else WHITE),
                color=WHITE if is_h else TEXT,
            )


def box_fig(ax, xy, w, h, text, fc="#FFFFFF", ec=MN, fs=10, bold=True, tc=MN):
    p = FancyBboxPatch(xy, w, h, boxstyle="round,pad=0.02,rounding_size=0.08", linewidth=1.6, facecolor=fc, edgecolor=ec)
    ax.add_patch(p)
    ax.text(xy[0] + w / 2, xy[1] + h / 2, text, ha="center", va="center", fontsize=fs, color=tc, fontweight="bold" if bold else "normal", wrap=True)


def arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle="-|>", color=MN, lw=1.6, mutation_scale=12))


def draw_system_flow():
    DIAG.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(13.2, 6.2), dpi=160)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 6.2)
    ax.axis("off")
    ax.set_title("System Flow – DeliverWise", fontsize=16, color=MN, fontweight="bold", pad=8)

    steps = [
        (0.35, 3.5, "Restaurant\noperations data\n(CSV / XLSX / JSON)"),
        (3.05, 3.5, "Upload &\ncolumn mapping"),
        (5.75, 3.5, "Dataset profile\n& feature check"),
        (8.45, 3.5, "Analytics /\nPrediction /\nRecommendations"),
        (11.15, 3.5, "Executive\nPDF report"),
    ]
    for i, (x, y, t) in enumerate(steps):
        box_fig(ax, (x, y), 1.85, 1.55, t, fc=ML if i != 4 else "#F4E8D0", fs=9)
        if i < len(steps) - 1:
            arrow(ax, x + 1.85, y + 0.78, steps[i + 1][0], y + 0.78)

    box_fig(ax, (0.35, 0.55), 3.9, 2.2, "Input\nOrders, weather, traffic,\nprep time, staff, branch", fc=MI, fs=10)
    box_fig(ax, (4.55, 0.55), 4.1, 2.2, "Processing\nFastAPI + Pandas\nXGBoost delay model\nRule-based tips", fc=MI, fs=10)
    box_fig(ax, (8.95, 0.55), 3.9, 2.2, "Output\nKPI charts, delay risk,\naction cards, PDF", fc=MI, fs=10)
    fig.tight_layout()
    path = DIAG / "system_flow.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def draw_architecture():
    fig, ax = plt.subplots(figsize=(13.2, 6.2), dpi=160)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 6.4)
    ax.axis("off")
    ax.set_title("System Architecture – DeliverWise", fontsize=16, color=MN, fontweight="bold", pad=8)

    layers = [
        (0.4, 5.15, 12.4, 0.95, "#1B3A5F", "white", "Presentation layer\nHTML, CSS, JavaScript, Bootstrap, Plotly  |  Home · Analytics · Prediction · Recommendations · Report"),
        (0.4, 3.85, 12.4, 0.95, "#2E6B8A", "white", "Application layer  –  FastAPI\nREST APIs for upload, KPIs, charts, predict, recommend, PDF"),
        (0.4, 2.15, 3.9, 1.4, ML, MN, "Data service\nMapping, profiling,\nKPI & chart queries"),
        (4.55, 2.15, 3.9, 1.4, ML, MN, "ML service\nPreprocessor +\nXGBoost delay model"),
        (8.7, 2.15, 4.1, 1.4, ML, MN, "Recommend + Report\nRule-based tips &\nPDF generation"),
        (0.4, 0.45, 6.0, 1.35, "#F4E8D0", MN, "Storage\nUploaded dataset (CSV)  ·  session-ready file"),
        (6.7, 0.45, 6.1, 1.35, "#F4E8D0", MN, "Model artifacts\nbest_model.joblib  ·  preprocessor.joblib"),
    ]
    for x, y, w, h, fc, tc, t in layers:
        box_fig(ax, (x, y), w, h, t, fc=fc, ec=MN, fs=10, tc=tc)
    fig.tight_layout()
    path = DIAG / "architecture.png"
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def draw_backend_visual():
    fig, ax = plt.subplots(figsize=(13.2, 6.35), dpi=170)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 13.2)
    ax.set_ylim(0, 6.35)
    ax.axis("off")

    ax.text(6.6, 6.1, "Backend pipeline (no source code)", ha="center", fontsize=13, color=MN, fontweight="bold")

    # pipeline
    pipe = [
        (0.3, 4.55, "1. Upload\nCSV / XLSX / JSON"),
        (2.85, 4.55, "2. Map columns\n& derive fields"),
        (5.4, 4.55, "3. Profile dataset\nreadiness check"),
        (7.95, 4.55, "4. Serve APIs\ncharts / predict"),
        (10.5, 4.55, "5. Outputs\nJSON + PDF"),
    ]
    for i, (x, y, t) in enumerate(pipe):
        box_fig(ax, (x, y), 2.3, 1.15, t, fc=ML if i < 4 else "#F4E8D0", fs=9)
        if i < 4:
            arrow(ax, x + 2.3, y + 0.55, pipe[i + 1][0], y + 0.55)

    # API cards
    apis = [
        (0.3, 2.35, "Dataset APIs", "POST /api/dataset/upload\nGET  /api/dataset/status\nGET  /api/dataset/profile"),
        (3.55, 2.35, "Analytics APIs", "GET /api/kpis\nGET /api/charts/*\n(order source, revenue,\ndelays, peak, weather, branch)"),
        (6.8, 2.35, "ML API", "GET  /api/predict/availability\nPOST /api/predict\n10 features → delay risk"),
        (10.05, 2.35, "Actions APIs", "GET /api/recommend\nGET /api/report/pdf"),
    ]
    for x, y, title, body in apis:
        box_fig(ax, (x, y + 1.05), 2.85, 0.42, title, fc=MN, tc="white", fs=10)
        box_fig(ax, (x, y), 2.85, 1.05, body, fc="white", fs=8, bold=False, tc=MT)

    box_fig(ax, (0.3, 0.25), 4.0, 1.85, "Machine learning\nModel: XGBoost (selected)\nAlso compared: Logistic Regression,\nRandom Forest\nTask: On Time vs Delayed", fc=MI, fs=9)
    box_fig(ax, (4.55, 0.25), 4.15, 1.85, "Inputs (10 features)\nSource, branch, distance, weather,\ntraffic, items, prep time,\npeak hour, weekend, staff", fc=MI, fs=9)
    box_fig(ax, (8.95, 0.25), 3.95, 1.85, "Output\nDelay label + risk %\nContributing factors\nRecommended action", fc="#F4E8D0", fs=9)

    path = DIAG / "backend_visual.png"
    fig.tight_layout()
    fig.savefig(path, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return path


def crop_top(src: Path, dest: Path, top_ratio=0.0, height_ratio=0.78):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    top = int(h * top_ratio)
    bottom = min(h, top + int(h * height_ratio))
    im.crop((0, top, w, bottom)).save(dest, quality=90)


def build():
    DIAG.mkdir(parents=True, exist_ok=True)
    flow = draw_system_flow()
    arch = draw_architecture()
    back = draw_backend_visual()

    thumbs = ROOT / "thumbs"
    thumbs.mkdir(exist_ok=True)
    mapping = {
        "home": SHOTS / "01_home_hero.png",
        "upload": SHOTS / "03_upload_success.png",
        "analytics": SHOTS / "04_analytics.png",
        "predict": SHOTS / "05_predict.png",
        "recommend": SHOTS / "06_recommend.png",
        "report": SHOTS / "07_report.png",
    }
    for key, src in mapping.items():
        crop_top(src, thumbs / f"{key}.jpg", 0.0, 0.82 if key != "upload" else 0.9)

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # 1 Title — same box positions as friend's rev2.pptx slide 1
    s = prs.slides.add_slide(blank)
    add_title_slide_like_friend(s)

    # 2 Org
    s = prs.slides.add_slide(blank)
    header_bar(s, "Internship Organization", "Eduskills  ·  Celonis partnership context")
    footer(s, 2)
    add_round(s, Inches(0.45), Inches(1.25), Inches(6.05), Inches(5.7), WHITE, RGBColor(0xD5, 0xDC, 0xE3))
    add_round(s, Inches(6.8), Inches(1.25), Inches(6.05), Inches(5.7), WHITE, RGBColor(0xD5, 0xDC, 0xE3))
    add_rect(s, Inches(0.45), Inches(1.25), Inches(6.05), Inches(0.55), NAVY)
    add_rect(s, Inches(6.8), Inches(1.25), Inches(6.05), Inches(0.55), TEAL)
    add_tb(s, Inches(0.6), Inches(1.32), Inches(5.7), Inches(0.42), "EduSkills", 20, True, WHITE)
    add_tb(s, Inches(6.95), Inches(1.32), Inches(5.7), Inches(0.42), "Celonis", 20, True, WHITE)
    edu = (
        "EduSkills is a skill-development platform that connects students with industry-aligned virtual internships and training programs.\n\n"
        "It provides structured internship tracks, project-based learning, and exposure to tools used in real organizations.\n\n"
        "This internship was completed through EduSkills (duration: 02 April 2026 – 04 June 2026)."
    )
    cel = (
        "Celonis is a process-mining and process-intelligence company. It helps organizations see how work actually runs and find delays in business processes.\n\n"
        "EduSkills partners with Celonis so students can learn process analysis and business-operations thinking.\n\n"
        "DeliverWise applies the same idea to restaurant operations: find delay drivers and suggest actions."
    )
    add_tb(s, Inches(0.7), Inches(2.0), Inches(5.55), Inches(4.6), edu, 15)
    add_tb(s, Inches(7.05), Inches(2.0), Inches(5.55), Inches(4.6), cel, 15)

    # 3 Project title
    s = prs.slides.add_slide(blank)
    header_bar(s, "Project Title")
    footer(s, 3)
    add_tb(s, Inches(0.6), Inches(1.25), Inches(12.1), Inches(0.7), "DeliverWise – AI-Powered Restaurant Analytics & Delivery Prediction Platform", 22, True, NAVY, PP_ALIGN.CENTER)
    qs = [
        ("What happened?", "Analytics dashboard for orders, revenue, delivery time, and delay rate across branches and channels."),
        ("What will happen?", "Machine-learning delay prediction from operational conditions (traffic, weather, staff, distance, peak hour)."),
        ("What should we do?", "Rule-based recommendations with evidence, plus an executive PDF report for managers."),
    ]
    for i, (h, b) in enumerate(qs):
        top = Inches(2.15 + i * 1.55)
        add_round(s, Inches(1.4), top, Inches(10.5), Inches(1.4), WHITE, RGBColor(0xD5, 0xDC, 0xE3))
        add_rect(s, Inches(1.4), top, Inches(0.12), Inches(1.4), GOLD if i else NAVY)
        add_tb(s, Inches(1.8), top + Inches(0.15), Inches(9.8), Inches(0.4), h, 18, True, NAVY)
        add_tb(s, Inches(1.8), top + Inches(0.55), Inches(9.8), Inches(0.7), b, 15, False, MUTED)

    # 4 Abstract
    s = prs.slides.add_slide(blank)
    header_bar(s, "Abstract")
    footer(s, 4)
    abstract = (
        "Restaurants that serve dine-in, takeaway, Swiggy, and Zomato orders need a clear view of delays, not only total sales. "
        "DeliverWise is an internal decision-support web application built during this internship. "
        "A manager uploads restaurant operations data (CSV, Excel, or JSON). The system maps columns, checks which features are available, and then unlocks analytics, delay prediction, recommendations, and reporting.\n\n"
        "The analytics module shows KPIs and interactive charts. The prediction module uses a trained XGBoost model to estimate whether an order is likely to be delayed and lists contributing factors. "
        "The recommendations module applies simple rules on the uploaded data and shows prioritized actions with evidence. "
        "An executive PDF report summarizes performance, bottlenecks, and next steps.\n\n"
        "The project is implemented with HTML, CSS, JavaScript, and Bootstrap on the front end, and FastAPI, Pandas, and scikit-learn/XGBoost on the back end. "
        "It is a dashboard for restaurant operations, not a food-ordering application."
    )
    add_round(s, Inches(0.55), Inches(1.25), Inches(12.2), Inches(5.7), WHITE, RGBColor(0xD5, 0xDC, 0xE3))
    add_tb(s, Inches(0.85), Inches(1.5), Inches(11.6), Inches(5.2), abstract, 16)

    # 5 Requirements
    s = prs.slides.add_slide(blank)
    header_bar(s, "Requirement Specification", "Hardware and software used for development")
    footer(s, 5)
    add_tb(s, Inches(0.5), Inches(1.15), Inches(6), Inches(0.35), "Hardware requirements", 16, True, NAVY)
    add_tb(s, Inches(6.9), Inches(1.15), Inches(6), Inches(0.35), "Software requirements", 16, True, NAVY)
    t1 = s.shapes.add_table(5, 2, Inches(0.5), Inches(1.55), Inches(5.9), Inches(4.6)).table
    t1.columns[0].width = Inches(2.2)
    t1.columns[1].width = Inches(3.7)
    fill_table(
        t1,
        [
            ["Item", "Specification"],
            ["Processor", "Intel / AMD dual-core or higher"],
            ["Memory", "8 GB RAM (minimum)"],
            ["Storage", "SSD with 10 GB free space"],
            ["Display", "1366 × 768 or higher"],
        ],
    )
    t2 = s.shapes.add_table(8, 2, Inches(6.9), Inches(1.55), Inches(5.95), Inches(5.4)).table
    t2.columns[0].width = Inches(2.15)
    t2.columns[1].width = Inches(3.8)
    fill_table(
        t2,
        [
            ["Item", "Specification"],
            ["OS", "Windows 10 / 11"],
            ["Language", "Python 3.11+, JavaScript"],
            ["Backend", "FastAPI, Pandas, joblib"],
            ["ML", "scikit-learn, XGBoost"],
            ["Frontend", "HTML, CSS, Bootstrap, Plotly"],
            ["IDE", "VS Code / Cursor"],
            ["Browser", "Chrome / Edge"],
        ],
    )

    # 6 Flow
    s = prs.slides.add_slide(blank)
    header_bar(s, "System Flow Diagram")
    footer(s, 6)
    s.shapes.add_picture(str(flow), Inches(0.35), Inches(1.15), Inches(12.6), Inches(5.95))

    # 7 Architecture
    s = prs.slides.add_slide(blank)
    header_bar(s, "System Architecture")
    footer(s, 7)
    s.shapes.add_picture(str(arch), Inches(0.35), Inches(1.15), Inches(12.6), Inches(5.95))

    # 8 Frontend visual
    s = prs.slides.add_slide(blank)
    header_bar(s, "Implementation – Frontend", "Five pages of the dashboard (screenshots from the running app)")
    footer(s, 8)
    tiles = [
        ("Home", thumbs / "home.jpg"),
        ("Analytics", thumbs / "analytics.jpg"),
        ("Prediction", thumbs / "predict.jpg"),
        ("Recommendations", thumbs / "recommend.jpg"),
        ("Report", thumbs / "report.jpg"),
    ]
    # 3 on top, 2 on bottom centered
    positions = [
        (0.35, 1.18),
        (4.55, 1.18),
        (8.75, 1.18),
        (2.45, 4.18),
        (6.65, 4.18),
    ]
    tw, th = 4.05, 2.45
    for (label, img), (x, y) in zip(tiles, positions):
        add_round(s, Inches(x), Inches(y), Inches(tw), Inches(th + 0.38), WHITE, RGBColor(0xD0, 0xD7, 0xDE))
        s.shapes.add_picture(str(img), Inches(x + 0.08), Inches(y + 0.08), Inches(tw - 0.16), Inches(th - 0.12))
        add_tb(s, Inches(x), Inches(y + th - 0.02), Inches(tw), Inches(0.35), label, 13, True, NAVY, PP_ALIGN.CENTER)

    # 9 Backend visual
    s = prs.slides.add_slide(blank)
    header_bar(s, "Implementation – Backend & ML", "Pipeline, APIs, and delay model — shown as a diagram, not code")
    footer(s, 9)
    s.shapes.add_picture(str(back), Inches(0.25), Inches(1.08), Inches(12.85), Inches(6.05))

    # 10-14 test cases
    cases = [
        (10, "TC-01", "Uploading the dataset", "The file is accepted, a success message is shown with dataset name and row count, and the other modules become available.", thumbs / "upload.jpg"),
        (11, "TC-02", "Analytics dashboard", "KPI cards (orders, revenue, average delivery time, delay %) and charts load for the uploaded data.", thumbs / "analytics.jpg"),
        (12, "TC-03", "Delay prediction", "After submitting order conditions, the page shows delay label, delay risk percentage, contributing factors, and a recommended action.", thumbs / "predict.jpg"),
        (13, "TC-04", "Recommendations", "Prioritized recommendation cards appear with title, action text, priority badge, and evidence from the dataset.", thumbs / "recommend.jpg"),
        (14, "TC-05", "Executive report download", "The Report page lists PDF contents and provides Generate & Download PDF for the active dataset.", thumbs / "report.jpg"),
    ]
    for n, tc, name, expected, img in cases:
        s = prs.slides.add_slide(blank)
        header_bar(s, f"Test Case  –  {tc}", name)
        footer(s, n)
        add_round(s, Inches(0.4), Inches(1.18), Inches(4.35), Inches(5.85), WHITE, RGBColor(0xD5, 0xDC, 0xE3))
        add_tb(s, Inches(0.6), Inches(1.35), Inches(4.0), Inches(0.3), "Test case number", 12, True, GOLD)
        add_tb(s, Inches(0.6), Inches(1.65), Inches(4.0), Inches(0.35), tc, 22, True, NAVY)
        add_tb(s, Inches(0.6), Inches(2.15), Inches(4.0), Inches(0.3), "Name", 12, True, GOLD)
        add_tb(s, Inches(0.6), Inches(2.45), Inches(4.0), Inches(0.7), name, 16, True, TEXT)
        add_tb(s, Inches(0.6), Inches(3.2), Inches(4.0), Inches(0.3), "Expected result", 12, True, GOLD)
        add_tb(s, Inches(0.6), Inches(3.5), Inches(4.0), Inches(3.2), expected, 14, False, MUTED)
        add_round(s, Inches(4.95), Inches(1.18), Inches(7.95), Inches(5.85), WHITE, RGBColor(0xD5, 0xDC, 0xE3))
        add_tb(s, Inches(5.15), Inches(1.28), Inches(7.55), Inches(0.32), "Screenshot", 12, True, GOLD)
        s.shapes.add_picture(str(img), Inches(5.15), Inches(1.65), Inches(7.55), Inches(5.15))

    # 15 Thank you
    s = prs.slides.add_slide(blank)
    add_rect(s, Inches(0), Inches(0), Inches(13.333), Inches(7.5), NAVY)
    add_rect(s, Inches(0), Inches(3.55), Inches(13.333), Inches(0.08), GOLD)
    add_tb(s, Inches(0.5), Inches(2.7), Inches(12.3), Inches(0.9), "Thank You", 54, True, WHITE, PP_ALIGN.CENTER)

    try:
        prs.save(OUT)
        print("SAVED", OUT)
    except PermissionError:
        prs.save(OUT_ALT)
        print("LOCKED", OUT)
        print("SAVED", OUT_ALT)


if __name__ == "__main__":
    build()
