"""Step 6: Create a clean PowerPoint presentation summarizing Project 2 findings.

Output:
- reports/Medicaid_Pharma_Market_Presentation.pptx
"""

from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.util import Inches, Pt


PROJECT_ROOT = Path(__file__).resolve().parent.parent
VIZ_DIR = PROJECT_ROOT / "visualizations"
REPORTS_DIR = PROJECT_ROOT / "reports"

NAVY = RGBColor(0x1F, 0x3B, 0x5C)
SLATE = RGBColor(0x47, 0x55, 0x69)
TEAL = RGBColor(0x2A, 0x9D, 0x8F)
DARK = RGBColor(0x1E, 0x29, 0x3B)


def add_title_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    bg = slide.background.fill
    bg.solid()
    bg.fore_color.rgb = NAVY

    tb = slide.shapes.add_textbox(Inches(0.8), Inches(2.0), Inches(11.7), Inches(1.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Pharma Brand Performance and Competitive Market Analytics"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    p2 = tf.add_paragraph()
    p2.text = "CMS Medicaid Spending by Drug (2020 to 2024)"
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)
    p2.space_before = Pt(14)

    tb2 = slide.shapes.add_textbox(Inches(0.8), Inches(5.3), Inches(11.5), Inches(1.0))
    tf2 = tb2.text_frame
    p3 = tf2.paragraphs[0]
    p3.text = "Tools: Python, DuckDB, SQLite, SQL, Excel, Power BI  |  Data: Official June 2026 CMS Release (pre-rebate amounts)"
    p3.font.size = Pt(13)
    p3.font.color.rgb = RGBColor(0x94, 0xA3, 0xB8)


def add_header(slide, title: str, subtitle: str) -> None:
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.32), Inches(12.1), Inches(0.85))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(23)
    p.font.bold = True
    p.font.color.rgb = NAVY

    p2 = tf.add_paragraph()
    p2.text = subtitle
    p2.font.size = Pt(12)
    p2.font.color.rgb = SLATE
    p2.space_before = Pt(3)


def add_kpi_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide,
        "Project Scope and Key 2024 Numbers",
        "All spending values are pre-rebate Medicaid reimbursement amounts from Overall summary rows (no double counting).",
    )

    kpis = [
        ("$111.28B", "2024 Total Spend", "Down 0.92% from 2023 ($112.31B)"),
        ("745.6M", "2024 Total Claims", "Avg $149.25 per claim"),
        ("90.19%", "Branded Spend Share", "33.0% of total claims"),
        ("82.65%", "Single-Source Share", "3,237 drugs with 1 manufacturer"),
        ("39.23%", "Top 10 Mftrs Share", "Out of 983 manufacturers"),
        ("1,738", "2024 Outlier Drugs", "36.41% of active drugs ($9.08B)"),
    ]

    for i, (val, label, note) in enumerate(kpis):
        col = i % 3
        row = i // 3
        left = Inches(0.75 + col * 4.05)
        top = Inches(1.65 + row * 2.25)

        shape = slide.shapes.add_shape(1, left, top, Inches(3.65), Inches(1.85))
        shape.fill.solid()
        shape.fill.fore_color.rgb = RGBColor(0xF8, 0xFA, 0xFC)
        shape.line.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

        tf = shape.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = val
        p1.font.size = Pt(30)
        p1.font.bold = True
        p1.font.color.rgb = TEAL if i in (0, 2, 3) else NAVY

        p2 = tf.add_paragraph()
        p2.text = label
        p2.font.size = Pt(14)
        p2.font.bold = True
        p2.font.color.rgb = DARK
        p2.space_before = Pt(4)

        p3 = tf.add_paragraph()
        p3.text = note
        p3.font.size = Pt(11)
        p3.font.color.rgb = SLATE
        p3.space_before = Pt(2)

    tb = slide.shapes.add_textbox(Inches(0.75), Inches(6.35), Inches(11.8), Inches(0.7))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    p.text = "Dataset: 18,511 raw rows (4,774 Overall rows, 13,737 manufacturer rows). Yearly totals match with $0.00 difference in every year (2020 to 2024)."
    p.font.size = Pt(11)
    p.font.color.rgb = SLATE


