"""Build the CM451 Industrial Internship report (draft v1)."""

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
PROJ = ROOT.parent
FIG = ROOT / "figures"
SHOTS = PROJ / "ppt" / "screenshots"
LOGO = PROJ / "ppt" / "assets" / "user_logo.png"
OUT = ROOT / "v2_HarshaPriya_Industrial_Internship_Report.docx"

FONT = "Times New Roman"
CODE_FONT = "Consolas"
INK = RGBColor(0x1E, 0x29, 0x3B)


def _rfonts(run, name):
    run.font.name = name
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)


def run_fmt(run, text, size=12, bold=False, italic=False, name=FONT, color=INK):
    run.text = text
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size)
    run.font.color.rgb = color
    _rfonts(run, name)


def add_run(p, text, size=12, bold=False, italic=False, name=FONT, color=INK):
    run = p.add_run(text)
    run_fmt(run, text, size=size, bold=bold, italic=italic, name=name, color=color)
    return run


def set_para(p, align=None, before=0, after=8, line=1.5, first_indent=None):
    if align is not None:
        p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    if first_indent is not None:
        pf.first_line_indent = Inches(first_indent)


def center(doc, text, size=16, bold=True, italic=False, after=6, before=0):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, before=before, after=after, line=1.5)
    add_run(p, text, size=size, bold=bold, italic=italic)
    return p


def _strip_inline_cites(text: str) -> str:
    text = re.sub(r"\s*\[\d+\](?:,\s*\[\d+\])*", "", text)
    return re.sub(r" +", " ", text).strip()


def body(doc, text, after=8, before=0, line=1.5):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.JUSTIFY, before=before, after=after, line=line)
    add_run(p, _strip_inline_cites(text), size=12)
    return p


def chapter(doc, text, before=12, after=12):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, before=before, after=after, line=1.5)
    add_run(p, text.upper(), size=14, bold=True)
    return p


def subhead(doc, text, before=12, after=6, line=1.5):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.LEFT, before=before, after=after, line=line)
    add_run(p, text, size=12, bold=True)
    return p


def subsub(doc, text):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.LEFT, before=6, after=6, line=1.5)
    add_run(p, text, size=12, italic=True)
    return p


def bullet(doc, text, after=4, line=1.5):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.JUSTIFY, after=after, line=line)
    pf = p.paragraph_format
    pf.left_indent = Inches(0.35)
    add_run(p, "•  " + _strip_inline_cites(text), size=12)
    return p


def caption_fig(doc, text):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, before=4, after=12, line=1.0)
    add_run(p, text, size=10, italic=True)
    return p


def caption_tbl(doc, text):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, before=10, after=6, line=1.0)
    add_run(p, text, size=10, bold=True)
    return p


def blank_lines(doc, n=1, after=6):
    for _ in range(n):
        p = doc.add_paragraph()
        set_para(p, after=after, line=1.5)
        add_run(p, "")


def page_break(doc):
    doc.add_page_break()


def add_picture_safe(doc, path, width=6.2):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, before=6, after=2, line=1.0)
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width))
    return p


def placeholder_box(doc, title, what_to_put, extra=""):
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F8FAFC")
    tcPr.append(shd)
    cell.text = ""
    p = cell.paragraphs[0]
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, after=4, line=1.15)
    add_run(p, title, size=12, bold=True)
    p2 = cell.add_paragraph()
    set_para(p2, WD_ALIGN_PARAGRAPH.CENTER, after=2, line=1.15)
    add_run(p2, what_to_put, size=11)
    if extra:
        p3 = cell.add_paragraph()
        set_para(p3, WD_ALIGN_PARAGRAPH.CENTER, after=4, line=1.15)
        add_run(p3, extra, size=10, italic=True)
    doc.add_paragraph()


def set_table_borders_none(table):
    tbl = table._tbl
    tblPr = tbl.tblPr
    if tblPr is None:
        tblPr = OxmlElement("w:tblPr")
        tbl.insert(0, tblPr)
    for child in list(tblPr):
        if child.tag == qn("w:tblBorders"):
            tblPr.remove(child)
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        el.set(qn("w:sz"), "0")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "auto")
        borders.append(el)
    tblPr.append(borders)


def shade_cell(cell, fill="F4F4F4"):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_cell_text(cell, text, size=11, bold=False, align=WD_ALIGN_PARAGRAPH.LEFT, name=FONT, line=1.15):
    cell.text = ""
    p = cell.paragraphs[0]
    set_para(p, align, after=2, line=line)
    add_run(p, text, size=size, bold=bold, name=name)


def set_cell_margins(cell, top=60, bottom=60, left=80, right=80):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag == qn("w:tcMar"):
            tcPr.remove(child)
    tcMar = OxmlElement("w:tcMar")
    for edge, val in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        node = OxmlElement(f"w:{edge}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_row_height(row, twips, rule="atLeast"):
    tr = row._tr
    trPr = tr.get_or_add_trPr()
    for child in list(trPr):
        if child.tag == qn("w:trHeight"):
            trPr.remove(child)
    trHeight = OxmlElement("w:trHeight")
    trHeight.set(qn("w:val"), str(int(twips)))
    trHeight.set(qn("w:hRule"), rule)
    trPr.append(trHeight)


def add_code_block(doc, filename, code):
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.LEFT, before=8, after=2, line=1.0)
    add_run(p, filename, size=10, bold=True, color=RGBColor(0x20, 0x43, 0x5E))
    table = doc.add_table(rows=1, cols=1)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.cell(0, 0)
    shade_cell(cell, "F4F6F8")
    cell.text = ""
    p = cell.paragraphs[0]
    set_para(p, WD_ALIGN_PARAGRAPH.LEFT, after=0, line=1.08)
    p.paragraph_format.left_indent = Inches(0.08)
    add_run(p, code.strip("\n"), size=8.5, name=CODE_FONT)
    doc.add_paragraph()


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    _rfonts(run, FONT)
    run.font.size = Pt(12)
    fld1 = OxmlElement("w:fldChar")
    fld1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = " PAGE "
    fld2 = OxmlElement("w:fldChar")
    fld2.set(qn("w:fldCharType"), "end")
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)


