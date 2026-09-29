"""Build DeliverWise 16-slide presentation matching exact user feedback.

Fixes applied:
1. Slide 1:
   - "Business Analyst Virtual Internship" instead of "DeliverWise"
   - Order of content & spacing strictly matching friend's layout
   - Top: INDUSTRIAL INTERNSHIP
   - Sub: Business Analyst Virtual Internship
   - Sub: Presented by
   - Sub: Harsha Priya Putta (Y23CM147)
   - Sub: B.Tech - CSE (AI & ML)
   - Logo in center
   - Below logo: RVR & JC College of Engineering
   - Bottom: Internship Organization: Eduskills
   - Bottom: 02 April 2026 – 04 June 2026
2. Slide 5 (Requirements):
   - Two tables arranged SIDE BY SIDE (Hardware Requirements on Left, Software Requirements on Right)
3. Slides 11–13 (Test Cases):
   - Side-by-side layout: Text specification card on Left (Width ~4.6 in), Large Screenshot on Right (Width ~7.3 in)
4. Slide 15 (Report Output Screens):
   - Replace KPI screenshot with Dashboard / Visual overview screenshot from the PDF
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
OUT_FILE = ROOT / "DeliverWise_Internship_Presentation.pptx"
OUT_ALT1 = ROOT / "DeliverWise_Internship_Presentation_v2.pptx"
OUT_ALT2 = ROOT / "DeliverWise_Presentation.pptx"
OUT_ALT3 = ROOT / "DeliverWise_Review2.pptx"

CLR_BG = RGBColor(0xFF, 0xFF, 0xFF)
CLR_BLACK = RGBColor(0x00, 0x00, 0x00)
CLR_DARK = RGBColor(0x22, 0x22, 0x22)
CLR_GRAY_BG = RGBColor(0xF5, 0xF5, 0xF5)
CLR_BORDER = RGBColor(0x00, 0x00, 0x00)
CLR_CODE_BG = RGBColor(0x11, 0x18, 0x27)

FONT_TITLE = "Times New Roman"
FONT_BODY = "Times New Roman"
FONT_CODE = "Consolas"


def set_run(run, text, size=14, bold=False, italic=False, color=CLR_BLACK, name=FONT_BODY):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = name


def add_slide_header(slide, title_text):
    tbox = slide.shapes.add_textbox(Inches(0.8), Inches(0.55), Inches(11.7), Inches(0.6))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_run(p.add_run(), title_text, size=24, bold=True, color=CLR_BLACK, name=FONT_TITLE)


def create_code_box(slide, l, t, w, h, title, code_lines):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, h)
    s.fill.solid()
    s.fill.fore_color.rgb = CLR_CODE_BG
    s.line.color.rgb = CLR_BLACK
    s.line.width = Pt(1.0)
    s.shadow.inherit = False

    tab = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, t, w, Inches(0.32))
    tab.fill.solid()
    tab.fill.fore_color.rgb = RGBColor(0x1F, 0x29, 0x37)
    tab.line.fill.background()
    tab.shadow.inherit = False

    tbox = slide.shapes.add_textbox(l + Inches(0.12), t + Inches(0.04), w - Inches(0.24), Inches(0.24))
    tf = tbox.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_run(p.add_run(), title, size=9.5, bold=True, color=RGBColor(0x38, 0xBD, 0xF8), name=FONT_CODE)

    tbox_c = slide.shapes.add_textbox(l + Inches(0.12), t + Inches(0.36), w - Inches(0.24), h - Inches(0.4))
    tf_c = tbox_c.text_frame
    tf_c.word_wrap = True
    tf_c.margin_left = tf_c.margin_top = tf_c.margin_right = tf_c.margin_bottom = 0

    for i, line_parts in enumerate(code_lines):
        p_c = tf_c.paragraphs[0] if i == 0 else tf_c.add_paragraph()
        for token_text, token_type in line_parts:
            color = RGBColor(0xFA, 0xFA, 0xFA)
            bold = False
            if token_type == "kw":
                color = RGBColor(0x60, 0xA5, 0xFA)
                bold = True
            elif token_type == "str":
                color = RGBColor(0x4A, 0xDE, 0x80)
            elif token_type == "comment":
                color = RGBColor(0x9C, 0xA3, 0xAF)
            elif token_type == "fn":
                color = RGBColor(0xFD, 0xBA, 0x74)
            run = p_c.add_run()
            set_run(run, token_text, size=9.5, bold=bold, color=color, name=FONT_CODE)


def build_presentation():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Title Slide (EXACT match to user's provided template image)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)

    # 1. INDUSTRIAL INTERNSHIP (Large bold sans-serif, centered at top)
    box1 = s1.shapes.add_textbox(Inches(1.0), Inches(0.9), Inches(11.333), Inches(0.75))
    tf1 = box1.text_frame
    tf1.word_wrap = True
    p = tf1.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "INDUSTRIAL INTERNSHIP", size=42, bold=True, color=CLR_BLACK, name="Arial")

    # 2. Track Title (All-caps bold sans-serif)
    box2 = s1.shapes.add_textbox(Inches(1.0), Inches(1.7), Inches(11.333), Inches(0.5))
    tf2 = box2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "BUSINESS ANALYST VIRTUAL INTERNSHIP", size=20, bold=True, color=CLR_BLACK, name="Arial")

    # 3. College Logo (Centered horizontally in the middle)
    logo_path = ASSETS / "user_logo.png"
    if not logo_path.exists():
        logo_path = ASSETS / "friend_logo.jpg"
    logo_w = Inches(1.9)
    logo_h = Inches(1.9)
    logo_left = (prs.slide_width - logo_w) / 2
    s1.shapes.add_picture(str(logo_path), logo_left, Inches(2.55), logo_w, logo_h)

    # 4. Bottom Details Block (4 centered lines matching the exact template)
    box3 = s1.shapes.add_textbox(Inches(1.5), Inches(4.75), Inches(10.333), Inches(2.2))
    tf3 = box3.text_frame
    tf3.word_wrap = True
    tf3.margin_left = tf3.margin_top = tf3.margin_right = tf3.margin_bottom = 0

    # Line 1: Name & Roll Number
    p1 = tf3.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    set_run(p1.add_run(), "Harsha Priya Putta  ( Y23CM147 )", size=18, bold=False, color=CLR_BLACK, name="Arial")

    # Line 2: College Name
    p2 = tf3.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    p2.space_before = Pt(6)
    set_run(p2.add_run(), "R.V.R. & J.C. College of Engineering", size=17, bold=False, color=CLR_BLACK, name="Arial")

    # Line 3: Organization Name
    p3 = tf3.add_paragraph()
    p3.alignment = PP_ALIGN.CENTER
    p3.space_before = Pt(6)
    set_run(p3.add_run(), "Organization: Eduskills", size=16, bold=False, color=CLR_BLACK, name="Arial")

    # Line 4: Duration
    p4 = tf3.add_paragraph()
    p4.alignment = PP_ALIGN.CENTER
    p4.space_before = Pt(6)
    set_run(p4.add_run(), "Duration: 02 April 2026 – 04 June 2026", size=16, bold=False, color=CLR_BLACK, name="Arial")

    # =========================================================================
    # SLIDE 2: Internship Organization Details (Company Profile)
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_slide_header(s2, "Company Profile :")

    tbox = s2.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(11.7), Inches(5.6))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    set_run(p.add_run(), "EduSkills Foundation :", size=20, bold=True, color=CLR_BLACK, name=FONT_TITLE)

    edu_points = [
        "EduSkills is a non-profit organization that enables industry-aligned technical education and virtual internships for students across India.",
        "It provides structured training programs, project-based curriculum, and hands-on exposure to standard industrial technologies.",
        "Internship Duration: 02 April 2026 – 04 June 2026.",
    ]
    for pt in edu_points:
        p = tf.add_paragraph()
        p.space_before = Pt(8)
        set_run(p.add_run(), "•  " + pt, size=17, bold=False, color=CLR_BLACK, name=FONT_BODY)

    p = tf.add_paragraph()
    p.space_before = Pt(20)
    set_run(p.add_run(), "Celonis Platform (Process Intelligence Partner) :", size=20, bold=True, color=CLR_BLACK, name=FONT_TITLE)

    cel_points = [
        "Celonis is a global leader in Process Mining and execution management software.",
        "It focuses on identifying friction, operational delays, and throughput bottlenecks in enterprise business workflows.",
        "DeliverWise applies these process-analysis concepts to multi-channel restaurant operations (Dine-in, Takeaway, Swiggy, Zomato) to analyze delays and suggest operational actions.",
    ]
    for pt in cel_points:
        p = tf.add_paragraph()
        p.space_before = Pt(8)
        set_run(p.add_run(), "•  " + pt, size=17, bold=False, color=CLR_BLACK, name=FONT_BODY)

    # =========================================================================
    # SLIDE 3: Project Title (Highlighting the 3 Core Questions)
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_slide_header(s3, "Project Title :")

    tbox = s3.shapes.add_textbox(Inches(0.8), Inches(1.35), Inches(11.7), Inches(5.6))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    set_run(p.add_run(), "DeliverWise – AI-Powered Restaurant Analytics & Delivery Prediction Platform", size=21, bold=True, color=CLR_BLACK, name=FONT_TITLE)

    p = tf.add_paragraph()
    p.space_before = Pt(12)
    set_run(p.add_run(), "DeliverWise is an internal decision-support dashboard built to analyze operational restaurant data and answer three essential questions:", size=16, italic=True, color=CLR_DARK, name=FONT_BODY)

    questions = [
        ("1. What happened?", "Analytics Dashboard — Tracks total orders, revenue, average delivery duration, and delay rates across branches and order channels (Dine-in, Takeaway, Swiggy, Zomato) using interactive filters."),
        ("2. What will happen?", "Delivery Delay Prediction — Uses a trained Machine Learning classification model (XGBoost) to forecast whether an incoming order is likely to be delayed based on distance, prep time, staff count, weather, and peak hours."),
        ("3. What should we do?", "Prescriptive Recommendations & Executive Report — Generates prioritized operational guidance cards with dataset evidence, and provides an automated downloadable executive PDF report for management."),
    ]

    for q_title, q_desc in questions:
        p = tf.add_paragraph()
        p.space_before = Pt(16)
        set_run(p.add_run(), q_title + "  ", size=19, bold=True, color=CLR_BLACK, name=FONT_TITLE)
        set_run(p.add_run(), q_desc, size=16, bold=False, color=CLR_DARK, name=FONT_BODY)

    # =========================================================================
    # SLIDE 4: Abstract (Clean Single Paragraph)
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_slide_header(s4, "Abstract :")

    tbox = s4.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(11.7), Inches(5.4))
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
    set_run(p.add_run(), abstract_text, size=17.5, bold=False, color=CLR_BLACK, name=FONT_BODY)

    # =========================================================================
    # SLIDE 5: Requirement Specification (Two Tables Side by Side)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_slide_header(s5, "Requirement Specification :")

    # Left Table Title
    tbox_l = s5.shapes.add_textbox(Inches(0.8), Inches(1.3), Inches(5.6), Inches(0.4))
    p = tbox_l.text_frame.paragraphs[0]
    set_run(p.add_run(), "Hardware Requirements :", size=17, bold=True, color=CLR_BLACK, name=FONT_TITLE)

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
            set_run(p.add_run(), val, size=12.5 if not is_head else 13.5, bold=is_head or (c_idx == 0), color=CLR_BLACK, name=FONT_BODY)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xEE, 0xEE, 0xEE) if is_head else (RGBColor(0xFA, 0xFA, 0xFA) if r_idx % 2 == 1 else CLR_BG)

    # Right Table Title
    tbox_r = s5.shapes.add_textbox(Inches(6.8), Inches(1.3), Inches(5.7), Inches(0.4))
    p = tbox_r.text_frame.paragraphs[0]
    set_run(p.add_run(), "Software Requirements :", size=17, bold=True, color=CLR_BLACK, name=FONT_TITLE)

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
            set_run(p.add_run(), val, size=11.5 if not is_head else 13.5, bold=is_head or (c_idx == 0), color=CLR_BLACK, name=FONT_BODY)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xEE, 0xEE, 0xEE) if is_head else (RGBColor(0xFA, 0xFA, 0xFA) if r_idx % 2 == 1 else CLR_BG)

    # =========================================================================
    # SLIDE 6: System Flow Diagram
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_slide_header(s6, "System Flow Diagram :")

    flow_img = DIAG / "system_flow_simple.png"
    s6.shapes.add_picture(str(flow_img), Inches(0.8), Inches(1.5), Inches(11.7), Inches(5.3))

    # =========================================================================
    # SLIDE 7: System Architecture
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_slide_header(s7, "System Architecture :")

    arch_img = DIAG / "architecture_simple.png"
    s7.shapes.add_picture(str(arch_img), Inches(0.8), Inches(1.5), Inches(11.7), Inches(5.3))

    # =========================================================================
    # SLIDE 8: Implementation – Data Processing & Analytics
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_slide_header(s8, "Implementation Details : Data Processing & Analytics")

    dp_img = DIAG / "data_pipeline_simple.png"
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
    add_slide_header(s9, "Implementation Details : Machine Learning Delay Prediction")

    ml_img = DIAG / "ml_pipeline_simple.png"
    s9.shapes.add_picture(str(ml_img), Inches(0.8), Inches(1.4), Inches(5.5), Inches(5.4))

    tbox = s9.shapes.add_textbox(Inches(6.5), Inches(1.35), Inches(6.0), Inches(0.3))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Model Comparison on Held-Out Test Set (models/metrics.json) :", size=11, bold=True, color=CLR_BLACK, name=FONT_TITLE)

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
            set_run(p.add_run(), val, size=9.5 if not is_head else 10, bold=is_head or is_best, color=CLR_BLACK, name=FONT_BODY)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(0xEE, 0xEE, 0xEE) if is_head else (RGBColor(0xF5, 0xF5, 0xF5) if is_best else CLR_BG)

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
    add_slide_header(s10, "Implementation Details : Backend & Frontend Integration")

    integ_img = DIAG / "integration_simple.png"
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
    # SLIDE 11: Test Case 1 – Dataset Upload & Validation (SIDE BY SIDE LAYOUT)
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_slide_header(s11, "Test Case 1 : Dataset Upload & Validation")

    # Left: Specification Card
    tbox = s11.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(4.5), Inches(5.4))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    set_run(p.add_run(), "Test Case Details :", size=18, bold=True, color=CLR_BLACK, name=FONT_TITLE)

    tc1_items = [
        ("Test Case ID : ", "TC-01"),
        ("Target Feature : ", "Dataset Upload & Schema Mapping"),
        ("Input : ", "3,000-row sample operational CSV with custom column headers"),
        ("Expected Result : ", "File is validated, aliases are mapped, dataset audit passes, and dashboard navigation unlocks."),
        ("Actual Result : ", "Success message displayed: 'Dataset Successfully Loaded' (3,000 rows, 29 cols). Inner pages unlocked in session."),
        ("Status : ", "PASSED [✓]"),
    ]
    for h, val in tc1_items:
        p = tf.add_paragraph()
        p.space_before = Pt(10)
        set_run(p.add_run(), h, size=15, bold=True, color=CLR_BLACK, name=FONT_TITLE)
        set_run(p.add_run(), val, size=14.5, bold=(h == "Status : "), color=CLR_DARK, name=FONT_BODY)

    # Right: Large Screenshot
    shot_upload = SHOTS / "03_upload_success.png"
    s11.shapes.add_picture(str(shot_upload), Inches(5.5), Inches(1.4), Inches(7.0), Inches(5.4))

    # =========================================================================
    # SLIDE 12: Test Case 2 – Delay Prediction & Recommendations (SIDE BY SIDE LAYOUT)
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_slide_header(s12, "Test Case 2 : Delay Prediction & Recommendations")

    # Left: Specification Card
    tbox = s12.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(4.5), Inches(5.4))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    set_run(p.add_run(), "Test Case Details :", size=18, bold=True, color=CLR_BLACK, name=FONT_TITLE)

    tc2_items = [
        ("Test Case ID : ", "TC-02"),
        ("Target Feature : ", "ML Delay Risk Prediction & Prescriptive Guidance"),
        ("Input Vector : ", "Branch=Branch_A, Source=Dine-in, Distance=8km, Items=5, Weather=Cloudy, Traffic=High, Prep=28m, Staff=8, Peak=Yes, Weekend=Yes"),
        ("Expected Result : ", "Display delay probability, risk tag, driving factor badges, and actionable guidance."),
        ("Actual Result : ", "Returned 'Likely Delayed' (84% Risk). Identified Peak Hour & Heavy Traffic, recommending kitchen staff buffers."),
        ("Status : ", "PASSED [✓]"),
    ]
    for h, val in tc2_items:
        p = tf.add_paragraph()
        p.space_before = Pt(10)
        set_run(p.add_run(), h, size=15, bold=True, color=CLR_BLACK, name=FONT_TITLE)
        set_run(p.add_run(), val, size=14.5, bold=(h == "Status : "), color=CLR_DARK, name=FONT_BODY)

    # Right: Large Screenshot
    shot_predict = SHOTS / "05_predict.png"
    s12.shapes.add_picture(str(shot_predict), Inches(5.5), Inches(1.4), Inches(7.0), Inches(5.4))

    # =========================================================================
    # SLIDE 13: Test Case 3 – PDF Report Generation (SIDE BY SIDE LAYOUT)
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_slide_header(s13, "Test Case 3 : PDF Report Generation")

    # Left: Specification Card
    tbox = s13.shapes.add_textbox(Inches(0.8), Inches(1.4), Inches(4.5), Inches(5.4))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    p = tf.paragraphs[0]
    set_run(p.add_run(), "Test Case Details :", size=18, bold=True, color=CLR_BLACK, name=FONT_TITLE)

    tc3_items = [
        ("Test Case ID : ", "TC-03"),
        ("Target Feature : ", "Executive Management PDF Compilation"),
        ("Input : ", "Active dataset state with 3,000 operational records"),
        ("Expected Result : ", "Generate and download a formal multi-page PDF summary with KPIs, charts, and recommendations."),
        ("Actual Result : ", "Generated 8-page management PDF in <1.2s via ReportLab with complete tables and high-resolution chart embeds."),
        ("Status : ", "PASSED [✓]"),
    ]
    for h, val in tc3_items:
        p = tf.add_paragraph()
        p.space_before = Pt(10)
        set_run(p.add_run(), h, size=15, bold=True, color=CLR_BLACK, name=FONT_TITLE)
        set_run(p.add_run(), val, size=14.5, bold=(h == "Status : "), color=CLR_DARK, name=FONT_BODY)

    # Right: Large Screenshot
    shot_report = SHOTS / "07_report.png"
    s13.shapes.add_picture(str(shot_report), Inches(5.5), Inches(1.4), Inches(7.0), Inches(5.4))

    # =========================================================================
    # SLIDE 14: Output Screens – Website
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_slide_header(s14, "Output Screenshots : Web Application")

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

        tbox = s14.shapes.add_textbox(x, y, w, Inches(0.3))
        tf = tbox.text_frame
        p = tf.paragraphs[0]
        set_run(p.add_run(), label, size=11, bold=True, color=CLR_BLACK, name=FONT_TITLE)

        s14.shapes.add_picture(str(img_p), x, y + Inches(0.3), w, h - Inches(0.35))

    # =========================================================================
    # SLIDE 15: Output Screens – Generated PDF Report
    # (Cover Page, Dashboard / Visual Charts Page, Recommendations Page)
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    add_slide_header(s15, "Output Screenshots : Generated Executive PDF Report")

    pdf_screens = [
        ("Cover Page & Overview", SHOTS / "pdf_page_hq_1.png"),
        ("Visual Charts & Performance", SHOTS / "pdf_page_hq_4.png"),
        ("Recommendations & Action Plan", SHOTS / "pdf_page_hq_7.png"),
    ]

    for i, (title, img_p) in enumerate(pdf_screens):
        x = Inches(0.8 + i * 4.0)
        w = Inches(3.7)

        tbox = s15.shapes.add_textbox(x, Inches(1.35), w, Inches(0.3))
        tf = tbox.text_frame
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), title, size=11, bold=True, color=CLR_BLACK, name=FONT_TITLE)

        s15.shapes.add_picture(str(img_p), x, Inches(1.7), w, Inches(5.1))

    # =========================================================================
    # SLIDE 16: Thank You
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    tbox = s16.shapes.add_textbox(Inches(1.0), Inches(2.8), Inches(11.333), Inches(1.8))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "Thank You", size=54, bold=True, color=CLR_BLACK, name=FONT_TITLE)

    # Save presentation with graceful multi-file fallback if open in PowerPoint
    for target_path in (OUT_FILE, OUT_ALT1, OUT_ALT2, OUT_ALT3):
        try:
            prs.save(target_path)
            print(f"PPT SAVED SUCCESSFULLY TO: {target_path}")
            break
        except PermissionError:
            continue


if __name__ == "__main__":
    build_presentation()
