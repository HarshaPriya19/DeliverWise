"""DeliverWise Master Presentation Builder with Cohesive Pastel & Professional Theme.

Features:
- Slide 1 remains 100% EXACTLY unchanged as requested.
- Cohesive sophisticated muted/pastel palette across all slides (Dusty Blue, Soft Sage, Muted Lavender, Slate).
- Clean subtle lines, elegant headers with subtle accent bars.
- Professional light code cards with crisp readable syntax highlighting.
- High-resolution diagrams with matched pastel palette.
- Side-by-side tables and test cases with subtle status badges.
- Clean framing for output screenshots and PDF deliverables.
- Slide 16 remains pure, elegant, centered 'Thank You'.
"""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent
SHOTS = ROOT / "screenshots"
DIAG = ROOT / "diagrams"
ASSETS = ROOT / "assets"

OUT_FILE = ROOT / "review2_ppt.pptx"
OUT_ALT1 = ROOT / "review2_ppt_v2.pptx"
OUT_ALT2 = ROOT / "review2_ppt_v3.pptx"
OUT_ALT3 = ROOT / "review2_ppt_v4.pptx"

# Cohesive Sophisticated Theme Palette
CLR_BG = RGBColor(0xFF, 0xFF, 0xFF)           # Pure White
CLR_CHARCOAL = RGBColor(0x1E, 0x29, 0x3B)     # Deep Charcoal (#1E293B)
CLR_MUTED = RGBColor(0x47, 0x55, 0x69)        # Slate Gray (#475569)
CLR_BORDER_LIGHT = RGBColor(0xE2, 0xE8, 0xF0) # Light Hairline (#E2E8F0)
CLR_BORDER = RGBColor(0xCB, 0xD5, 0xE1)       # Subtle Border (#CBD5E1)

# Pastel Accents
CLR_BLUE_FILL = RGBColor(0xF0, 0xF5, 0xF9)    # Dusty Blue Fill
CLR_BLUE_BORDER = RGBColor(0x5C, 0x82, 0x9E)  # Dusty Blue Border
CLR_BLUE_TEXT = RGBColor(0x20, 0x43, 0x5E)    # Dusty Blue Text

CLR_SAGE_FILL = RGBColor(0xEF, 0xF5, 0xF1)    # Soft Sage Fill
CLR_SAGE_BORDER = RGBColor(0x6B, 0x98, 0x80)  # Soft Sage Border
CLR_SAGE_TEXT = RGBColor(0x28, 0x54, 0x3E)    # Soft Sage Text

CLR_LAVENDER_FILL = RGBColor(0xF4, 0xF2, 0xF8)# Muted Lavender Fill
CLR_LAVENDER_BORDER = RGBColor(0x8D, 0x7F, 0xA8)# Muted Lavender Border
CLR_LAVENDER_TEXT = RGBColor(0x4A, 0x3B, 0x66)# Muted Lavender Text

CLR_NEUTRAL_FILL = RGBColor(0xF8, 0xFA, 0xFC) # Slate Neutral Card Fill

# Syntax Highlighting for Light Code Cards
CLR_CODE_BG = RGBColor(0xF8, 0xFA, 0xFC)
CLR_CODE_TAB = RGBColor(0xEE, 0xF2, 0xF6)
CLR_CODE_TEXT = RGBColor(0x0F, 0x17, 0x2A)
CLR_CODE_KW = RGBColor(0x1E, 0x40, 0xAF)       # Deep Royal Blue
CLR_CODE_STR = RGBColor(0x04, 0x78, 0x57)      # Deep Emerald
CLR_CODE_COMMENT = RGBColor(0x64, 0x74, 0x8B)  # Slate Muted
CLR_CODE_FN = RGBColor(0x6D, 0x28, 0xD9)       # Deep Purple

FONT_SERIF = "Times New Roman"
FONT_SANS = "Calibri"
FONT_CODE = "Courier New"


def set_run(run, text, size=14, bold=False, italic=False, color=CLR_CHARCOAL, name=FONT_SERIF):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = name