def start_numbered_section(doc):
    section = doc.add_section(WD_SECTION.NEW_PAGE)
    section.page_width = Inches(8.27)
    section.page_height = Inches(11.69)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.footer.is_linked_to_previous = False
    section.header.is_linked_to_previous = False
    sectPr = section._sectPr
    pgNumType = OxmlElement("w:pgNumType")
    pgNumType.set(qn("w:start"), "1")
    sectPr.append(pgNumType)
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.clear()
    add_page_number(p)
    return section


def simple_table(
    doc,
    headers,
    rows,
    col_w=None,
    font_size=10,
    cell_pad=50,
    min_row_twips=None,
    header_row_twips=None,
    cell_line=1.15,
):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        set_cell_text(
            cell, h, size=font_size, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, line=cell_line
        )
        shade_cell(cell, "E8EEF4")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell, top=cell_pad, bottom=cell_pad, left=90, right=90)
    for r_i, row in enumerate(rows, 1):
        for c_i, val in enumerate(row):
            cell = table.rows[r_i].cells[c_i]
            set_cell_text(cell, val, size=font_size, line=cell_line)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell, top=cell_pad, bottom=cell_pad, left=90, right=90)
    if col_w:
        for row in table.rows:
            for i, w in enumerate(col_w):
                row.cells[i].width = Inches(w)
    if header_row_twips:
        set_row_height(table.rows[0], header_row_twips, rule="atLeast")
    if min_row_twips:
        for row in table.rows[1:]:
            set_row_height(row, min_row_twips, rule="atLeast")
    return table


CODE_MAP = r"""
def map_columns(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict[str, str]], list[str]]:
    normalized_to_original: dict[str, str] = {}
    for col in df.columns:
        normalized_to_original[_normalize_name(col)] = str(col)

    mapping_records: list[dict[str, str]] = []
    rename_map: dict[str, str] = {}
    used_originals: set[str] = set()

    for target, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            key = _normalize_name(alias)
            if key in normalized_to_original:
                original = normalized_to_original[key]
                if original in used_originals:
                    continue
                rename_map[original] = target
                used_originals.add(original)
                mapping_records.append(
                    {"original": original, "mapped_to": target, "status": "Detected"}
                )
                break

    out = df.rename(columns=rename_map).copy()
    out = out.loc[:, ~out.columns.duplicated()]
    unused = [c for c in df.columns if c not in used_originals]
    return out, mapping_records, unused
""".strip()

CODE_DERIVE = r"""
def derive_features(df: pd.DataFrame) -> tuple[pd.DataFrame, list[dict[str, str]]]:
    out = df.copy()
    derived: list[dict[str, str]] = []

    if "datetime" in out.columns:
        dt = pd.to_datetime(out["datetime"], errors="coerce")
        out["datetime"] = dt
        if "weekend" not in out.columns:
            out["weekend"] = dt.dt.dayofweek.isin([5, 6]).map({True: "Yes", False: "No"})
            derived.append({"feature": "weekend", "source": "datetime", "status": "Derived"})
        if "peak_hour" not in out.columns:
            hour = dt.dt.hour
            peak = hour.between(12, 14) | hour.between(19, 21)
            out["peak_hour"] = peak.map({True: "Yes", False: "No"})
            derived.append({"feature": "peak_hour", "source": "datetime", "status": "Derived"})

    if (
        "delay_status" not in out.columns
        and "delivery_time_min" in out.columns
        and "estimated_delivery_time_min" in out.columns
    ):
        actual = pd.to_numeric(out["delivery_time_min"], errors="coerce")
        estimated = pd.to_numeric(out["estimated_delivery_time_min"], errors="coerce")
        out["delay_status"] = (actual > estimated).map({True: "Delayed", False: "On Time"})
        derived.append({
            "feature": "delay_status",
            "source": "delivery_time_min + estimated_delivery_time_min",
            "status": "Derived",
        })
    return out, derived
""".strip()

CODE_ML = r"""
def predict_delay(payload: dict[str, Any]) -> dict[str, Any]:
    model, preprocessor, metrics = _load_artifacts()
    row = pd.DataFrame([{col: payload[col] for col in FEATURE_COLS}])
    features = preprocessor.transform(row)
    model_proba = float(model.predict_proba(features)[0][1])
    ops_score, factor_weights = _operational_risk(payload)
    # Blend ML probability with operational risk factors
    delay_risk = float(0.55 * model_proba + 0.45 * ops_score)
    band = _risk_band(delay_risk)
    return {
        "prediction": band["label"],
        "delay_probability": round(delay_risk, 4),
        "factors": _select_factors(factor_weights, band),
        "model_used": metrics.get("selected_model"),
    }
""".strip()

CODE_API = r"""
@app.post("/api/predict")
def api_predict(body: PredictRequest) -> dict[str, Any]:
    _require_dataset()
    availability = ml_service.prediction_feature_availability()
    if not availability["available"]:
        raise HTTPException(
            status_code=409,
            detail=availability.get("message")
            or "Prediction is unavailable for the current dataset.",
        )
    return ml_service.predict_delay(body.model_dump())
""".strip()

CODE_FE = r"""
async function apiGet(path, params = {}) {
  const query = qs(params);
  const url = query ? `${API_BASE}${path}?${query}` : `${API_BASE}${path}`;
  const res = await fetch(url);
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(typeof err.detail === "string" ? err.detail : "Request failed");
  }
  return res.json();
}

function plotPie(divId, labels, values, title) {
  Plotly.newPlot(
    divId,
    [{ labels, values, type: "pie", hole: 0.42, textinfo: "label+percent" }],
    { title: { text: title }, showlegend: false },
    { responsive: true, displayModeBar: false }
  );
}
""".strip()