def add_chart_slide(prs: Presentation, title: str, subtitle: str, image_name: str, takeaway: str) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(slide, title, subtitle)

    img_path = VIZ_DIR / image_name
    slide.shapes.add_picture(str(img_path), Inches(0.55), Inches(1.25), width=Inches(12.2))

    tb = slide.shapes.add_textbox(Inches(0.6), Inches(6.65), Inches(12.1), Inches(0.6))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = takeaway
    p.font.size = Pt(11.5)
    p.font.color.rgb = DARK


def add_notes_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_header(
        slide,
        "Data Notes, Limitations, and Files Included",
        "Key checks kept transparent so anyone reviewing this project can verify every number.",
    )

    bullets = [
        "Pre-rebate amounts: CMS Medicaid spending shows amounts reimbursed before Medicaid Drug Rebate Program rebates.",
        "No beneficiary counts: CMS does not publish patient counts in this file, so cost metrics are per claim and per dosage unit.",
        "Product type rule: Drugs are labeled Generic / Unbranded when cleaned brand name matches generic name; otherwise Branded.",
        "Data cleaning: Trailing * markers were stripped into clean columns while raw CMS names were preserved.",
        "Zero double counting: Overall roll-up rows (4,774) are kept separate from manufacturer rows (13,737).",
        "Deliverables: DuckDB and SQLite databases, 12 SQL outputs, 5 charts (PNG), 11-tab Excel workbook, and Power BI DAX notes.",
    ]

    tb = slide.shapes.add_textbox(Inches(0.8), Inches(1.55), Inches(11.7), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    for idx, line in enumerate(bullets):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.text = f"- {line}"
        p.font.size = Pt(15)
        p.font.color.rgb = DARK
        p.space_after = Pt(14)


def main() -> int:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    add_title_slide(prs)
    add_kpi_slide(prs)
    add_chart_slide(
        prs,
        "Yearly Medicaid Drug Spending and Claims Trend",
        "Pre-rebate spend grew from $76.42B in 2020 to $112.31B in 2023, then dipped slightly to $111.28B in 2024.",
        "01_yearly_spend_and_claims_2020_2024.png",
        "Takeaway: Claims fell 4.61% in 2024, but average spend per claim kept rising from $113.63 (2020) to $149.25 (2024).",
    )
    add_chart_slide(
        prs,
        "Branded vs. Generic Share and Manufacturer Competition",
        "2024 spending mix across product types and number of competing manufacturers.",
        "02_brand_vs_generic_and_competition_2024.png",
        "Takeaway: Single-source drugs drive 82.65% of spending at $963.88/claim, vs. $20.87/claim for 11+ manufacturer drugs.",
    )
    add_chart_slide(
        prs,
        "Top 15 Medicaid Drugs in 2024 (Compared to 2020)",
        "Leading drugs ranked by 2024 pre-rebate Medicaid reimbursement.",
        "03_top_15_brands_2024.png",
        "Takeaway: Humira(Cf) Pen ($3.45B), Ozempic ($3.41B), and Biktarvy ($3.22B) lead all drugs in 2024 Medicaid spending.",
    )
    add_chart_slide(
        prs,
        "Top 15 Pharmaceutical Manufacturers in 2024",
        "Combined pre-rebate spend and share across all active products per manufacturer (983 total manufacturers).",
        "04_top_15_manufacturers_2024.png",
        "Takeaway: AbbVie US LLC ($7.61B, 6.8%), Novo Nordisk ($6.30B, 5.7%), and Eli Lilly ($5.68B, 5.1%) hold the top three spots.",
    )
    add_chart_slide(
        prs,
        "Biggest Dollar Gainers and Decliners (2020 to 2024)",
        "Shifts among drugs with $100M+ Medicaid spending in 2020 or 2024.",
        "05_growth_vs_decline_2020_2024.png",
        "Takeaway: Ozempic (+$3.14B) and Jardiance (+$1.78B) led growth, while Latuda (-$1.47B) and Flovent HFA (-$0.69B) dropped sharpest.",
    )
    add_notes_slide(prs)

    out_path = REPORTS_DIR / "Medicaid_Pharma_Market_Presentation.pptx"
    prs.save(str(out_path))
    print(f"Created presentation: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
