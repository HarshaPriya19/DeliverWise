"""Master Presentation Builder for DeliverWise Review 2 (16 Slides).

Strictly adheres to user requirements:
- Exactly 16 slides in exact specified order
- Plain white background throughout (#FFFFFF)
- Subtle pastel accents and clean technical cards
- Real DeliverWise code, metrics, and screenshots
- High visual quality, precise alignment, and academic elegance
"""

from __future__ import annotations

import io
from pathlib import Path
from PIL import Image

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent
SHOTS = ROOT / "screenshots"
DIAG = ROOT / "diagrams"
ASSETS = ROOT / "assets"
OUT_FILE = ROOT / "DeliverWise_Internship_Presentation.pptx"
OUT_ALT = ROOT / "DeliverWise_Internship_Presentation_v2.pptx"

# Color Palette (Pastel & Academic)
CLR_BG = RGBColor(0xFF, 0xFF, 0xFF)          # Pure White
CLR_CARD_BG = RGBColor(0xF8, 0xFA, 0xFC)     # Slate 50 (Very light pastel)
CLR_CARD_BG_ALT = RGBColor(0xF1, 0xF5, 0xF9) # Slate 100
CLR_BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)     # Blue 50
CLR_TEAL_BG = RGBColor(0xEC, 0xFD, 0xF5)     # Teal 50
CLR_AMBER_BG = RGBColor(0xFF, 0xFB, 0xEB)    # Amber 50
CLR_PURPLE_BG = RGBColor(0xF5, 0xF3, 0xFF)   # Purple 50

CLR_BORDER = RGBColor(0xCB, 0xD5, 0xE1)      # Slate 300
CLR_BORDER_LIGHT = RGBColor(0xE2, 0xE8, 0xF0)# Slate 200
CLR_BLUE_BORDER = RGBColor(0x3B, 0x82, 0xF6) # Blue 500
CLR_TEAL_BORDER = RGBColor(0x10, 0xB9, 0x81) # Teal 500
CLR_AMBER_BORDER = RGBColor(0xF5, 0x9E, 0x0B)# Amber 500

CLR_TEXT_DARK = RGBColor(0x0F, 0x17, 0x2A)   # Slate 900
CLR_TEXT_BODY = RGBColor(0x33, 0x41, 0x55)   # Slate 700
CLR_TEXT_MUTED = RGBColor(0x64, 0x74, 0x8B)  # Slate 500
CLR_TEXT_BLUE = RGBColor(0x1D, 0x4E, 0xD8)   # Blue 700
CLR_TEXT_TEAL = RGBColor(0x04, 0x78, 0x57)   # Teal 700
CLR_TEXT_AMBER = RGBColor(0xB4, 0x53, 0x09)  # Amber 700
CLR_TEXT_PURPLE = RGBColor(0x6D, 0x28, 0xD9) # Purple 700

CLR_CODE_BG = RGBColor(0x0F, 0x17, 0x2A)     # Dark Slate for high-contrast readable code
CLR_CODE_TEXT = RGBColor(0xE2, 0xE8, 0xF0)
CLR_CODE_KW = RGBColor(0x38, 0xBD, 0xF8)     # Sky Blue
CLR_CODE_STR = RGBColor(0x34, 0xD3, 0x99)    # Emerald
CLR_CODE_COMMENT = RGBColor(0x94, 0xA3, 0xB8)# Slate 400


def set_run(run, text, size=13, bold=False, color=CLR_TEXT_BODY, name="Arial", italic=False):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = name


def add_shape(slide, stype, l, t, w, h, fill=None, line=None, lw=1.0):
    s = slide.shapes.add_shape(stype, l, t, w, h)
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = fill
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = line
        s.line.width = Pt(lw)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    return s


def add_card(slide, l, t, w, h, bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT, lw=1.0, radius=True):
    stype = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    return add_shape(slide, stype, l, t, w, h, fill=bg, line=border, lw=lw)


def add_header(slide, title, subtitle=None, category="DELIVERWISE INTERNSHIP REVIEW"):
    """Clean, minimalist academic header on white background."""
    # Top subtle category tag
    if category:
        tbox = slide.shapes.add_textbox(Inches(0.6), Inches(0.35), Inches(12.13), Inches(0.25))
        tf = tbox.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        set_run(p.add_run(), category.upper(), size=9.5, bold=True, color=CLR_TEXT_BLUE)

    # Main Slide Title
    tbox = slide.shapes.add_textbox(Inches(0.6), Inches(0.6), Inches(12.13), Inches(0.45))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_run(p.add_run(), title, size=21, bold=True, color=CLR_TEXT_DARK)

    # Subtitle
    if subtitle:
        tbox = slide.shapes.add_textbox(Inches(0.6), Inches(1.05), Inches(12.13), Inches(0.3))
        tf = tbox.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        set_run(p.add_run(), subtitle, size=11.5, bold=False, color=CLR_TEXT_MUTED)

    # Clean accent divider line
    add_shape(slide, MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.36), Inches(12.13), Inches(0.015), fill=CLR_BORDER_LIGHT)


def add_footer(slide, current_slide, total_slides=16):
    """Subtle academic footer with slide counter only."""
    # Small divider
    add_shape(slide, MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(7.05), Inches(12.13), Inches(0.01), fill=CLR_BORDER_LIGHT)
    
    # Left tag
    tbox = slide.shapes.add_textbox(Inches(0.6), Inches(7.12), Inches(8.0), Inches(0.25))
    tf = tbox.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_run(p.add_run(), "DeliverWise — Restaurant Analytics & Delay Prediction Platform", size=9, bold=False, color=CLR_TEXT_MUTED)

    # Right slide number
    tbox = slide.shapes.add_textbox(Inches(10.73), Inches(7.12), Inches(2.0), Inches(0.25))
    tf = tbox.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.RIGHT
    set_run(p.add_run(), f"Slide {current_slide} of {total_slides}", size=9, bold=True, color=CLR_TEXT_MUTED)