def add_slide_header(slide, title_text, accent_color=CLR_BLUE_BORDER):
    """Clean academic slide header with subtle pastel indicator line."""
    # Subtle accent marker
    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.55), Inches(0.06), Inches(0.52))
    accent.fill.solid()
    accent.fill.fore_color.rgb = accent_color
    accent.line.fill.background()
    accent.shadow.inherit = False

    # Header text
    tbox = slide.shapes.add_textbox(Inches(0.95), Inches(0.52), Inches(11.5), Inches(0.6))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_run(p.add_run(), title_text, size=23, bold=True, color=CLR_CHARCOAL, name=FONT_SERIF)


def add_card(slide, l, t, w, h, bg=CLR_NEUTRAL_FILL, border=CLR_BORDER, lw=1.0):
    """Draw a subtle rounded container card."""
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = bg
    s.line.color.rgb = border
    s.line.width = Pt(lw)
    s.shadow.inherit = False
    return s


def create_code_box(slide, l, t, w, h, title, code_lines):
    """Draw a professional light technical code card."""
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = CLR_CODE_BG
    s.line.color.rgb = CLR_BORDER
    s.line.width = Pt(1.0)
    s.shadow.inherit = False

    # Header tab
    tab = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, Inches(0.32))
    tab.fill.solid()
    tab.fill.fore_color.rgb = CLR_CODE_TAB
    tab.line.color.rgb = CLR_BORDER_LIGHT
    tab.line.width = Pt(0.75)
    tab.shadow.inherit = False

    tbox = slide.shapes.add_textbox(l + Inches(0.14), t + Inches(0.04), w - Inches(0.28), Inches(0.24))
    tf = tbox.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_run(p.add_run(), title, size=10, bold=True, color=CLR_BLUE_TEXT, name=FONT_CODE)

    # Code body
    tbox_c = slide.shapes.add_textbox(l + Inches(0.14), t + Inches(0.36), w - Inches(0.28), h - Inches(0.4))
    tf_c = tbox_c.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0

    for i, line_parts in enumerate(code_lines):
        p_c = tf_c.paragraphs[0] if i == 0 else tf_c.add_paragraph()
        for token_text, token_type in line_parts:
            color = CLR_CODE_TEXT
            bold = False
            italic = False
            if token_type == "kw":
                color = CLR_CODE_KW
                bold = True
            elif token_type == "str":
                color = CLR_CODE_STR
                bold = True
            elif token_type == "comment":
                color = CLR_CODE_COMMENT
                italic = True
            elif token_type == "fn":
                color = CLR_CODE_FN
                bold = True
            run = p_c.add_run()
            set_run(run, token_text, size=10, bold=bold, italic=italic, color=color, name=FONT_CODE)


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Title Slide (STRICTLY UNCHANGED AS REQUESTED BY USER)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)

    # 1. INDUSTRIAL INTERNSHIP
    box1 = s1.shapes.add_textbox(Inches(1.0), Inches(0.9), Inches(11.333), Inches(0.75))
    tf1 = box1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "INDUSTRIAL INTERNSHIP", size=42, bold=True, color=RGBColor(0, 0, 0), name="Arial")

    # 2. Track Title
    box2 = s1.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(11.333), Inches(0.5))
    tf2 = box2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "BUSINESS ANALYST VIRTUAL INTERNSHIP", size=20, bold=True, color=RGBColor(0, 0, 0), name="Arial")

    # 3. College Logo
    logo_path = ASSETS / "user_logo.png"
    if not logo_path.exists():
        logo_path = ASSETS / "friend_logo.jpg"
    logo_w = Inches(1.9)
    logo_h = Inches(1.9)
    logo_left = (prs.slide_width - logo_w) / 2
    s1.shapes.add_picture(str(logo_path), logo_left, Inches(2.55), logo_w, logo_h)

    # 4. Bottom Details Block
    box3 = s1.shapes.add_textbox(Inches(1.5), Inches(4.75), Inches(10.333), Inches(2.2))
    tf3 = box3.text_frame
    tf3.word_wrap = True
    tf3.margin_left = tf3.margin_top = tf3.margin_right = tf3.margin_bottom = 0

    p1 = tf3.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    set_run(p1.add_run(), "Harsha Priya Putta  ( Y23CM147 )", size=18, bold=False, color=RGBColor(0, 0, 0), name="Arial")

    p2 = tf3.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(6)
    set_run(p2.add_run(), "R.V.R. & J.C. College of Engineering", size=17, bold=False, color=RGBColor(0, 0, 0), name="Arial")

    p3 = tf3.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(6)
    set_run(p3.add_run(), "Organization: Eduskills", size=16, bold=False, color=RGBColor(0, 0, 0), name="Arial")

    p4 = tf3.add_paragraph()
    p4.alignment = PP_ALIGN.CENTER
    p4.space_before = Pt(6)
    set_run(p4.add_run(), "Duration: 02 April 2026 – 04 June 2026", size=16, bold=False, color=RGBColor(0, 0, 0), name="Arial")

    # =========================================================================
    # SLIDE 2: Internship Organization Details (Company Profile)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_slide_header(s2, "Company Profile :", CLR_BLUE_BORDER)

    # Left Container Card: EduSkills
    add_card(s2, Inches(0.8), Inches(1.35), Inches(5.7), Inches(5.4), bg=CLR_BLUE_FILL, border=CLR_BLUE_BORDER)
    tbox_e = s2.shapes.add_textbox(Inches(1.05), Inches(1.55), Inches(5.2), Inches(5.0))
    tf_e = tbox_e.text_frame
    tf_e.word_wrap = True
    tf_e.margin_left = tf_e.margin_top = tf_e.margin_right = tf_e.margin_bottom = 0

    p = tf_e.paragraphs[0]
    set_run(p.add_run(), "EduSkills Foundation :", size=19, bold=True, color=CLR_BLUE_TEXT, name=FONT_SERIF)

    edu_points = [
        "EduSkills is a non-profit organization that enables industry-aligned technical education and virtual internships for students across India.",
        "It provides structured training programs, project-based curriculum, and hands-on exposure to standard industrial technologies.",
        "Internship Duration: 02 April 2026 – 04 June 2026.",
    ]
    for pt in edu_points:
        p = tf_e.add_paragraph()
        p.space_before = Pt(12)
        set_run(p.add_run(), "•  " + pt, size=15.5, bold=False, color=CLR_CHARCOAL, name=FONT_SERIF)

    # Right Container Card: Celonis
    add_card(s2, Inches(6.8), Inches(1.35), Inches(5.7), Inches(5.4), bg=CLR_SAGE_FILL, border=CLR_SAGE_BORDER)
    tbox_c = s2.shapes.add_textbox(Inches(7.05), Inches(1.55), Inches(5.2), Inches(5.0))
    tf_c = tbox_c.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0

    p = tf_c.paragraphs[0]
    set_run(p.add_run(), "Celonis Platform (Process Intelligence Partner) :", size=19, bold=True, color=CLR_SAGE_TEXT, name=FONT_SERIF)

    cel_points = [
        "Celonis is a global leader in Process Mining and execution management software.",
        "It focuses on identifying friction, operational delays, and throughput bottlenecks in enterprise business workflows.",
        "DeliverWise applies these process-analysis concepts to multi-channel restaurant operations (Dine-in, Takeaway, Swiggy, Zomato) to analyze delays and suggest operational actions.",
    ]
    for pt in cel_points:
        p = tf_c.add_paragraph()
        p.space_before = Pt(12)
        set_run(p.add_run(), "•  " + pt, size=15.5, bold=False, color=CLR_CHARCOAL, name=FONT_SERIF)

    # =========================================================================
    # SLIDE 3: Project Title (Highlighting the 3 Core Questions)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_slide_header(s3, "Project Title :", CLR_BLUE_BORDER)

    tbox = s3.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(11.7), Inches(5.6))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    set_run(p.add_run(), "DeliverWise – AI-Powered Restaurant Analytics & Delivery Prediction Platform", size=21, bold=True, color=CLR_BLUE_TEXT, name=FONT_SERIF)

    p = tf.add_paragraph()
    p.space_before = Pt(10)
    set_run(p.add_run(), "DeliverWise is an internal decision-support dashboard built to analyze operational restaurant data and answer three essential questions:", size=16, italic=True, color=CLR_MUTED, name=FONT_SERIF)

    questions = [
        ("1. What happened?", "Analytics Dashboard — Tracks total orders, revenue, average delivery duration, and delay rates across branches and order channels (Dine-in, Takeaway, Swiggy, Zomato) using interactive filters.", CLR_BLUE_FILL, CLR_BLUE_BORDER, CLR_BLUE_TEXT),
        ("2. What will happen?", "Delivery Delay Prediction — Uses a trained Machine Learning classification model (XGBoost) to forecast whether an incoming order is likely to be delayed based on distance, prep time, staff count, weather, and peak hours.", CLR_SAGE_FILL, CLR_SAGE_BORDER, CLR_SAGE_TEXT),
        ("3. What should we do?", "Prescriptive Recommendations & Executive Report — Generates prioritized operational guidance cards with dataset evidence, and provides an automated downloadable executive PDF report for management.", CLR_LAVENDER_FILL, CLR_LAVENDER_BORDER, CLR_LAVENDER_TEXT),
    ]

    for i, (q_title, q_desc, bg, border, tcol) in enumerate(questions):
        y = Inches(2.4 + i * 1.55)
        add_card(s3, Inches(0.8), y, Inches(11.7), Inches(1.38), bg=bg, border=border, lw=1.0)
        
        tbox_q = s3.shapes.add_textbox(Inches(1.05), y + Inches(0.14), Inches(11.2), Inches(1.1))
        tf_q = tbox_q.text_frame
        tf_q.word_wrap = True
        tf_q.margin_left = tf_q.margin_top = tf_q.margin_right = tf_q.margin_bottom = 0
        
        p = tf_q.paragraphs[0]
        set_run(p.add_run(), q_title + "  ", size=18, bold=True, color=tcol, name=FONT_SERIF)
        set_run(p.add_run(), q_desc, size=15.5, bold=False, color=CLR_CHARCOAL, name=FONT_SERIF)

    # =========================================================================
    # SLIDE 4: Abstract (Single Paragraph)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_slide_header(s4, "Abstract :", CLR_BLUE_BORDER)

    # Elegant subtle card container for abstract
    add_card(s4, Inches(0.8), Inches(1.35), Inches(11.7), Inches(5.4), bg=CLR_NEUTRAL_FILL, border=CLR_BORDER)
    
    tbox = s4.shapes.add_textbox(Inches(1.15), Inches(1.6), Inches(11.0), Inches(4.9))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    abstract_text = (
        "Restaurants serving multi-channel orders—including dine-in, takeaway, Swiggy, and Zomato—face significant challenges in monitoring operational delays, staffing bottlenecks, and delivery fulfillment times. "
        "DeliverWise is an internal decision-support web application developed during this internship to provide descriptive analytics, predictive delay modeling, and automated executive reporting from operational restaurant datasets. "
        "A manager uploads operations data in CSV, Excel, or JSON format. The system automatically performs controlled column alias mapping, feature derivation, and dataset validation before unlocking dashboard modules. "
        "The analytics module provides key performance indicators (KPIs) and multi-filter visualizations. The predictive module incorporates an XGBoost classifier trained on operational parameters (including prep time, distance, weather, traffic, and peak hours) with class-imbalance tuning to estimate delay probabilities and identify contributing risk factors. "
        "Additionally, the platform generates prioritized rule-based operational recommendations backed by dataset evidence and compiles a formal multi-page executive PDF report using ReportLab. "
        "DeliverWise is built using a Python FastAPI backend and a responsive HTML, CSS, JavaScript, and Bootstrap frontend with Plotly visualizations, providing a lightweight, robust platform for restaurant operational intelligence."
    )
    set_run(p.add_run(), abstract_text, size=17, bold=False, color=CLR_CHARCOAL, name=FONT_SERIF)

    # =========================================================================
    # SLIDE 5: Requirement Specification (Two Tables Side by Side)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_slide_header(s5, "Requirement Specification :", CLR_BLUE_BORDER)

    # Left Table Title
    tbox_l = s5.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(5.6), Inches(0.4))
    p = tbox_l.text_frame.paragraphs[0]
    set_run(p.add_run(), "Hardware Requirements :", size=17, bold=True, color=CLR_BLUE_TEXT, name=FONT_SERIF)

    # Left Table: Hardware
    hw_data = [
        ["Hardware Component", "Specification"],
        ["Processor", "Intel Core i3 / AMD Ryzen 3 or higher"],
        ["RAM (Memory)", "8 GB RAM (minimum)"],
        ["Hard Disk", "10 GB free hard disk space"],
        ["Display", "1366 × 768 or higher display resolution"],
    ]
    t_hw = s5.shapes.add_table(len(hw_data), 2, Inches(0.8), Inches(1.8), Inches(5.6), Inches(4.8)).table
    t_hw.columns[0].width = Inches(2.2)
    t_hw.columns[1].width = Inches(3.4)

    for r_idx, row in enumerate(hw_data):
        for c_idx, val in enumerate(row):
            cell = t_hw.cell(r_idx, c_idx)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            is_head = (r_idx == 0)
            set_run(p.add_run(), val, size=12.5 if not is_head else 13.5, bold=is_head or (c_idx == 0), color=CLR_BLUE_TEXT if is_head else CLR_CHARCOAL, name=FONT_SERIF)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CLR_BLUE_FILL if is_head else (CLR_NEUTRAL_FILL if r_idx % 2 == 1 else CLR_BG)

    # Right Table Title
    tbox_r = s5.shapes.add_textbox(Inches(6.8), Inches(1.3), Inches(5.7), Inches(0.4))
    p = tbox_r.text_frame.paragraphs[0]
    set_run(p.add_run(), "Software Requirements :", size=17, bold=True, color=CLR_SAGE_TEXT, name=FONT_SERIF)

    # Right Table: Software
    sw_data = [
        ["Software Component", "Specification"],
        ["Operating System", "Windows 10 / 11 / Linux"],
        ["Programming Language", "Python 3.11+, JavaScript (ES6+)"],
        ["Backend Framework", "FastAPI (ASGI) with Uvicorn"],
        ["Data & Machine Learning", "Pandas, Scikit-Learn, XGBoost, Joblib"],
        ["Frontend Technologies", "HTML5, CSS3, Bootstrap 5, Plotly.js"],
        ["Documentation Engine", "ReportLab Platypus (PDF Engine)"],
        ["Web Browser", "Google Chrome / Microsoft Edge"],
    ]
    t_sw = s5.shapes.add_table(len(sw_data), 2, Inches(6.8), Inches(1.8), Inches(5.7), Inches(4.8)).table
    t_sw.columns[0].width = Inches(2.3)
    t_sw.columns[1].width = Inches(3.4)

    for r_idx, row in enumerate(sw_data):
        for c_idx, val in enumerate(row):
            cell = t_sw.cell(r_idx, c_idx)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            is_head = (r_idx == 0)
            set_run(p.add_run(), val, size=11.5 if not is_head else 13.5, bold=is_head or (c_idx == 0), color=CLR_SAGE_TEXT if is_head else CLR_CHARCOAL, name=FONT_SERIF)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CLR_SAGE_FILL if is_head else (CLR_NEUTRAL_FILL if r_idx % 2 == 1 else CLR_BG)

    # =========================================================================
    # SLIDE 6: System Flow Diagram
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_slide_header(s6, "System Flow Diagram :", CLR_BLUE_BORDER)

    flow_img = DIAG / "system_flow_pastel.png"
    s6.shapes.add_picture(str(flow_img), Inches(0.8), Inches(1.5), Inches(11.7), Inches(5.3))

    # =========================================================================
    # SLIDE 7: System Architecture
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_slide_header(s7, "System Architecture :", CLR_SAGE_BORDER)

    arch_img = DIAG / "architecture_pastel.png"
    s7.shapes.add_picture(str(arch_img), Inches(0.8), Inches(1.5), Inches(11.7), Inches(5.3))

    # =========================================================================
    # SLIDE 8: Implementation – Data Processing & Analytics
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_slide_header(s8, "Implementation Details : Data Processing & Analytics", CLR_BLUE_BORDER)

    dp_img = DIAG / "data_pipeline_pastel.png"
    s8.shapes.add_picture(str(dp_img), Inches(0.8), Inches(1.4), Inches(5.5), Inches(5.4))

    code_map = [
        [("COLUMN_ALIASES", "kw"), (": ", None), ("dict", "kw"), ("[", None), ("str", "kw"), (", ", None), ("list", "kw"), ("[", None), ("str", "kw"), ("]] = {", None)],
        [("    ", None), ("'restaurant_branch'", "str"), (": [", None), ("'branch'", "str"), (", ", None), ("'outlet'", "str"), (", ", None), ("'location'", "str"), ("],", None)],
        [("    ", None), ("'distance_km'", "str"), (": [", None), ("'distance'", "str"), (", ", None), ("'delivery_distance'", "str"), ("],", None)],
        [("    ", None), ("'traffic'", "str"), (": [", None), ("'traffic_level'", "str"), (", ", None), ("'traffic_condition'", "str"), ("],", None)],
        [("    ", None), ("'prep_time_min'", "str"), (": [", None), ("'prep_time'", "str"), (", ", None), ("'preparation_time'", "str"), ("]", None)],
        [("}", None), ("", None)],
        [("def", "kw"), (" rename_columns_controlled", "fn"), ("(df: pd.DataFrame):", None)],
        [("    norm = {re.sub(r'[^a-z0-9]', '', c.lower()): c for c in df.columns}", None)],
        [("    # Map aliases to standard project schema", "comment")],
        [("    return df.rename(columns=rename_map), mapping_records", "kw")],
    ]
    create_code_box(s8, Inches(6.5), Inches(1.4), Inches(6.0), Inches(2.55), "backend/data.py — Controlled Column Mapping", code_map)

    code_derive = [
        [("def", "kw"), (" derive_features", "fn"), ("(df: pd.DataFrame):", None)],
        [("    out = df.copy()", None)],
        [("    if ", "kw"), ("'datetime'", "str"), (" in out.columns:", None)],
        [("        dt = pd.to_datetime(out['datetime'], errors='coerce')", None)],
        [("        out['weekend'] = dt.dt.dayofweek.isin([5, 6]).map({True: 'Yes', False: 'No'})", None)],
        [("        hour = dt.dt.hour", None)],
        [("        out['peak_hour'] = (hour.between(12, 14) | hour.between(19, 21)).map({True: 'Yes', False: 'No'})", None)],
        [("    if ", "kw"), ("'delivery_time_min'", "str"), (" in out and ", "kw"), ("'estimated_delivery_time_min'", "str"), (" in out:", None)],
        [("        out['delay_status'] = (out['delivery_time_min'] > out['estimated_delivery_time_min']).map({True: 'Delayed', False: 'On Time'})", None)],
        [("    return out, derived_metadata", "kw")],
    ]
    create_code_box(s8, Inches(6.5), Inches(4.2), Inches(6.0), Inches(2.6), "backend/data.py — Safe Feature Derivation", code_derive)

    # =========================================================================
    # SLIDE 9: Implementation – ML Prediction
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_slide_header(s9, "Implementation Details : Machine Learning Delay Prediction", CLR_LAVENDER_BORDER)

    ml_img = DIAG / "ml_pipeline_pastel.png"
    s9.shapes.add_picture(str(ml_img), Inches(0.8), Inches(1.4), Inches(5.5), Inches(5.4))

    tbox = s9.shapes.add_textbox(Inches(6.5), Inches(1.35), Inches(6.0), Inches(0.3))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Model Comparison on Held-Out Test Set (models/metrics.json) :", size=11, bold=True, color=CLR_CHARCOAL, name=FONT_SERIF)

    ml_table_data = [
        ["Model Candidate", "Accuracy", "Precision", "Recall", "F1-Score", "Selected"],
        ["Logistic Regression", "88.55%", "9.73%", "99.80%", "0.1772", "No"],
        ["Random Forest", "90.07%", "10.98%", "98.99%", "0.1977", "No"],
        ["XGBoost Classifier", "91.07%", "11.55%", "93.52%", "0.2056", "YES (Best F1)"],
    ]
    t_ml = s9.shapes.add_table(len(ml_table_data), 6, Inches(6.5), Inches(1.7), Inches(6.0), Inches(1.8)).table
    t_ml.columns[0].width = Inches(1.6)
    t_ml.columns[1].width = Inches(0.85)
    t_ml.columns[2].width = Inches(0.85)
    t_ml.columns[3].width = Inches(0.85)
    t_ml.columns[4].width = Inches(0.85)
    t_ml.columns[5].width = Inches(1.0)

    for r_idx, row in enumerate(ml_table_data):
        for c_idx, val in enumerate(row):
            cell = t_ml.cell(r_idx, c_idx)
            cell.text = ""
            p = cell.text_frame.paragraphs[0]
            is_head = (r_idx == 0)
            is_best = (r_idx == 3)
            set_run(p.add_run(), val, size=9.5 if not is_head else 10, bold=is_head or is_best, color=CLR_SAGE_TEXT if is_best else (CLR_LAVENDER_TEXT if is_head else CLR_CHARCOAL), name=FONT_SERIF)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CLR_LAVENDER_FILL if is_head else (CLR_SAGE_FILL if is_best else CLR_BG)

    code_ml = [
        [("def", "kw"), (" predict_delay", "fn"), ("(payload: dict) -> dict:", None)],
        [("    model, preprocessor, metrics = _load_artifacts()", None)],
        [("    row = pd.DataFrame([{col: payload[col] for col in FEATURE_COLS}])", None)],
        [("    features = preprocessor.transform(row)", None)],
        [("    model_proba = float(model.predict_proba(features)[0][1])", None)],
        [("    ops_score, factor_weights = _operational_risk(payload)", None)],
        [("    # Blend ML probability with operational risk factors", "comment")],
        [("    delay_risk = float(0.55 * model_proba + 0.45 * ops_score)", None)],
        [("    band = _risk_band(delay_risk)", None)],
        [("    return {'prediction': band['label'], 'delay_probability': delay_risk, 'factors': factors}", "kw")],
    ]
    create_code_box(s9, Inches(6.5), Inches(3.7), Inches(6.0), Inches(3.1), "backend/ml.py — Model Inference & Risk Blending", code_ml)

    # =========================================================================
    # SLIDE 10: Implementation – Backend & Frontend
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_slide_header(s10, "Implementation Details : Backend & Frontend Integration", CLR_BLUE_BORDER)

    integ_img = DIAG / "integration_pastel.png"
    s10.shapes.add_picture(str(integ_img), Inches(1.15), Inches(1.35), Inches(11.0), Inches(1.4))

    code_api = [
        [("@app.post", "kw"), ("('/api/predict')", "str"), ("", None)],
        [("def", "kw"), (" api_predict", "fn"), ("(body: PredictRequest) -> dict[str, Any]:", None)],
        [("    _require_dataset()  ", None), ("# Verify dataset readiness gate", "comment")],
        [("    availability = ml_service.prediction_feature_availability()", None)],
        [("    if not availability['available']:", "kw")],
        [("        raise HTTPException(status_code=409, detail=availability['message'])", None)],
        [("    return ml_service.predict_delay(body.model_dump())", "kw")],
    ]
    create_code_box(s10, Inches(0.8), Inches(3.0), Inches(5.7), Inches(3.8), "backend/main.py — FastAPI Prediction Route", code_api)

    code_fe = [
        [("async function", "kw"), (" apiGet", "fn"), ("(path, params = {}) {", None)],
        [("  const query = qs(params);", None)],
        [("  const url = query ? `${API_BASE}${path}?${query}` : `${API_BASE}${path}`;", None)],
        [("  const res = await fetch(url);", None)],
        [("  if (!res.ok) throw new Error((await res.json()).detail || 'Failed');", "kw")],
        [("  return res.json();", "kw")],
        [("}", None), ("", None)],
        [("async function", "kw"), (" renderCharts", "fn"), ("(filters) {", None)],
        [("  const data = await apiGet('/api/charts/order-source', filters);", None)],
        [("  Plotly.newPlot('chart-source', data.data, data.layout, {responsive: true});", None)],
        [("}", None), ("", None)],
    ]
    create_code_box(s10, Inches(6.8), Inches(3.0), Inches(5.7), Inches(3.8), "frontend/js/app.js — Async Fetch & Plotly Chart Rendering", code_fe)

    # =========================================================================
    # SLIDE 11: Output Screens – Website
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_slide_header(s14, "Output Screenshots : Web Application", CLR_BLUE_BORDER)

    web_screens = [
        ("1. Data Ingestion & Overview", SHOTS / "01_home_hero.png"),
        ("2. Analytics Dashboard", SHOTS / "04_analytics.png"),
        ("3. Delay Risk Prediction", SHOTS / "05_predict.png"),
        ("4. Operational Recommendations", SHOTS / "06_recommend.png"),
    ]

    for i, (label, img_p) in enumerate(web_screens):
        row = i // 2
        col = i % 2
        x = Inches(0.8 + col * 6.0)
        y = Inches(1.35 + row * 2.85)
        w = Inches(5.7)
        h = Inches(2.65)

        # Card container with title bar
        add_card(s14, x, y, w, h, bg=CLR_NEUTRAL_FILL, border=CLR_BORDER_LIGHT)
        
        tbox = s14.shapes.add_textbox(x + Inches(0.15), y + Inches(0.04), w - Inches(0.3), Inches(0.3))
        tf = tbox.text_frame
        p = tf.paragraphs[0]
        set_run(p.add_run(), label, size=11, bold=True, color=CLR_BLUE_TEXT, name=FONT_SERIF)

        s14.shapes.add_picture(str(img_p), x + Inches(0.1), y + Inches(0.35), w - Inches(0.2), h - Inches(0.42))

    # =========================================================================
    # SLIDE 15: Output Screens – Generated PDF Report
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    add_slide_header(s15, "Output Screenshots : Generated Executive PDF Report", CLR_SAGE_BORDER)

    pdf_screens = [
        ("Cover Page & Overview", SHOTS / "pdf_page_hq_1.png"),
        ("Visual Charts & Performance", SHOTS / "pdf_page_hq_4.png"),
        ("Recommendations & Action Plan", SHOTS / "pdf_page_hq_7.png"),
    ]

    for i, (title, img_p) in enumerate(pdf_screens):
        x = Inches(0.8 + i * 4.0)
        w = Inches(3.7)

        add_card(s15, x, Inches(1.35), w, Inches(5.55), bg=CLR_NEUTRAL_FILL, border=CLR_BORDER_LIGHT)

        tbox = s15.shapes.add_textbox(x + Inches(0.1), Inches(1.42), w - Inches(0.2), Inches(0.3))
        tf = tbox.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), title, size=11, bold=True, color=CLR_SAGE_TEXT, name=FONT_SERIF)

        s15.shapes.add_picture(str(img_p), x + Inches(0.15), Inches(1.78), w - Inches(0.3), Inches(5.0))

    # =========================================================================
    # SLIDE 16: Thank You
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    tbox = s16.shapes.add_textbox(Inches(1.0), Inches(2.8), Inches(11.333), Inches(1.8))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "Thank You", size=54, bold=True, color=CLR_CHARCOAL, name=FONT_SERIF)

    # Save presentation gracefully
    for target_path in (OUT_FILE, OUT_ALT1, OUT_ALT2, OUT_ALT3):
        try:
            prs.save(target_path)
            print(f"MASTER PPT SAVED SUCCESSFULLY TO: {target_path}")
            break
        except PermissionError:
            continue


if __name__ == "__main__":
    build_presentation()