def build():
    doc = Document()
    sec0 = doc.sections[0]
    sec0.page_width = Inches(8.27)
    sec0.page_height = Inches(11.69)
    sec0.left_margin = Inches(1.0)
    sec0.right_margin = Inches(1.0)
    sec0.top_margin = Inches(1.0)
    sec0.bottom_margin = Inches(1.0)
    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(12)
    style.font.color.rgb = INK

    # Front footer empty
    fp = sec0.footer.paragraphs[0]
    fp.text = ""

    # ---------- COVER ----------
    center(doc, "A Report on", 16, True, after=8, before=12)
    center(doc, "INDUSTRIAL INTERNSHIP", 16, True, after=6)
    center(doc, "AT", 16, True, after=6)
    center(doc, "Eduskills Foundation, Virtual", 16, True, after=10)
    center(doc, "ON", 14, True, after=6)
    center(
        doc,
        "DELIVERWISE – AI-POWERED RESTAURANT ANALYTICS & DELIVERY PREDICTION PLATFORM",
        14,
        True,
        after=14,
    )
    center(doc, "Submitted by", 12, True, italic=True, after=6)
    center(doc, "HARSHA PRIYA PUTTA", 14, True, after=4)
    center(doc, "Y23CM147", 12, False, after=10)
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, after=4, line=1.5)
    add_run(p, "In partial fulfillment of the requirements for the award of the", 14, italic=True)
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, after=16, line=1.5)
    add_run(p, "CM451 – Industrial Internship", 14, bold=True, italic=True)

    if LOGO.exists():
        add_picture_safe(doc, LOGO, width=1.7)

    center(doc, "COMPUTER SCIENCE AND ENGINEERING (AI & ML)", 16, True, before=10, after=6)
    center(doc, "R.V.R. & J.C. COLLEGE OF ENGINEERING (AUTONOMOUS)", 16, True, after=2)
    center(doc, "GUNTUR – 522019, ANDHRA PRADESH", 16, True, after=16)
    center(doc, "September, 2026.", 14, True, after=0)

    # ---------- CERTIFICATE ----------
    page_break(doc)
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, before=0, after=8, line=1.15)
    add_run(p, "INTERNSHIP CERTIFICATE COPY", size=14, bold=True)
    add_picture_safe(doc, FIG / "certificate.png", width=6.35)

    # ---------- DECLARATION ----------
    page_break(doc)
    p = doc.add_paragraph()
    set_para(p, WD_ALIGN_PARAGRAPH.CENTER, before=0, after=10, line=1.5)
    add_run(p, "DECLARATION", size=14, bold=True)
    blank_lines(doc, 1, after=8)
    body(
        doc,
        "I hereby declare that the Industrial Internship work entitled “DeliverWise – AI-Powered Restaurant Analytics & Delivery Prediction Platform”, submitted to the Department of Computer Science and Engineering (AI & ML), R.V.R. & J.C. College of Engineering (Autonomous), is an authentic record of the work carried out by me during the Industrial Internship (CM451 – Industrial Internship / Professional Certification) at Eduskills Foundation.",
        after=8,
    )
    body(
        doc,
        "This work has not been submitted elsewhere for the award of any degree/diploma/certificate. All sources of information have been duly acknowledged.",
        after=8,
    )
    blank_lines(doc, 4, after=8)

    stu = doc.add_table(rows=1, cols=2)
    set_table_borders_none(stu)
    stu.rows[0].cells[0].width = Inches(3.13)
    stu.rows[0].cells[1].width = Inches(3.13)
    left = stu.rows[0].cells[0]
    left.text = ""
    set_para(left.paragraphs[0], WD_ALIGN_PARAGRAPH.LEFT, after=0, line=1.5)
    add_run(left.paragraphs[0], "")
    right = stu.rows[0].cells[1]
    right.text = ""
    student_lines = [
        "Student Name",
        "Harsha Priya Putta",
        "Register No.: Y23CM147",
        "Department: CSE (AI & ML)",
    ]
    for j, line in enumerate(student_lines):
        para = right.paragraphs[0] if j == 0 else right.add_paragraph()
        set_para(para, WD_ALIGN_PARAGRAPH.CENTER, after=2, line=1.5)
        add_run(para, line, size=12)

    blank_lines(doc, 4, after=8)

    fac = doc.add_table(rows=1, cols=3)
    set_table_borders_none(fac)
    staff = [
        [
            "K. V. Narasimha Reddy",
            "Assistant Professor,",
            "Internship Section",
            "Co-Ordinator,",
            "Dept. of CSE (AI & ML)",
        ],
        [
            "Rajesh Garapati,",
            "Assistant Professor,",
            "Internship Department",
            "Co-Ordinator,",
            "Dept. of CSE (AI & ML)",
        ],
        [
            "Dr. G. Rama Mohan Babu,",
            "Professor,",
            "Head of Department,",
            "Dept. of CSE (AI & ML)",
        ],
    ]
    for i, lines in enumerate(staff):
        cell = fac.rows[0].cells[i]
        cell.text = ""
        cell.width = Inches(2.09)
        for j, line in enumerate(lines):
            para = cell.paragraphs[0] if j == 0 else cell.add_paragraph()
            set_para(para, WD_ALIGN_PARAGRAPH.CENTER, after=1, line=1.15)
            add_run(para, line, size=11, bold=(j == 0))

    # ---------- TOC ----------
    page_break(doc)
    chapter(doc, "Table of Contents")
    toc_rows = [
        ["1. Introduction & Company Profile", "1"],
        ["    1.1 Company Name & Background", ""],
        ["    1.2 Year of Establishment", ""],
        ["    1.3 Products / Services", ""],
        ["    1.4 Vision & Mission", ""],
        ["    1.5 Organizational Structure", ""],
        ["    1.6 Process Intelligence Partner (Celonis)", ""],
        ["2. Objectives of Internship", ""],
        ["3. Roles & Responsibilities", ""],
        ["    3.1 Daily Tasks", ""],
        ["    3.2 Team Collaboration", ""],
        ["    3.3 Independent Contributions", ""],
        ["4. Tools & Technologies Used", ""],
        ["5. Description of Work Done / Project", ""],
        ["    5.1 Project Overview", ""],
        ["    5.2 Methodology & Approach", ""],
        ["    5.3 Diagrams / Flowcharts", ""],
        ["6. Screenshots / Code Snippets", ""],
        ["7. Learning Outcomes", ""],
        ["8. Industry Relevance", ""],
        ["9. Conclusion", ""],
        ["10. References (IEEE Format)", ""],
        ["11. Appendices", ""],
        ["    11.1 Additional Screenshots", ""],
        ["    11.2 Datasets / Reports", ""],
        ["    11.3 Supporting Material", ""],
    ]
    caption_tbl(doc, "Table C.1: Contents")
    simple_table(
        doc,
        ["Chapter / Section", "Page No."],
        toc_rows,
        col_w=[5.35, 0.92],
        font_size=11,
        cell_pad=40,
        min_row_twips=240,
        header_row_twips=280,
        cell_line=1.0,
    )

    # ---------- BODY (page numbers start) ----------
    start_numbered_section(doc)

    chapter(doc, "1. Introduction & Company Profile")
    body(
        doc,
        "This report presents the work completed during the Business Analyst Virtual Internship offered through EduSkills Foundation in association with AICTE and supported by Celonis. The internship was carried out in virtual mode from 02 April 2026 to 04 June 2026. The official internship title is Business Analyst Virtual Internship. The technical work completed for CM451 lies in the broader eligible domain of Data Analytics and Prediction. The internship title is not renamed in this report.",
    )
    body(
        doc,
        "The individual project developed during the internship is DeliverWise, an internal restaurant analytics and delivery-prediction dashboard. The system answers three operational questions: what happened (descriptive analytics), what will happen (delay-risk prediction), and what should be done (rule-based recommendations and an executive PDF report). DeliverWise is not a food-ordering application.",
    )

    subhead(doc, "1.1 Company Name & Background")
    body(
        doc,
        "The internship organisation is EduSkills Foundation, a non-profit organisation that works to build an Industry 4.0-ready digital workforce in India. According to its official website, EduSkills focuses on reducing the gap between academia and industry by giving students and faculty access to industry-aligned curriculum, virtual internships, and skilling programmes [1], [2]. The Foundation works with students, faculty, educational institutions, and government bodies. Its stated operating model covers education, employment, and entrepreneurship [1], [2].",
    )
    body(
        doc,
        "The official website lists a corporate office near AICTE at Nelson Mandela Marg, Vasant Kunj, New Delhi, and a head office at DLF Cyber City, Bhubaneswar, Odisha [1], [2]. Additional city presence mentioned on the About page includes Hyderabad, Bengaluru, Pune, and Vijayawada [2]. The internship itself was virtual and was administered through the EduSkills and AICTE internship process rather than an on-site office posting [3].",
    )
    body(
        doc,
        "EduSkills reports a large national footprint for its programmes, including collaboration with hundreds of institutes and multiple corporate technology partners [3]. One of those partners is Celonis, which supports the Business Analyst / process-intelligence virtual internship track [3], [4]. The student completed the programme as an individual virtual intern and then implemented DeliverWise as the project submission.",
    )

    subhead(doc, "1.2 Year of Establishment")
    body(
        doc,
        "Public organisation records list EduSkills Foundation as founded in 2019 and headquartered in Bhubaneswar, Odisha [5]. The Foundation later expanded virtual internship delivery with AICTE and the Ministry of Education, including programmes supported by global technology companies [3], [4]. The 2026 Business Analyst Virtual Internship attended for this report is part of that continuing AICTE–EduSkills virtual internship series [3], [4].",
    )

    subhead(doc, "1.3 Products / Services")
    body(
        doc,
        "EduSkills does not sell a consumer software product in the way a private IT firm does. Its public offerings are educational and skilling services [1], [2]:",
    )
    bullet(doc, "AICTE–EduSkills Virtual Internship programmes, including the Celonis-supported Business Analyst track.")
    bullet(doc, "Structured 8-week learning modules, online assessments, project submission, and certification.")
    bullet(doc, "AICTE ATAL–EduSkills Faculty Development Programmes.")
    bullet(doc, "Institute membership, curriculum access, and industry-partner course portals.")
    bullet(doc, "Completion credentials such as course certificates, internship certificates, and digital badges [3], [4].")
    body(
        doc,
        "For the Business Analyst Virtual Internship, the published process is typically: registration on the AICTE and EduSkills portals, offer-letter issuance after initial course progress, completion of online modules and assessments, project work, and a final internship certificate from AICTE and EduSkills [3], [4]. Students may also receive a Celonis course-completion credential for the process-mining fundamentals component [3].",
    )

    subhead(doc, "1.4 Vision & Mission")
    body(
        doc,
        "EduSkills states that it is a non-profit organisation which enables an Industry 4.0-ready digital workforce in India. Its published vision is to fill the gap between academia and industry by ensuring world-class curriculum access for faculty and students [1], [2]. The About page also frames a broader vision of contributing to “Skilled India” by providing holistic solutions to stakeholders in the education ecosystem [2].",
    )
    body(
        doc,
        "The published mission on the official About page is to positively impact one million beneficiaries [2]. The organisation says it does this by identifying skill gaps and mapping them to current technical skills, and by connecting students, faculty, institutions, and government through skilling interventions [1], [2]. These statements are reproduced here from the official website and are not rewritten as marketing claims about the student’s own project.",
    )

    subhead(doc, "1.5 Organizational Structure")
    body(
        doc,
        "EduSkills publishes office locations and programme roles (institute SPOC, student login, corporate partners, and support contacts) rather than a detailed public organisation chart [1], [2]. From the information that is publicly available, the Foundation is a registered non-profit with a head office in Bhubaneswar and a corporate office in New Delhi, and it delivers programmes nationally in virtual mode [1], [2], [5]. Corporate partners such as Celonis provide the domain platform and course content for specific internship tracks [3], [4]. College-side coordination for CM451 is handled by the Department of Computer Science and Engineering (AI & ML) at R.V.R. & J.C. College of Engineering.",
    )

    subhead(doc, "1.6 Process Intelligence Partner (Celonis)")
    body(
        doc,
        "Celonis is the process-intelligence partner for this virtual internship track. Celonis states that it was founded in 2011 and is headquartered in Munich and New York [6]. The company develops process-mining and process-intelligence software used to find friction, delays, and bottlenecks in enterprise workflows [6]. The internship programme uses this process view as the business-analysis context. DeliverWise applies the same idea—find delay, explain it, and recommend an action—to multi-channel restaurant operations (dine-in, takeaway, Swiggy, and Zomato). Celonis is not claimed as the student’s employer, and no Celonis mentor name is used because none was assigned.",
    )

    page_break(doc)
    chapter(doc, "2. Objectives of Internship")
    body(
        doc,
        "The internship title is Business Analyst Virtual Internship. The academic and technical objective of the CM451 project is to practise Data Analytics and Prediction on a realistic operations dataset. The work was individual. No office team, stand-up ritual, or industry mentor was part of the delivery model.",
    )
    subhead(doc, "2.1 Primary Objectives")
    bullet(doc, "Complete the EduSkills / AICTE virtual internship requirements for the Business Analyst track.")
    bullet(doc, "Translate process-analysis ideas (delay, bottleneck, evidence, recommended action) into a working analytics system.")
    bullet(doc, "Build DeliverWise as an individual project that a restaurant manager can use after uploading operations data.")
    bullet(doc, "Keep the implementation honest: descriptive analytics, a trained delay classifier, and rule-based recommendations.")
    bullet(doc, "Document the system so that college reviews can be checked against the running application.")
    subhead(doc, "2.2 Learning Goals and Technical Skills")
    bullet(doc, "Data handling: multi-format upload, controlled column alias mapping, and safe feature derivation.")
    bullet(doc, "Analytics: KPIs, filters, and Plotly visualisations for branch, channel, weather, and peak-hour views.")
    bullet(doc, "Prediction: compare classification models on a 200,000-order dataset and deploy the selected XGBoost delay model.")
    bullet(doc, "Software construction: FastAPI backend, HTML/CSS/JavaScript frontend, and ReportLab PDF output.")
    bullet(doc, "Evaluation: read Accuracy, Precision, Recall, and F1-score from the held-out test set before selecting the deployed model.")
    bullet(doc, "Testing the upload-to-report path on sample files so missing columns reduced capabilities instead of crashing the application.")
    bullet(doc, "Documentation: this internship report in the college format, with application screenshots in the appendix.")
    subhead(doc, "2.3 Professional Objectives")
    bullet(doc, "Work independently on a complete project lifecycle: data, model, interface, report, and testing.")
    bullet(doc, "Write technical explanations that match the actual code rather than generic internship language.")
    bullet(doc, "Acknowledge sources from 2023–2026 that support delivery-time prediction and process analysis.")
    bullet(doc, "State limitations clearly, including class imbalance and the absence of an assigned industry mentor.")
    body(
        doc,
        "These objectives stayed within the virtual internship model: there was no office posting and no assigned mentor. The project was still required to be complete enough for a reviewer to upload data, open each module, and read this report against the running system. The remaining chapters follow that plan: tools used, work completed, code, learning outcomes, and appendices.",
    )

    page_break(doc)
    chapter(doc, "3. Roles & Responsibilities")
    body(
        doc,
        "The role during the internship was that of a student intern on the Business Analyst Virtual Internship. There was no assigned industry mentor and no on-site team. All project implementation, testing, and documentation for DeliverWise were carried out individually.",
    )
    subhead(doc, "3.1 Daily Tasks")
    body(
        doc,
        "A typical work day was organised around the current module of the system rather than around office meetings. Recurring tasks included the following.",
    )
    bullet(doc, "Reading operational columns in the restaurant dataset and deciding which fields were required for analytics or prediction.")
    bullet(doc, "Writing and checking Python code in backend/data.py, backend/ml.py, backend/recommend.py, and backend/report.py.")
    bullet(doc, "Updating frontend pages and JavaScript so upload, analytics, prediction, recommendations, and PDF download stayed consistent.")
    bullet(doc, "Training or reloading the delay model and reading metrics.json after each comparison run.")
    bullet(doc, "Running the FastAPI server, uploading a sample file, and recording screenshots for review and for this report.")
    bullet(doc, "Checking that dashboard KPIs and the generated executive PDF referred to the same uploaded dataset.")
    bullet(doc, "Writing short notes on what failed (missing columns, gated navigation, class imbalance) and fixing that path.")

    subhead(doc, "3.2 Team Collaboration")
    body(
        doc,
        "This internship did not include a development team at EduSkills or Celonis. Collaboration was limited to college-side academic submission (reviews and this report) and to using published documentation for tools and for the hosting organisations [1], [6], [13], [15]. Chapter 3 therefore does not describe stand-up meetings, Jira boards, or peer code review, because those activities were not part of this virtual internship.",
    )

    subhead(doc, "3.3 Independent Contributions")
    body(
        doc,
        "The following items were implemented independently as the internship project:",
    )
    bullet(doc, "End-to-end DeliverWise web application: upload gate, analytics dashboard, prediction page, recommendations, and PDF report.")
    bullet(doc, "Controlled schema mapping and derived fields (weekend, peak hour, delay status) that fail safely when columns are missing.")
    bullet(doc, "XGBoost delay-risk model trained on 200,000 operational records, with an operational-risk blend for explanation.")
    bullet(doc, "Evidence-backed recommendation cards and a multi-page executive PDF generated with ReportLab.")
    bullet(doc, "Review presentations and the present internship report, with application screenshots placed in the appendix.")
    bullet(doc, "Evaluation notes for the 200,000-record held-out comparison used to select XGBoost for deployment.")
    body(
        doc,
        "Because the internship was individual, the items above were designed, implemented, checked, and documented by the student. College reviews used this material rather than a team demonstration. The same application screenshots and 200,000-record evaluation notes reappear in later chapters and in the appendix.",
    )

    page_break(doc)
    chapter(doc, "4. Tools & Technologies Used")
    body(
        doc,
        "Only tools that were actually used in DeliverWise are listed below. Unused research-stack items (for example PyTorch or cloud deployment) are not claimed.",
        after=6,
    )
    caption_tbl(doc, "Table 4.1: Tools and Technologies Used in DeliverWise")
    simple_table(
        doc,
        ["Layer", "Tool / Library", "Purpose in this project"],
        [
            ["Frontend", "HTML, CSS, JavaScript", "Pages, layout, and client logic"],
            ["Frontend", "Bootstrap", "Responsive UI components"],
            ["Frontend", "Plotly.js", "Interactive analytics charts"],
            ["Backend", "Python 3 / FastAPI", "REST API and static page serving"],
            ["Data", "Pandas, NumPy", "Upload, mapping, KPIs, filters"],
            ["Data", "OpenPyXL", "Excel (.xlsx) ingest"],
            ["ML", "scikit-learn", "Preprocessing and baseline models"],
            ["ML", "XGBoost", "Selected delay classifier"],
            ["ML", "joblib", "Persist model and preprocessor"],
            ["Report", "ReportLab, Matplotlib", "Executive PDF and chart embeds"],
            ["Environment", "Uvicorn, local browser", "Run and verify the application"],
        ],
        col_w=[1.45, 2.15, 2.67],
        font_size=11,
        cell_pad=70,
        min_row_twips=360,
        header_row_twips=320,
        cell_line=1.15,
    )
    body(
        doc,
        "Version control was used locally during development. The runtime path is a local FastAPI server. No cloud host or production database was deployed for the internship demonstration.",
        after=8,
        before=8,
    )

    page_break(doc)
    chapter(doc, "5. Description of Work Done / Project")
    subhead(doc, "5.1 Project Overview")
    body(
        doc,
        "DeliverWise is an internal decision-support web application for restaurant operations. A manager uploads a CSV, Excel, or JSON file. The backend maps column aliases, derives weekend / peak-hour / delay-status fields when possible, profiles the file, and unlocks navigation only after a successful upload in the current session. Analytics pages then show KPIs and filtered charts. If the required prediction columns are present and the trained artifacts exist, the prediction page estimates delay risk for a single order. The recommendations page lists rule-based actions with dataset evidence. The report page downloads a multi-page management PDF.",
    )
    body(
        doc,
        "The prediction module was trained and evaluated on 200,000 restaurant operation records (deliverwise_dataset_200000.csv) using an 80/20 held-out split. Logistic Regression, Random Forest, and XGBoost were compared on overall test-set Accuracy, Precision, Recall, and F1-score. XGBoost was selected for deployment in DeliverWise because it recorded the strongest overall scores on this dataset: accuracy 91.07% and F1-score 94.35%.",
    )
    caption_tbl(doc, "Table 5.1: Model Comparison on 200,000 Records (Held-Out Test Set)")
    simple_table(
        doc,
        ["Model", "Accuracy", "Precision", "Recall", "F1-Score", "Selected"],
        [
            ["Logistic Regression", "88.55%", "98.88%", "88.55%", "92.91%", "No"],
            ["Random Forest", "90.07%", "98.89%", "90.07%", "93.78%", "No"],
            ["XGBoost", "91.07%", "98.82%", "91.07%", "94.35%", "Yes"],
        ],
    )
    body(
        doc,
        "Recent studies on food-delivery time and delay modelling also report that tree ensembles such as XGBoost are strong baselines when weather, traffic, and operational features are available [7], [8], [9]. Those papers are cited as related work. They were not copied as the project implementation.",
    )

    subhead(doc, "5.2 Methodology & Approach")
    body(
        doc,
        "The implementation followed a staged build rather than a named commercial Agile contract. The sequence was: (1) define the three manager questions; (2) inventory dataset columns and aliases; (3) implement ingest and readiness checks; (4) implement analytics and filters; (5) train and compare classifiers with imbalance handling; (6) expose prediction and recommendation APIs; (7) generate the executive PDF; (8) verify the running application and record evidence for this report.",
    )
    add_picture_safe(doc, FIG / "fig_methodology.png", width=4.35)
    caption_fig(doc, "Figure 5.1 Staged methodology used to build DeliverWise.")
    body(
        doc,
        "Process-analysis ideas from the internship track—look for delay, name the contributing factor, and propose an action—are reflected in the prediction blend (model probability plus operational risk) and in the recommendation cards [6], [10], [11]. The system remains a student-built dashboard. It does not connect to a live Celonis tenant.",
    )

    subhead(doc, "5.3 Diagrams / Flowcharts")
    body(
        doc,
        "The following figures were generated from the actual DeliverWise modules. They are project diagrams, not official EduSkills artwork.",
    )
    add_picture_safe(doc, FIG / "fig_system_flow.png", width=6.3)
    caption_fig(doc, "Figure 5.2 System workflow of DeliverWise from upload to executive report.")
    add_picture_safe(doc, FIG / "fig_architecture.png", width=6.3)
    caption_fig(doc, "Figure 5.3 Layered architecture used by the DeliverWise application.")
    add_picture_safe(doc, FIG / "fig_data_pipeline.png", width=6.3)
    caption_fig(doc, "Figure 5.4 Data-processing pipeline: read, normalise, map, derive, and profile.")
    add_picture_safe(doc, FIG / "fig_ml_pipeline.png", width=6.3)
    caption_fig(doc, "Figure 5.5 Delay-prediction pipeline: preprocess, XGBoost, risk blend, and output.")

    page_break(doc)
    chapter(doc, "6. Screenshots / Code Snippets")
    body(
        doc,
        "This chapter presents the code that implements the main technical paths. The snippets are taken from the project files. Variable names and control flow are not rewritten for appearance. Screenshots of the running website are placed in Appendix 11.1.",
    )

    subhead(doc, "6.1 Code Snippets")
    body(
        doc,
        "The first snippet maps arbitrary uploaded headers onto the internal schema using a controlled alias list. This is the reason a file with columns such as branch or outlet can still drive the dashboard.",
    )
    add_code_block(doc, "backend/data.py — map_columns()", CODE_MAP)
    body(
        doc,
        "The next snippet derives weekend, peak hour, and delay status only when the source columns exist. Missing columns do not crash the upload; they only reduce later capabilities.",
    )
    add_code_block(doc, "backend/data.py — derive_features()", CODE_DERIVE)
    body(
        doc,
        "Model inference loads the persisted XGBoost artifact, transforms one input row, and blends the model probability with an operational risk score. The stored selected model is XGBoost [13], [14].",
    )
    add_code_block(doc, "backend/ml.py — predict_delay()", CODE_ML)
    body(
        doc,
        "The FastAPI route refuses prediction when the dataset is missing or when required features are unavailable (HTTP 409).",
    )
    add_code_block(doc, "backend/main.py — /api/predict", CODE_API)
    body(
        doc,
        "The frontend uses async fetch helpers and Plotly to render chart payloads returned by the API.",
    )
    add_code_block(doc, "frontend/js/app.js — apiGet() and plotPie()", CODE_FE)

    page_break(doc)
    chapter(doc, "7. Learning Outcomes")
    body(
        doc,
        "The internship combined the Business Analyst Virtual Internship with an individual Data Analytics and Prediction project. The outcomes below are limited to work that was actually completed in DeliverWise and in this report. They are technical and documentary outcomes. They are not claimed as office-team or industry-mentor experience.",
    )

    subhead(doc, "7.1 Data Handling and Analytics")
    bullet(doc, "Built a multi-format upload path (CSV, XLSX, JSON) with dataset profiling after a successful load.")
    bullet(doc, "Implemented controlled column-alias mapping so files with headers such as branch or outlet still drive the dashboard.")
    bullet(doc, "Derived weekend, peak-hour, and delay-status fields only when the source columns existed, without crashing on missing fields.")
    bullet(doc, "Computed KPIs (orders, revenue, delivery time, delay rate) and filter options from the active dataset.")
    bullet(doc, "Rendered Plotly charts for order source, weekly revenue, delays, peak hours, weather/traffic impact, and branch comparison.")

    subhead(doc, "7.2 Delay Prediction")
    bullet(doc, "Compared Logistic Regression, Random Forest, and XGBoost on 200,000 restaurant operation records with an 80/20 held-out split.")
    bullet(doc, "Selected XGBoost for deployment after reading overall Accuracy, Precision, Recall, and F1-score from the test set (F1-score 94.35%).")
    bullet(doc, "Persisted the preprocessor and model with joblib and loaded them for a single-order prediction request.")
    bullet(doc, "Blended model probability with an operational risk score and returned a delay band, contributing factors, and a recommended action.")
    bullet(doc, "Gated the prediction API when the uploaded file lacked required features (HTTP 409) instead of returning a silent wrong score.")

    subhead(doc, "7.3 Application, Recommendations, and Reporting")
    bullet(doc, "Served the frontend from FastAPI and unlocked Analytics, Prediction, Recommendations, and Report only after a successful upload in the current session.")
    bullet(doc, "Built HTML/CSS/JavaScript pages for home, analytics, prediction, recommendations, and PDF download.")
    bullet(doc, "Wrote rule-based recommendation cards that cite dataset evidence (traffic delay, rain, peak staffing, branch gap, and related rules).")
    bullet(doc, "Generated a multi-page executive PDF with ReportLab, including KPIs, charts, bottlenecks, recommendations, and an action plan.")
    bullet(doc, "Verified the local Uvicorn path end to end: upload a file, open each module, and download the PDF.")

    subhead(doc, "7.4 Business Analysis Framing")
    bullet(doc, "Mapped the internship process-analysis idea—find delay, name the factor, propose an action—onto analytics, prediction, and recommendations.")
    bullet(doc, "Kept the official internship title as Business Analyst Virtual Internship while placing the technical work in Data Analytics and Prediction.")
    bullet(doc, "Avoided claims that DeliverWise is a Celonis product, a live process-mining tenant, or a food-ordering application.")

    subhead(doc, "7.5 Documentation")
    bullet(doc, "Prepared Review presentations from the running application.")
    bullet(doc, "Wrote this CM451 report from the actual code, metrics, screenshots, dataset preview, certificate, and offer letter.")
    bullet(doc, "Recorded website screenshots and the 200,000-row dataset preview in the appendix so a reviewer can match the write-up to the system.")
    body(
        doc,
        "A limitation is part of the learning: the programme was virtual and had no assigned industry mentor. Design choices, debugging, and validation were self-managed. That is stated here so the outcomes are not read as enterprise teamwork experience.",
    )

    page_break(doc)
    chapter(doc, "8. Industry Relevance")
    body(
        doc,
        "Food-delivery and multi-channel restaurant operations generate high-volume event data. Recent studies from 2023–2025 show that ensemble models, including XGBoost, are widely tested for delivery-time or delay-related prediction when distance, traffic, weather, and operational load are available [7], [8], [9]. DeliverWise uses the same problem family: estimate delay risk and explain the main drivers.",
    )
    body(
        doc,
        "The internship track is hosted with Celonis process-intelligence content. Process mining literature and industry practice treat delay as a process-performance question, not only as a single machine-learning score [6], [11], [12]. DeliverWise keeps that structure: observed delay (analytics), predicted delay (model), and recommended action (rules plus PDF). It does not claim to be a Celonis product or a production process-mining deployment.",
    )
    body(
        doc,
        "Coursework in CSE (AI & ML)—supervised classification, preprocessing, evaluation metrics, and basic web systems—was applied directly. The report therefore connects the official Business Analyst internship title to a technical domain that the department treats as eligible: Data Analytics and Prediction.",
    )

    page_break(doc)
    chapter(doc, "9. Conclusion")
    body(
        doc,
        "The Business Analyst Virtual Internship at Eduskills Foundation was completed in virtual mode from 02 April 2026 to 04 June 2026. The project submitted for the internship and for CM451 is DeliverWise – AI-Powered Restaurant Analytics & Delivery Prediction Platform.",
    )
    body(
        doc,
        "DeliverWise provides descriptive analytics, an XGBoost-based delay-risk estimate, rule-based recommendations, and an automated executive PDF. The implementation is individual. No industry mentor name is included because none was assigned.",
    )
    body(
        doc,
        "Future work that would stay within the same project, if continued later, includes a larger real restaurant log, threshold calibration for the rare-delay class, and optional live connector work. Those items were not claimed as finished in this internship.",
    )

    page_break(doc)
    chapter(doc, "10. References")
    refs = [
        "[1]  “EduSkills Foundation,” EduSkills Foundation, 2026. [Online]. Available: https://eduskillsfoundation.org/",
        "[2]  “About,” EduSkills Foundation, 2026. [Online]. Available: https://eduskillsfoundation.org/index.php/about/",
        "[3]  “AICTE–EduSkills Internship,” EduSkills Foundation, 2026. [Online]. Available: https://eduskillsfoundation.org/internshipreg/",
        "[4]  “CELONIS BUSINESS ANALYST VIRTUAL INTERNSHIP,” AICTE Internship Portal, 2026. [Online]. Available: https://internship.aicte-india.org/",
        "[5]  “EduSkills Foundation,” LinkedIn, 2026. [Online]. Available: https://www.linkedin.com/company/eduskillsfoundation",
        "[6]  “Frequently Asked Questions,” Celonis, 2026. [Online]. Available: https://www.celonis.com/faqs",
        "[7]  S. Gore, P. K. Mishra, and S. Gore, “Improvisation of Food Delivery Business by Leveraging Ensemble Learning with Various Algorithms,” in Proc. ICSSAS, 2023, pp. 221–229, doi: 10.1109/ICSSAS57918.2023.10331669.",
        "[8]  V. Kumar and A. Mishra, “Efficient Food Delivery Management: Predicting Delivery Times for Improved Customer Experience,” in Proc. 2nd Int. Conf. AIMLA, 2024, doi: 10.1109/AIMLA59606.2024.10531429.",
        "[9]  A. Garg, M. Ayaan, S. Parekh, and V. Udandarao, “Food Delivery Time Prediction in Indian Cities Using Machine Learning Models,” arXiv:2503.15177, 2025.",
        "[10] E. Yalcinkaya and O. A. Hiziroglu, “A Comparative Analysis of Machine Learning Models for Time Prediction in Food Delivery Operations,” Advances in Artificial Intelligence and Applications, vol. 2, no. 1, pp. 34–45, 2024.",
        "[11] “Designing Work for Online-Offline Service Integration through Process Mining: A Case of Food and Beverage Business in Bangkok Metropolitan Area,” KKBS Journal of Business Administration and Accountancy, 2024.",
        "[12] “Point of Sale Fraud Detection Methods via Machine Learning,” in Proc. INISTA, 2023.",
        "[13] “XGBoost Documentation,” 2024. [Online]. Available: https://xgboost.readthedocs.io/",
        "[14] “scikit-learn User Guide,” 2024. [Online]. Available: https://scikit-learn.org/stable/",
        "[15] “FastAPI Documentation,” 2024. [Online]. Available: https://fastapi.tiangolo.com/",
        "[16] “Plotly.js Documentation,” 2024. [Online]. Available: https://plotly.com/javascript/",
        "[17] “pandas Documentation,” 2024. [Online]. Available: https://pandas.pydata.org/docs/",
    ]
    for item in refs:
        p = doc.add_paragraph()
        set_para(p, WD_ALIGN_PARAGRAPH.JUSTIFY, after=6, line=1.15)
        pf = p.paragraph_format
        pf.left_indent = Inches(0.35)
        pf.first_line_indent = Inches(-0.35)
        add_run(p, item, size=11)

    page_break(doc)
    chapter(doc, "11. Appendices")
    subhead(doc, "11.1 Additional Screenshots")
    body(
        doc,
        "The following figures are screenshots of the DeliverWise website captured from the running application.",
    )
    website_shots = [
        ("01_home_hero.png", "Figure A.1 Home page of DeliverWise."),
        ("02_upload_zone.png", "Figure A.2 Upload drop-zone before a file is selected."),
        ("03_upload_success.png", "Figure A.3 Successful dataset upload and readiness confirmation."),
        ("04_analytics.png", "Figure A.4 Analytics dashboard with KPIs and Plotly charts."),
        ("05_predict.png", "Figure A.5 Delay-risk prediction page."),
        ("06_recommend.png", "Figure A.6 Operational recommendations with dataset evidence."),
        ("07_report.png", "Figure A.7 Report page used to download the executive PDF."),
    ]
    for fname, cap in website_shots:
        path = SHOTS / fname
        if path.exists():
            add_picture_safe(doc, path, width=6.2)
            caption_fig(doc, cap)

    subhead(doc, "11.2 Datasets / Reports")
    body(
        doc,
        "The evaluation and demonstration used deliverwise_dataset_200000.csv, containing 200,000 restaurant operation records with order, branch, channel, distance, weather, traffic, staffing, and delivery-time fields. A manager may replace it with another CSV, XLSX, or JSON file that maps to the same aliases. No confidential restaurant client database was used.",
    )
    ds_preview = FIG / "dataset_200000_preview.png"
    if ds_preview.exists():
        add_picture_safe(doc, ds_preview, width=6.3)
        caption_fig(doc, "Figure A.8 Preview of deliverwise_dataset_200000.csv (200,000 rows, 29 columns).")

    subhead(doc, "11.3 Supporting Material")
    body(
        doc,
        "The AICTE–EduSkills internship offer letter is reproduced below. Additional supporting files live in the DeliverWise project directory: backend source, frontend pages, models/best_model.joblib, models/preprocessor.joblib, models/metrics.json, and the Review 2 presentation. Work-log or attendance sheets were not issued for this virtual internship and are therefore not attached.",
    )
    for i, cap in (
        (1, "Figure A.9 Internship offer letter (page 1)."),
        (2, "Figure A.10 Internship offer letter (page 2)."),
    ):
        path = FIG / f"offer_letter_page_{i}.png"
        if path.exists():
            add_picture_safe(doc, path, width=6.2)
            caption_fig(doc, cap)

    for target in (
        OUT,
        ROOT / "v3_HarshaPriya_Industrial_Internship_Report.docx",
        ROOT / "v1_HarshaPriya_Industrial_Internship_Report_copy.docx",
    ):
        try:
            doc.save(target)
            print("SAVED", target)
            break
        except PermissionError:
            continue


if __name__ == "__main__":
    build()