def create_code_box(slide, l, t, w, h, title, code_lines):
    """Draw a professional code card with header tab and syntax highlights."""
    # Outer container
    add_card(slide, l, t, w, h, bg=CLR_CODE_BG, border=CLR_DARK, radius=False)
    
    # Title bar
    add_shape(slide, MSO_SHAPE.RECTANGLE, l, t, w, Inches(0.32), fill=RGBColor(0x1E, 0x29, 0x3B))
    tbox = slide.shapes.add_textbox(l + Inches(0.12), t + Inches(0.04), w - Inches(0.24), Inches(0.25))
    tf = tbox.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_run(p.add_run(), title, size=9.5, bold=True, color=CLR_CODE_KW, name="Consolas")

    # Code body
    tbox = slide.shapes.add_textbox(l + Inches(0.12), t + Inches(0.36), w - Inches(0.24), h - Inches(0.42))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    for i, line_parts in enumerate(code_lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        for token_text, token_type in line_parts:
            color = CLR_CODE_TEXT
            bold = False
            if token_type == "kw":
                color = CLR_CODE_KW
                bold = True
            elif token_type == "str":
                color = CLR_CODE_STR
            elif token_type == "comment":
                color = CLR_CODE_COMMENT
            elif token_type == "fn":
                color = RGBColor(0xFA, 0xCC, 0x15) # Yellow
            run = p.add_run()
            set_run(run, token_text, size=9, bold=bold, color=color, name="Consolas")


def build_all_slides():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: Title Slide (Academic & Exact Logo Positioning)
    # =========================================================================
    s1 = prs.slides.add_slide(blank_layout)
    # Background
    add_shape(s1, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)

    # Outer decorative card frame
    add_card(s1, Inches(0.8), Inches(0.6), Inches(11.733), Inches(6.3), bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT, radius=True)
    add_shape(s1, MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(0.6), Inches(11.733), Inches(0.08), fill=CLR_BLUE_BORDER)

    # Title: INDUSTRIAL INTERNSHIP
    tbox = s1.shapes.add_textbox(Inches(1.2), Inches(0.95), Inches(10.933), Inches(0.5))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "INDUSTRIAL INTERNSHIP PRESENTATION", size=15, bold=True, color=CLR_TEXT_BLUE)

    # Main Project Title
    tbox = s1.shapes.add_textbox(Inches(1.2), Inches(1.4), Inches(10.933), Inches(0.65))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "DeliverWise", size=32, bold=True, color=CLR_TEXT_DARK)

    # Subtitle
    tbox = s1.shapes.add_textbox(Inches(1.2), Inches(2.05), Inches(10.933), Inches(0.35))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "AI-Powered Restaurant Analytics & Delay Prediction Platform", size=14, bold=False, color=CLR_TEXT_MUTED)

    # College Logo (Centered)
    logo_path = ASSETS / "user_logo.png"
    if not logo_path.exists():
        logo_path = ASSETS / "friend_logo.jpg"
    s1.shapes.add_picture(str(logo_path), Inches(5.8), Inches(2.55), Inches(1.73), Inches(1.73))

    # College Name
    tbox = s1.shapes.add_textbox(Inches(1.2), Inches(4.35), Inches(10.933), Inches(0.4))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "R.V.R. & J.C. College of Engineering", size=16, bold=True, color=CLR_TEXT_DARK)

    # Two columns for student and organization details
    # Left Box: Student Details
    add_card(s1, Inches(1.8), Inches(4.85), Inches(4.6), Inches(1.7), bg=CLR_BG, border=CLR_BORDER_LIGHT)
    tbox = s1.shapes.add_textbox(Inches(2.0), Inches(4.95), Inches(4.2), Inches(1.5))
    tf = tbox.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Presented by:", size=11, bold=True, color=CLR_TEXT_BLUE)
    p2 = tf.add_paragraph()
    set_run(p2.add_run(), "Harsha Priya Putta", size=13, bold=True, color=CLR_TEXT_DARK)
    p3 = tf.add_paragraph()
    set_run(p3.add_run(), "Roll No: Y23CM147", size=11.5, bold=False, color=CLR_TEXT_BODY)
    p4 = tf.add_paragraph()
    set_run(p4.add_run(), "B.Tech — CSE (AI & ML)", size=11.5, bold=False, color=CLR_TEXT_BODY)

    # Right Box: Internship Details
    add_card(s1, Inches(6.933), Inches(4.85), Inches(4.6), Inches(1.7), bg=CLR_BG, border=CLR_BORDER_LIGHT)
    tbox = s1.shapes.add_textbox(Inches(7.133), Inches(4.95), Inches(4.2), Inches(1.5))
    tf = tbox.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Internship Details:", size=11, bold=True, color=CLR_TEXT_BLUE)
    p2 = tf.add_paragraph()
    set_run(p2.add_run(), "Organization: Eduskills", size=13, bold=True, color=CLR_TEXT_DARK)
    p3 = tf.add_paragraph()
    set_run(p3.add_run(), "Track: Process Intelligence / Analytics", size=11.5, bold=False, color=CLR_TEXT_BODY)
    p4 = tf.add_paragraph()
    set_run(p4.add_run(), "Duration: 02 April 2026 – 04 June 2026", size=11.5, bold=False, color=CLR_TEXT_BODY)

    # =========================================================================
    # SLIDE 2: Internship Organization Details
    # =========================================================================
    s2 = prs.slides.add_slide(blank_layout)
    add_shape(s2, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s2, "Internship Organization Details", "Institutional Training & Industrial Process Intelligence Context", "INTERNSHIP PROFILE")
    add_footer(s2, 2)

    # Left Card: EduSkills Foundation
    add_card(s2, Inches(0.6), Inches(1.6), Inches(5.9), Inches(5.2), bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT)
    add_shape(s2, MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.6), Inches(5.9), Inches(0.06), fill=CLR_BLUE_BORDER)
    
    tbox = s2.shapes.add_textbox(Inches(0.9), Inches(1.85), Inches(5.3), Inches(4.7))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p = tf.paragraphs[0]
    set_run(p.add_run(), "EduSkills Foundation", size=16, bold=True, color=CLR_TEXT_BLUE)
    
    points_edu = [
        ("Overview: ", "A premier non-profit social enterprise focused on skilling, education technology, and industrial mentorship for engineering graduates across India."),
        ("Industry Alignment: ", "Partners with global technology leaders and AICTE / Ministry of Education to deliver standardized, high-impact virtual internship tracks."),
        ("Key Objectives: ", "Bridge academia-industry gaps through hands-on project implementation, software architecture understanding, and real-world deployment."),
        ("Internship Track: ", "Process Intelligence and Business Data Analytics Virtual Internship (April – June 2026)."),
    ]
    for h, desc in points_edu:
        p = tf.add_paragraph()
        p.space_before = Pt(12)
        set_run(p.add_run(), "• " + h, size=11.5, bold=True, color=CLR_TEXT_DARK)
        set_run(p.add_run(), desc, size=11, bold=False, color=CLR_TEXT_BODY)

    # Right Card: Celonis Process Mining Context
    add_card(s2, Inches(6.833), Inches(1.6), Inches(5.9), Inches(5.2), bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT)
    add_shape(s2, MSO_SHAPE.RECTANGLE, Inches(6.833), Inches(1.6), Inches(5.9), Inches(0.06), fill=CLR_TEAL_BORDER)

    tbox = s2.shapes.add_textbox(Inches(7.133), Inches(1.85), Inches(5.3), Inches(4.7))
    tf = tbox.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
    
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Celonis Platform & Domain Context", size=16, bold=True, color=CLR_TEXT_TEAL)

    points_cel = [
        ("Process Intelligence: ", "Global leader in Process Mining and execution management technology, providing visibility into complex business workflows."),
        ("Operational Discovery: ", "Enables systematic root-cause identification for throughput bottlenecks, operational friction, and delivery delay variations."),
        ("Project Inspiration: ", "Translates enterprise process mining principles into a dedicated restaurant operations decision-support system (DeliverWise)."),
        ("Applied Methodology: ", "Analyzing multi-channel order lifecycles (Dine-in, Takeaway, Swiggy, Zomato) to forecast delays and generate prescriptive mitigation actions."),
    ]
    for h, desc in points_cel:
        p = tf.add_paragraph()
        p.space_before = Pt(12)
        set_run(p.add_run(), "• " + h, size=11.5, bold=True, color=CLR_TEXT_DARK)
        set_run(p.add_run(), desc, size=11, bold=False, color=CLR_TEXT_BODY)

    # =========================================================================
    # SLIDE 3: Project Title & Core Architecture
    # =========================================================================
    s3 = prs.slides.add_slide(blank_layout)
    add_shape(s3, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s3, "Project Overview: DeliverWise", "AI-Powered Restaurant Analytics & Delay Prediction Platform", "PROJECT FOUNDATION")
    add_footer(s3, 3)

    # 3 Structured Pillar Cards
    pillars = [
        (
            "1. Descriptive Analytics",
            "What happened in operations?",
            "• Ingests multi-channel dataset (Dine-in, Takeaway, Swiggy, Zomato).\n• Aggregates total revenue, order volume, average delivery duration, and delay percentages.\n• Provides interactive multi-dimensional filtering across branch, weather, traffic, and peak hours.",
            CLR_BLUE_BG, CLR_BLUE_BORDER, CLR_TEXT_BLUE
        ),
        (
            "2. Predictive ML Engine",
            "What will happen to an order?",
            "• Machine Learning classification engine (XGBoost) trained on operational conditions.\n• Ingests 10 operational parameters: distance, prep time, staff count, weather, traffic, and peak status.\n• Generates calibrated delay probabilities and identifies primary risk drivers.",
            CLR_PURPLE_BG, CLR_PURPLE_BORDER, CLR_TEXT_PURPLE
        ),
        (
            "3. Prescriptive Guidance & PDF",
            "What actions should managers take?",
            "• Rule-based prescriptive engine generating prioritized, evidence-backed operational cards.\n• Recommends staffing adjustments, kitchen prep buffers, and delivery time calibrations.\n• Compiles formal executive PDF reports with high-res visualizations and bottleneck analysis.",
            CLR_AMBER_BG, CLR_AMBER_BORDER, CLR_TEXT_AMBER
        )
    ]

    for i, (title, sub, body, bg, border, tcol) in enumerate(pillars):
        x = Inches(0.6 + i * 4.15)
        add_card(s3, x, Inches(1.6), Inches(3.85), Inches(5.2), bg=CLR_BG, border=CLR_BORDER_LIGHT)
        add_shape(s3, MSO_SHAPE.RECTANGLE, x, Inches(1.6), Inches(3.85), Inches(0.06), fill=border)
        
        # Header box
        add_card(s3, x + Inches(0.2), Inches(1.85), Inches(3.45), Inches(0.85), bg=bg, border=border, radius=False)
        tbox = s3.shapes.add_textbox(x + Inches(0.25), Inches(1.92), Inches(3.35), Inches(0.75))
        tf = tbox.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        set_run(p.add_run(), title, size=13, bold=True, color=tcol)
        p2 = tf.add_paragraph()
        set_run(p2.add_run(), sub, size=10, italic=True, color=CLR_TEXT_DARK)

        # Body
        tbox = s3.shapes.add_textbox(x + Inches(0.2), Inches(2.85), Inches(3.45), Inches(3.7))
        tf = tbox.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        lines = body.split("\n")
        for j, line in enumerate(lines):
            p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
            p.space_before = Pt(8)
            set_run(p.add_run(), line, size=10.5, bold=False, color=CLR_TEXT_BODY)

    # =========================================================================
    # SLIDE 4: Abstract
    # =========================================================================
    s4 = prs.slides.add_slide(blank_layout)
    add_shape(s4, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s4, "Abstract", "Executive Summary of the DeliverWise Decision-Support Platform", "PROJECT ABSTRACT")
    add_footer(s4, 4)

    abstract_cards = [
        ("Problem Statement", "Multi-channel food service businesses (combining physical dining, takeaways, and aggregator platforms like Swiggy and Zomato) suffer from unpredictable fulfillment delays. Unmonitored rush hours, weather spikes, and dispatch bottlenecks lead to customer dissatisfaction and lost revenue without centralized diagnostic visibility.", CLR_BLUE_BG, CLR_BLUE_BORDER, CLR_TEXT_BLUE),
        ("Proposed Solution", "DeliverWise is an internal decision-support web platform engineered to transform raw operational logs into actionable intelligence. It provides automated schema normalization for multi-format uploads (CSV/XLSX/JSON), dynamic KPI tracking, predictive delay risk modeling, and automated executive PDF report compilation.", CLR_TEAL_BG, CLR_TEAL_BORDER, CLR_TEXT_TEAL),
        ("Technical Methodology", "Developed using a decoupled Python FastAPI backend and modern Bootstrap/Plotly frontend. The predictive module incorporates an XGBoost binary classifier optimized for extreme class imbalance (~1.2% delay rate) using scale_pos_weight=80.02, evaluated rigorously via F1-score to maximize delay detection precision and recall.", CLR_PURPLE_BG, CLR_PURPLE_BORDER, CLR_TEXT_PURPLE),
        ("Practical Impact", "Empowers restaurant managers and franchise operators to proactively adjust kitchen staffing, dynamically calibrate order ETA buffers during peak hours or adverse weather, and export polished executive reports for stakeholders without third-party cloud lock-in.", CLR_AMBER_BG, CLR_AMBER_BORDER, CLR_TEXT_AMBER),
    ]

    for i, (title, desc, bg, border, tcol) in enumerate(abstract_cards):
        row = i // 2
        col = i % 2
        x = Inches(0.6 + col * 6.2)
        y = Inches(1.6 + row * 2.65)
        w = Inches(5.933)
        h = Inches(2.45)

        add_card(s4, x, y, w, h, bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT)
        add_shape(s4, MSO_SHAPE.RECTANGLE, x, y, Inches(0.08), h, fill=border)

        tbox = s4.shapes.add_textbox(x + Inches(0.25), y + Inches(0.18), w - Inches(0.4), h - Inches(0.35))
        tf = tbox.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        set_run(p.add_run(), title, size=14, bold=True, color=tcol)
        p2 = tf.add_paragraph()
        p2.space_before = Pt(8)
        set_run(p2.add_run(), desc, size=11, bold=False, color=CLR_TEXT_BODY)

    # =========================================================================
    # SLIDE 5: Requirement Specification (Two Clean Tables)
    # =========================================================================
    s5 = prs.slides.add_slide(blank_layout)
    add_shape(s5, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s5, "Requirement Specification", "Hardware Environment & Software Technology Stack", "SYSTEM SPECIFICATIONS")
    add_footer(s5, 5)

    # Hardware Section
    add_card(s5, Inches(0.6), Inches(1.6), Inches(5.9), Inches(5.2), bg=CLR_BG, border=CLR_BORDER_LIGHT)
    add_shape(s5, MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.6), Inches(5.9), Inches(0.06), fill=CLR_BLUE_BORDER)
    
    tbox = s5.shapes.add_textbox(Inches(0.85), Inches(1.8), Inches(5.4), Inches(0.35))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Hardware Requirements", size=15, bold=True, color=CLR_TEXT_DARK)

    # Hardware Table
    hw_rows = [
        ["Component", "Minimum Requirement", "Recommended Specification"],
        ["Processor", "Intel Core i3 / AMD Ryzen 3 (Dual Core)", "Intel Core i5 / Ryzen 5 (Quad Core+)"],
        ["RAM (Memory)", "8 GB DDR4", "16 GB DDR4/DDR5 for 200k+ rows"],
        ["Storage", "10 GB Free Storage Space", "Fast NVMe SSD for instant I/O"],
        ["Display", "1366 × 768 Resolution", "1920 × 1080 (Full HD Widescreen)"],
        ["Network", "Localhost / Standard LAN", "Standard TCP/IP Network Connection"],
    ]
    t_hw = s5.shapes.add_table(len(hw_rows), 3, Inches(0.85), Inches(2.25), Inches(5.4), Inches(4.3)).table
    t_hw.columns[0].width = Inches(1.4)
    t_hw.columns[1].width = Inches(2.0)
    t_hw.columns[2].width = Inches(2.0)

    for r_idx, row in enumerate(hw_rows):
        for c_idx, val in enumerate(row):
            cell = t_hw.cell(r_idx, c_idx)
            cell.text = ""
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            is_head = (r_idx == 0)
            set_run(p.add_run(), val, size=9.5 if not is_head else 10.5, bold=is_head or (c_idx == 0), color=CLR_TEXT_BLUE if is_head else CLR_TEXT_BODY)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CLR_BLUE_BG if is_head else (CLR_CARD_BG if r_idx % 2 == 1 else CLR_BG)

    # Software Section
    add_card(s5, Inches(6.833), Inches(1.6), Inches(5.9), Inches(5.2), bg=CLR_BG, border=CLR_BORDER_LIGHT)
    add_shape(s5, MSO_SHAPE.RECTANGLE, Inches(6.833), Inches(1.6), Inches(5.9), Inches(0.06), fill=CLR_TEAL_BORDER)

    tbox = s5.shapes.add_textbox(Inches(7.083), Inches(1.8), Inches(5.4), Inches(0.35))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Software & Library Stack", size=15, bold=True, color=CLR_TEXT_DARK)

    # Software Table
    sw_rows = [
        ["Layer / Category", "Technology / Framework", "Version & Purpose"],
        ["Operating System", "Windows 10 / 11 / Linux (64-bit)", "Cross-platform compatibility"],
        ["Programming Language", "Python & Modern JavaScript (ES6+)", "Python 3.11+ / Browser Native JS"],
        ["Web Backend Server", "FastAPI + Uvicorn (ASGI)", "Asynchronous high-throughput REST APIs"],
        ["Data Processing", "Pandas, NumPy, Joblib", "Vectorized parsing, filtering & profiling"],
        ["Machine Learning", "Scikit-Learn & XGBoost", "Classification, scaling & class-weight tuning"],
        ["Frontend UI & Charts", "Bootstrap 5.3 & Plotly.js", "Responsive layout & interactive visual graphs"],
        ["Document Engine", "ReportLab Platypus", "Automated PDF layout & vector canvas"],
    ]
    t_sw = s5.shapes.add_table(len(sw_rows), 3, Inches(7.083), Inches(2.25), Inches(5.4), Inches(4.3)).table
    t_sw.columns[0].width = Inches(1.5)
    t_sw.columns[1].width = Inches(2.0)
    t_sw.columns[2].width = Inches(1.9)

    for r_idx, row in enumerate(sw_rows):
        for c_idx, val in enumerate(row):
            cell = t_sw.cell(r_idx, c_idx)
            cell.text = ""
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            is_head = (r_idx == 0)
            set_run(p.add_run(), val, size=9 if not is_head else 10, bold=is_head or (c_idx == 0), color=CLR_TEXT_TEAL if is_head else CLR_TEXT_BODY)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CLR_TEAL_BG if is_head else (CLR_CARD_BG if r_idx % 2 == 1 else CLR_BG)

    # =========================================================================
    # SLIDE 6: System Flow Diagram
    # =========================================================================
    s6 = prs.slides.add_slide(blank_layout)
    add_shape(s6, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s6, "System Flow Diagram", "End-to-End Operational Pipeline & Data Lifecycle Workflow", "WORKFLOW SPECIFICATION")
    add_footer(s6, 6)

    flow_img = DIAG / "system_flow_clean.png"
    s6.shapes.add_picture(str(flow_img), Inches(0.8), Inches(1.6), Inches(11.733), Inches(5.15))

    # =========================================================================
    # SLIDE 7: Implementation Overview / System Architecture
    # =========================================================================
    s7 = prs.slides.add_slide(blank_layout)
    add_shape(s7, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s7, "System Architecture", "Decoupled 4-Tier Layered Architecture & Service Decomposition", "ARCHITECTURE SPECIFICATION")
    add_footer(s7, 7)

    arch_img = DIAG / "architecture_clean.png"
    s7.shapes.add_picture(str(arch_img), Inches(0.8), Inches(1.6), Inches(11.733), Inches(5.15))

    # =========================================================================
    # SLIDE 8: Implementation – Data Processing & Analytics
    # =========================================================================
    s8 = prs.slides.add_slide(blank_layout)
    add_shape(s8, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s8, "Implementation – Data Processing & Analytics", "Multi-Format Ingestion, Schema Normalization, Feature Derivation & Aggregation", "IMPLEMENTATION: DATA PIPELINE")
    add_footer(s8, 8)

    # Left: Data Pipeline Diagram
    dp_img = DIAG / "data_pipeline_clean.png"
    s8.shapes.add_picture(str(dp_img), Inches(0.6), Inches(1.6), Inches(5.7), Inches(5.1))

    # Right Top: Code Snippet 1 (Controlled Alias Mapping)
    code_map = [
        [("COLUMN_ALIASES", "kw"), (": ", None), ("dict", "kw"), ("[", None), ("str", "kw"), (", ", None), ("list", "kw"), ("[", None), ("str", "kw"), ("]] = {", None)],
        [("    ", None), ("'restaurant_branch'", "str"), (": [", None), ("'branch'", "str"), (", ", None), ("'outlet'", "str"), (", ", None), ("'location'", "str"), ("],", None)],
        [("    ", None), ("'distance_km'", "str"), (": [", None), ("'distance'", "str"), (", ", None), ("'delivery_distance'", "str"), (", ", None), ("'dist_km'", "str"), ("],", None)],
        [("    ", None), ("'traffic'", "str"), (": [", None), ("'traffic_level'", "str"), (", ", None), ("'traffic_condition'", "str"), ("],", None)],
        [("    ", None), ("'prep_time_min'", "str"), (": [", None), ("'prep_time'", "str"), (", ", None), ("'preparation_time'", "str"), ("]", None)],
        [("}", None), ("", None)],
        [("def", "kw"), (" rename_columns_controlled", "fn"), ("(df: pd.DataFrame):", None)],
        [("    norm = {re.sub(r'[^a-z0-9]', '', c.lower()): c for c in df.columns}", None)],
        [("    ", None), ("# Maps fuzzy user headers to standard schema without data loss", "comment")],
        [("    return df.rename(columns=rename_map), mapping_records", "kw")],
    ]
    create_code_box(s8, Inches(6.6), Inches(1.6), Inches(6.133), Inches(2.45), "backend/data.py — Controlled Column Mapping", code_map)

    # Right Bottom: Code Snippet 2 (Safe Feature Derivation)
    code_derive = [
        [("def", "kw"), (" derive_features", "fn"), ("(df: pd.DataFrame) -> tuple[pd.DataFrame, list]:", None)],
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
    create_code_box(s8, Inches(6.6), Inches(4.25), Inches(6.133), Inches(2.45), "backend/data.py — Safe Feature Derivation", code_derive)

    # =========================================================================
    # SLIDE 9: Implementation – ML Prediction
    # =========================================================================
    s9 = prs.slides.add_slide(blank_layout)
    add_shape(s9, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s9, "Implementation – Machine Learning Delay Prediction", "Class Imbalance Tuning, Multi-Model Comparison & F1-Based Selection", "IMPLEMENTATION: ML ENGINE")
    add_footer(s9, 9)

    # Left: ML Pipeline Diagram
    ml_img = DIAG / "ml_pipeline_clean.png"
    s9.shapes.add_picture(str(ml_img), Inches(0.6), Inches(1.6), Inches(5.6), Inches(5.1))

    # Right Top: Real Model Comparison Table (from metrics.json)
    add_card(s9, Inches(6.45), Inches(1.6), Inches(6.283), Inches(2.4), bg=CLR_BG, border=CLR_BORDER_LIGHT)
    tbox = s9.shapes.add_textbox(Inches(6.65), Inches(1.72), Inches(5.8), Inches(0.25))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Empirical Model Comparison (models/metrics.json)", size=11, bold=True, color=CLR_TEXT_DARK)

    ml_table_data = [
        ["Model Candidate", "Accuracy", "Precision", "Recall", "F1-Score", "Selection"],
        ["Logistic Regression", "88.55%", "9.73%", "99.80%", "0.1772", "Baseline"],
        ["Random Forest", "90.07%", "10.98%", "98.99%", "0.1977", "Candidate"],
        ["XGBoost Classifier", "91.07%", "11.55%", "93.52%", "0.2056", "SELECTED ✓"],
    ]
    t_ml = s9.shapes.add_table(len(ml_table_data), 6, Inches(6.6), Inches(2.05), Inches(5.983), Inches(1.8)).table
    t_ml.columns[0].width = Inches(1.65)
    t_ml.columns[1].width = Inches(0.82)
    t_ml.columns[2].width = Inches(0.82)
    t_ml.columns[3].width = Inches(0.82)
    t_ml.columns[4].width = Inches(0.85)
    t_ml.columns[5].width = Inches(1.02)

    for r_idx, row in enumerate(ml_table_data):
        for c_idx, val in enumerate(row):
            cell = t_ml.cell(r_idx, c_idx)
            cell.text = ""
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            is_head = (r_idx == 0)
            is_best = (r_idx == 3)
            col_txt = CLR_TEXT_PURPLE if is_head else (CLR_TEXT_TEAL if is_best else CLR_TEXT_BODY)
            set_run(p.add_run(), val, size=8.5 if not is_head else 9, bold=is_head or is_best, color=col_txt)
            cell.fill.solid()
            cell.fill.fore_color.rgb = CLR_PURPLE_BG if is_head else (CLR_TEAL_BG if is_best else (CLR_CARD_BG if r_idx % 2 == 1 else CLR_BG))

    # Right Bottom: Code Snippet (backend/ml.py Inference & Blend)
    code_ml = [
        [("def", "kw"), (" predict_delay", "fn"), ("(payload: dict) -> dict:", None)],
        [("    model, preprocessor, metrics = _load_artifacts()", None)],
        [("    row = pd.DataFrame([{col: payload[col] for col in FEATURE_COLS}])", None)],
        [("    features = preprocessor.transform(row)", None)],
        [("    model_proba = float(model.predict_proba(features)[0][1])", None)],
        [("    ops_score, factor_weights = _operational_risk(payload)", None)],
        [("    ", None), ("# Blended risk calibration for robust operational guidance", "comment")],
        [("    delay_risk = float(0.55 * model_proba + 0.45 * ops_score)", None)],
        [("    band = _risk_band(delay_risk)", None)],
        [("    return {'prediction': band['label'], 'delay_probability': delay_risk, 'factors': factors}", "kw")],
    ]
    create_code_box(s9, Inches(6.45), Inches(4.2), Inches(6.283), Inches(2.5), "backend/ml.py — Artifact Loading & Risk Blending", code_ml)

    # =========================================================================
    # SLIDE 10: Implementation – Backend & Frontend
    # =========================================================================
    s10 = prs.slides.add_slide(blank_layout)
    add_shape(s10, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s10, "Implementation – Backend & Frontend Integration", "FastAPI REST API Contracts, Asynchronous Fetchers & Plotly Visualizations", "IMPLEMENTATION: INTEGRATION")
    add_footer(s10, 10)

    # Top: Integration Flow Banner
    integ_img = DIAG / "integration_flow_clean.png"
    s10.shapes.add_picture(str(integ_img), Inches(1.4), Inches(1.5), Inches(10.533), Inches(1.6))

    # Bottom Left: Backend FastAPI Route Code Snippet
    code_api = [
        [("@app.post", "kw"), ("('/api/predict')", "str"), ("", None)],
        [("def", "kw"), (" api_predict", "fn"), ("(body: PredictRequest) -> dict[str, Any]:", None)],
        [("    _require_dataset()  ", None), ("# Enforces active dataset gate", "comment")],
        [("    availability = ml_service.prediction_feature_availability()", None)],
        [("    if not availability['available']:", "kw")],
        [("        raise HTTPException(status_code=409, detail=availability['message'])", None)],
        [("    return ml_service.predict_delay(body.model_dump())", "kw")],
    ]
    create_code_box(s10, Inches(0.6), Inches(3.3), Inches(5.9), Inches(3.4), "backend/main.py — FastAPI Prediction Route", code_api)

    # Bottom Right: Frontend Async API & Chart Code Snippet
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
    create_code_box(s10, Inches(6.833), Inches(3.3), Inches(5.9), Inches(3.4), "frontend/js/app.js — Async Fetch & Plotly Chart Rendering", code_fe)

    # =========================================================================
    # SLIDE 11: Test Case 1 – Dataset Upload & Validation
    # =========================================================================
    s11 = prs.slides.add_slide(blank_layout)
    add_shape(s11, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s11, "Test Case 1 – Dataset Upload & Validation", "Verification of Multi-Format Ingestion, Schema Mapping & Readiness Gate", "SYSTEM VERIFICATION: TC-01")
    add_footer(s11, 11)

    # Left: Test Case Specification Card
    add_card(s11, Inches(0.6), Inches(1.6), Inches(5.2), Inches(5.2), bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT)
    add_shape(s11, MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.6), Inches(5.2), Inches(0.06), fill=CLR_BLUE_BORDER)

    # Status Badge (PASSED)
    add_card(s11, Inches(4.3), Inches(1.8), Inches(1.3), Inches(0.35), bg=CLR_TEAL_BG, border=CLR_TEAL_BORDER, radius=False)
    tbox = s11.shapes.add_textbox(Inches(4.3), Inches(1.85), Inches(1.3), Inches(0.25))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "PASSED ✓", size=10, bold=True, color=CLR_TEXT_TEAL)

    tbox = s11.shapes.add_textbox(Inches(0.85), Inches(1.8), Inches(3.3), Inches(0.35))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Test Specification", size=15, bold=True, color=CLR_TEXT_DARK)

    tc1_details = [
        ("Test Case ID: ", "TC-01 (Data Ingestion & Validation)"),
        ("Target Module: ", "Data Service (backend/data.py & API upload)"),
        ("Test Input: ", "3,000-row sample CSV extracted from 200k operational dataset with custom column names."),
        ("Expected Result: ", "File validated, non-standard column headers automatically mapped, 10-feature readiness audit confirmed, UI unlocks inner pages."),
        ("Actual Result: ", "Upload confirmed with green banner: 'Dataset Successfully Loaded' (3,000 rows, 29 cols). Navigation links successfully unlocked in sessionStorage."),
        ("Verification: ", "100% feature coverage detected; zero data loss during normalization."),
    ]
    for h, desc in tc1_details:
        p = tf.add_paragraph()
        p.space_before = Pt(8)
        set_run(p.add_run(), h, size=10.5, bold=True, color=CLR_TEXT_DARK)
        set_run(p.add_run(), desc, size=10, bold=False, color=CLR_TEXT_BODY)

    # Right: Framed Screenshot (Upload Success)
    add_card(s11, Inches(6.05), Inches(1.6), Inches(6.683), Inches(5.2), bg=CLR_BG, border=CLR_BORDER_LIGHT)
    shot_upload = SHOTS / "03_upload_success.png"
    s11.shapes.add_picture(str(shot_upload), Inches(6.15), Inches(1.7), Inches(6.483), Inches(5.0))

    # =========================================================================
    # SLIDE 12: Test Case 2 – Delay Prediction & Recommendations
    # =========================================================================
    s12 = prs.slides.add_slide(blank_layout)
    add_shape(s12, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s12, "Test Case 2 – Delay Prediction & Recommendations", "Verification of ML Inference, Risk Scoring, Factor Attribution & Action Guidance", "SYSTEM VERIFICATION: TC-02")
    add_footer(s12, 12)

    # Left: Test Case Specification Card
    add_card(s12, Inches(0.6), Inches(1.6), Inches(5.2), Inches(5.2), bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT)
    add_shape(s12, MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.6), Inches(5.2), Inches(0.06), fill=CLR_PURPLE_BORDER)

    # Status Badge (PASSED)
    add_card(s12, Inches(4.3), Inches(1.8), Inches(1.3), Inches(0.35), bg=CLR_TEAL_BG, border=CLR_TEAL_BORDER, radius=False)
    tbox = s12.shapes.add_textbox(Inches(4.3), Inches(1.85), Inches(1.3), Inches(0.25))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "PASSED ✓", size=10, bold=True, color=CLR_TEXT_TEAL)

    tbox = s12.shapes.add_textbox(Inches(0.85), Inches(1.8), Inches(3.3), Inches(0.35))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Test Specification", size=15, bold=True, color=CLR_TEXT_DARK)

    tc2_details = [
        ("Test Case ID: ", "TC-02 (Predictive Inference & Advice)"),
        ("Target Module: ", "ML Service & Recommendation Engine"),
        ("Test Input Vector: ", "Branch=Branch_A, Source=Dine-in, Distance=8 km, Items=5, Weather=Cloudy, Traffic=High, Prep Time=28 min, Staff=8, Peak=Yes, Weekend=Yes."),
        ("Expected Result: ", "Accurate delay risk probability, classification tag, ranked risk drivers, and actionable operational recommendations."),
        ("Actual Result: ", "Returned 'Likely Delayed' (84% Risk). Correctly identified Peak Hour Demand, Heavy Traffic, Weekend Demand, and advised kitchen staffing buffers."),
        ("Verification: ", "Blended ML probability accurately reflects high operational congestion."),
    ]
    for h, desc in tc2_details:
        p = tf.add_paragraph()
        p.space_before = Pt(8)
        set_run(p.add_run(), h, size=10.5, bold=True, color=CLR_TEXT_DARK)
        set_run(p.add_run(), desc, size=10, bold=False, color=CLR_TEXT_BODY)

    # Right: Framed Screenshot (Predict Output)
    add_card(s12, Inches(6.05), Inches(1.6), Inches(6.683), Inches(5.2), bg=CLR_BG, border=CLR_BORDER_LIGHT)
    shot_predict = SHOTS / "05_predict.png"
    s12.shapes.add_picture(str(shot_predict), Inches(6.15), Inches(1.7), Inches(6.483), Inches(5.0))

    # =========================================================================
    # SLIDE 13: Test Case 3 – PDF Report Generation
    # =========================================================================
    s13 = prs.slides.add_slide(blank_layout)
    add_shape(s13, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s13, "Test Case 3 – PDF Report Generation", "Verification of Automated Management Summary Compilation via ReportLab", "SYSTEM VERIFICATION: TC-03")
    add_footer(s13, 13)

    # Left: Test Case Specification Card
    add_card(s13, Inches(0.6), Inches(1.6), Inches(5.2), Inches(5.2), bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT)
    add_shape(s13, MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.6), Inches(5.2), Inches(0.06), fill=CLR_AMBER_BORDER)

    # Status Badge (PASSED)
    add_card(s13, Inches(4.3), Inches(1.8), Inches(1.3), Inches(0.35), bg=CLR_TEAL_BG, border=CLR_TEAL_BORDER, radius=False)
    tbox = s13.shapes.add_textbox(Inches(4.3), Inches(1.85), Inches(1.3), Inches(0.25))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "PASSED ✓", size=10, bold=True, color=CLR_TEXT_TEAL)

    tbox = s13.shapes.add_textbox(Inches(0.85), Inches(1.8), Inches(3.3), Inches(0.35))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    set_run(p.add_run(), "Test Specification", size=15, bold=True, color=CLR_TEXT_DARK)

    tc3_details = [
        ("Test Case ID: ", "TC-03 (Executive PDF Generation)"),
        ("Target Module: ", "Report Service (backend/report.py & /api/report/pdf)"),
        ("Test Input: ", "Active dataset state with 3,000 operational records and computed aggregations."),
        ("Expected Result: ", "Dynamic compilation of a multi-page PDF deliverable containing Executive Summary, KPI tables, bottleneck cards, and mitigation plans."),
        ("Actual Result: ", "8-page professional PDF generated in <1.2s, returned with application/pdf MIME type, consistent headers/footers, and vector chart embeds."),
        ("Verification: ", "Downloaded file verified for typography, page-break safety, and table styling."),
    ]
    for h, desc in tc3_details:
        p = tf.add_paragraph()
        p.space_before = Pt(8)
        set_run(p.add_run(), h, size=10.5, bold=True, color=CLR_TEXT_DARK)
        set_run(p.add_run(), desc, size=10, bold=False, color=CLR_TEXT_BODY)

    # Right: Framed Screenshot (Report Page & Download Confirmation)
    add_card(s13, Inches(6.05), Inches(1.6), Inches(6.683), Inches(5.2), bg=CLR_BG, border=CLR_BORDER_LIGHT)
    shot_report = SHOTS / "07_report.png"
    s13.shapes.add_picture(str(shot_report), Inches(6.15), Inches(1.7), Inches(6.483), Inches(5.0))

    # =========================================================================
    # SLIDE 14: Output Screens – Website
    # =========================================================================
    s14 = prs.slides.add_slide(blank_layout)
    add_shape(s14, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s14, "Output Screens – Web Application", "Live Screenshots of All Four Core Modules in the DeliverWise Web Platform", "SYSTEM OUTPUTS: WEB INTERFACE")
    add_footer(s14, 14)

    web_screens = [
        ("1. Data Ingestion & Overview", SHOTS / "01_home_hero.png"),
        ("2. Analytics Dashboard (KPIs & Charts)", SHOTS / "04_analytics.png"),
        ("3. Delay Risk Prediction Module", SHOTS / "05_predict.png"),
        ("4. Prescriptive Operational Recommendations", SHOTS / "06_recommend.png"),
    ]

    for i, (label, img_p) in enumerate(web_screens):
        row = i // 2
        col = i % 2
        x = Inches(0.6 + col * 6.2)
        y = Inches(1.55 + row * 2.7)
        w = Inches(5.933)
        h = Inches(2.55)

        add_card(s14, x, y, w, h, bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT)
        # Title bar
        add_shape(s14, MSO_SHAPE.RECTANGLE, x, y, w, Inches(0.3), fill=CLR_CARD_BG_ALT)
        tbox = s14.shapes.add_textbox(x + Inches(0.12), y + Inches(0.04), w - Inches(0.24), Inches(0.24))
        tf = tbox.text_frame
        p = tf.paragraphs[0]
        set_run(p.add_run(), label, size=9.5, bold=True, color=CLR_TEXT_DARK)

        # Image
        s14.shapes.add_picture(str(img_p), x + Inches(0.08), y + Inches(0.34), w - Inches(0.16), h - Inches(0.42))

    # =========================================================================
    # SLIDE 15: Output Screens – Generated PDF Report
    # =========================================================================
    s15 = prs.slides.add_slide(blank_layout)
    add_shape(s15, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)
    add_header(s15, "Output Screens – Generated Executive PDF Report", "Selected Pages from the Automated DeliverWise Executive Management Report", "SYSTEM OUTPUTS: EXECUTIVE DELIVERABLE")
    add_footer(s15, 15)

    pdf_screens = [
        ("Cover Page & Metadata", SHOTS / "pdf_page_1.png", "Executive Title, Target Dataset Overview & Audit Info"),
        ("KPI Analysis & Performance", SHOTS / "pdf_page_3.png", "Total Orders, Revenue Summary & Quality Verification"),
        ("Prioritized Recommendations", SHOTS / "pdf_page_7.png", "Immediate, Short-Term & Ongoing Operational Cards"),
    ]

    for i, (title, img_p, sub) in enumerate(pdf_screens):
        x = Inches(0.6 + i * 4.15)
        w = Inches(3.85)
        h = Inches(5.2)

        add_card(s15, x, Inches(1.6), w, h, bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT)
        
        # Title Header
        tbox = s15.shapes.add_textbox(x + Inches(0.1), Inches(1.68), w - Inches(0.2), Inches(0.4))
        tf = tbox.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), title, size=11, bold=True, color=CLR_TEXT_DARK)
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        set_run(p2.add_run(), sub, size=8.5, color=CLR_TEXT_MUTED)

        # PDF Page Image
        s15.shapes.add_picture(str(img_p), x + Inches(0.2), Inches(2.2), w - Inches(0.4), Inches(4.45))

    # =========================================================================
    # SLIDE 16: Thank You
    # =========================================================================
    s16 = prs.slides.add_slide(blank_layout)
    add_shape(s16, MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5), fill=CLR_BG)

    # Decorative Card Frame
    add_card(s16, Inches(1.5), Inches(1.0), Inches(10.333), Inches(5.5), bg=CLR_CARD_BG, border=CLR_BORDER_LIGHT)
    add_shape(s16, MSO_SHAPE.RECTANGLE, Inches(1.5), Inches(1.0), Inches(10.333), Inches(0.08), fill=CLR_BLUE_BORDER)

    # Thank You Title
    tbox = s16.shapes.add_textbox(Inches(2.0), Inches(1.8), Inches(9.333), Inches(0.9))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "Thank You", size=40, bold=True, color=CLR_TEXT_DARK)

    # Subtitle
    tbox = s16.shapes.add_textbox(Inches(2.0), Inches(2.75), Inches(9.333), Inches(0.4))
    tf = tbox.text_frame
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "DeliverWise — AI-Powered Restaurant Analytics & Delay Prediction Platform", size=14, bold=False, color=CLR_TEXT_MUTED)

    # Divider
    add_shape(s16, MSO_SHAPE.RECTANGLE, Inches(4.666), Inches(3.4), Inches(4.0), Inches(0.02), fill=CLR_BORDER_LIGHT)

    # Student Details Summary Box
    add_card(s16, Inches(3.2), Inches(3.7), Inches(6.933), Inches(2.2), bg=CLR_BG, border=CLR_BORDER_LIGHT)
    tbox = s16.shapes.add_textbox(Inches(3.4), Inches(3.85), Inches(6.533), Inches(1.9))
    tf = tbox.text_frame
    tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

    lines_ty = [
        ("Harsha Priya Putta", 14, True, CLR_TEXT_DARK),
        ("Roll Number: Y23CM147  |  B.Tech — CSE (AI & ML)", 11.5, False, CLR_TEXT_BODY),
        ("R.V.R. & J.C. College of Engineering, Guntur", 11.5, False, CLR_TEXT_BODY),
        ("Internship Organization: Eduskills Foundation (in partnership with Celonis)", 11.5, False, CLR_TEXT_BLUE),
        ("Internship Duration: 02 April 2026 – 04 June 2026", 11, True, CLR_TEXT_MUTED),
    ]
    for i, (text, sz, bld, clr) in enumerate(lines_ty):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER
        p.space_before = Pt(4)
        set_run(p.add_run(), text, size=sz, bold=bld, color=clr)

    # Save presentation
    try:
        prs.save(OUT_FILE)
        print(f"MASTER PPT SAVED SUCCESSFULLY TO: {OUT_FILE}")
    except PermissionError:
        prs.save(OUT_ALT)
        print(f"MASTER PPT SAVED TO FALLBACK: {OUT_ALT}")


if __name__ == "__main__":
    build_all_slides()
