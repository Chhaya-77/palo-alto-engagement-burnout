"""Render docs/research_paper.md to a typeset PDF.

Run:  python scripts/build_paper_pdf.py

Uses pandoc + XeLaTeX when both are installed; otherwise builds a clean
typeset A4 PDF with ReportLab matching the navy/teal report styling.
"""
from __future__ import annotations

import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "docs" / "research_paper.md"
OUTPUT = ROOT / "docs" / "research_paper.pdf"
PDF_DIR = ROOT / "scripts" / "pdf"


def drop_rules(text: str) -> str:
    """Remove decorative horizontal rules; section styling already divides."""
    return "\n".join(line for line in text.splitlines() if line.strip() != "---") + "\n"


def promote_headings(text: str) -> str:
    """Shift markdown headings up one level so H2 becomes a LaTeX section."""
    out = []
    for line in text.splitlines():
        if line.startswith(("#### ", "### ", "## ")):
            out.append(line[1:])
        else:
            out.append(line)
    return "\n".join(out) + "\n"


def strip_front_matter(text: str) -> str:
    """Drop the H1 title, metadata block and the rule that follows it."""
    marker = "\n---\n"
    idx = text.find(marker)
    if idx == -1:
        return text
    return text[idx + len(marker):].lstrip("\n")


def _inline_rl(text: str) -> str:
    """Convert inline markdown (**bold**, *italic*, `code`) into ReportLab markup."""
    escaped = html.escape(text)
    escaped = re.sub(
        r"`([^`]+)`",
        r'<font name="Courier" size="9" color="#0f172a">\1</font>',
        escaped,
    )
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<i>\1</i>", escaped)
    return escaped


def _formula_text(expr: str) -> str:
    """Format report formulas into clean plain math text for PDF."""
    clean = expr.strip().strip("$").strip()
    if "Engagement Index" in clean:
        return (
            "<b>Engagement Index</b> = round( ((m - 1) / 3) * 100, 6 )  "
            "<i>where m = row mean of the 4 items</i>"
        )
    if "Burnout Risk Score" in clean:
        return (
            "<b>Burnout Risk Score</b> = 50 * I(OverTime = Yes) + "
            "50 * ((4 - WorkLifeBalance) / 3)"
        )
    return html.escape(clean)


def build_with_reportlab(source_text: str) -> int:
    """Render clean cover + report body to A4 PDF via ReportLab."""
    from reportlab import rl_config
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_RIGHT

    # Write native binary FlateDecode streams (not ASCII85 text) so Git/GitHub treat the PDF as binary.
    rl_config.useA85 = 0
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
    from reportlab.lib.units import mm
    from reportlab.platypus import (
        HRFlowable,
        PageBreak,
        Paragraph,
        Preformatted,
        SimpleDocTemplate,
        Spacer,
        Table,
        TableStyle,
    )

    navy = colors.HexColor("#12263A")
    teal = colors.HexColor("#0E7490")
    ink = colors.HexColor("#1F2937")
    muted = colors.HexColor("#5B6B7C")
    hair = colors.HexColor("#CBD5E1")
    tint = colors.HexColor("#F8FAFC")

    base = getSampleStyleSheet()
    s_eyebrow = ParagraphStyle(
        "Eyebrow", parent=base["Normal"], fontName="Helvetica-Bold",
        fontSize=8.5, textColor=teal, spaceAfter=10,
    )
    s_title = ParagraphStyle(
        "CoverTitle", parent=base["Normal"], fontName="Times-Bold",
        fontSize=26, leading=31, textColor=navy, spaceAfter=10,
    )
    s_sub = ParagraphStyle(
        "CoverSub", parent=base["Normal"], fontName="Helvetica",
        fontSize=12.5, leading=17, textColor=muted, spaceAfter=18,
    )
    s_note = ParagraphStyle(
        "CoverNote", parent=base["Normal"], fontName="Helvetica",
        fontSize=8.5, leading=12, textColor=muted,
    )
    s_h2 = ParagraphStyle(
        "SectionH2", parent=base["Normal"], fontName="Helvetica-Bold",
        fontSize=13, leading=17, textColor=navy, spaceBefore=14, spaceAfter=5,
        keepWithNext=True,
    )
    s_h3 = ParagraphStyle(
        "SectionH3", parent=base["Normal"], fontName="Helvetica-Bold",
        fontSize=10.5, leading=14, textColor=teal, spaceBefore=10, spaceAfter=4,
        keepWithNext=True,
    )
    s_body = ParagraphStyle(
        "Body", parent=base["Normal"], fontName="Helvetica",
        fontSize=9.8, leading=14.2, textColor=ink, spaceAfter=6,
    )
    s_list = ParagraphStyle(
        "ListItem", parent=s_body, leftIndent=14, firstLineIndent=-10, spaceAfter=3.5,
    )
    s_formula = ParagraphStyle(
        "Formula", parent=base["Normal"], fontName="Courier",
        fontSize=9.2, leading=13, textColor=navy,
    )
    s_code = ParagraphStyle(
        "CodeBlock", parent=base["Code"], fontName="Courier",
        fontSize=7.4, leading=10.5, textColor=ink,
    )
    s_th = ParagraphStyle(
        "TableHead", parent=base["Normal"], fontName="Helvetica-Bold",
        fontSize=8.8, leading=11.5, textColor=navy,
    )
    s_th_r = ParagraphStyle("TableHeadR", parent=s_th, alignment=TA_RIGHT)
    s_td = ParagraphStyle(
        "TableCell", parent=base["Normal"], fontName="Helvetica",
        fontSize=8.8, leading=11.5, textColor=ink,
    )
    s_td_r = ParagraphStyle("TableCellR", parent=s_td, alignment=TA_RIGHT)

    doc = SimpleDocTemplate(
        str(OUTPUT),
        pagesize=A4,
        leftMargin=21 * mm,
        rightMargin=21 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm,
        pageCompression=1,
        title="Employee Engagement, Satisfaction and Burnout at Palo Alto Networks",
        author="Chhaya",
    )
    usable_w = A4[0] - 42 * mm

    story = [
        Spacer(1, 8 * mm),
        Paragraph("PEOPLE ANALYTICS  /  PROJECT REPORT", s_eyebrow),
        HRFlowable(width=36 * mm, thickness=2, color=teal, hAlign="LEFT", spaceAfter=14),
        Paragraph(
            "Employee Engagement,<br/>Satisfaction and Burnout<br/>at Palo Alto Networks",
            s_title,
        ),
        Paragraph("Methodology, Key Findings, and Dashboard Implementation", s_sub),
        Spacer(1, 72 * mm),
    ]

    meta_rows = [
        [Paragraph("<b>AUTHOR</b>", s_note), Paragraph("Chhaya", s_body)],
        [
            Paragraph("<b>DATASET</b>", s_note),
            Paragraph("Palo Alto Networks.csv (1,470 employee records, 31 fields)", s_body),
        ],
        [
            Paragraph("<b>DELIVERABLES</b>", s_note),
            Paragraph("Interactive Streamlit dashboard, verification suite, and action plan", s_body),
        ],
        [Paragraph("<b>DATE</b>", s_note), Paragraph("December 2026", s_body)],
    ]
    meta_tbl = Table(meta_rows, colWidths=[30 * mm, usable_w - 30 * mm])
    meta_tbl.setStyle(
        TableStyle(
            [
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                ("TOPPADDING", (0, 0), (-1, -1), 3),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
            ]
        )
    )
    story.extend(
        [
            meta_tbl,
            Spacer(1, 10 * mm),
            HRFlowable(width="100%", thickness=0.6, color=hair, spaceAfter=6),
            Paragraph(
                "All metrics in this report match the live Streamlit dashboard and are "
                "verified against reports/canonical_numbers.json. Comparisons describe the "
                "cross-sectional workforce extract and do not claim causation.",
                s_note,
            ),
            PageBreak(),
        ]
    )

    body_lines = strip_front_matter(source_text).splitlines()
    i = 0
    while i < len(body_lines):
        line = body_lines[i]
        stripped = line.strip()
        if not stripped or stripped == "---":
            i += 1
            continue

        if stripped.startswith("```"):
            i += 1
            code_lines = []
            while i < len(body_lines) and not body_lines[i].strip().startswith("```"):
                safe_line = (
                    body_lines[i]
                    .replace("├──", "|--")
                    .replace("└──", "`--")
                    .replace("│", "|")
                )
                code_lines.append(safe_line)
                i += 1
            i += 1
            code_box = Table([[Preformatted("\n".join(code_lines), s_code)]], colWidths=[usable_w])
            code_box.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), tint),
                        ("BOX", (0, 0), (-1, -1), 0.6, hair),
                        ("LEFTPADDING", (0, 0), (-1, -1), 8),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                        ("TOPPADDING", (0, 0), (-1, -1), 7),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                    ]
                )
            )
            story.extend([code_box, Spacer(1, 6)])
            continue

        if stripped.startswith("$$") and stripped.endswith("$$"):
            f_box = Table([[Paragraph(_formula_text(stripped), s_formula)]], colWidths=[usable_w])
            f_box.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), tint),
                        ("LINEBEFORE", (0, 0), (0, -1), 2.5, teal),
                        ("LEFTPADDING", (0, 0), (-1, -1), 10),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                        ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ]
                )
            )
            story.extend([f_box, Spacer(1, 7)])
            i += 1
            continue

        if stripped.startswith("## "):
            story.append(Paragraph(_inline_rl(stripped[3:]), s_h2))
            story.append(HRFlowable(width="100%", thickness=0.6, color=hair, spaceAfter=5))
            i += 1
            continue

        if stripped.startswith("### "):
            story.append(Paragraph(_inline_rl(stripped[4:]), s_h3))
            i += 1
            continue

        if stripped.startswith("|") and i + 1 < len(body_lines) and body_lines[i + 1].strip().startswith("|"):
            headers = [c.strip() for c in stripped.strip("|").split("|")]
            aligns_raw = [c.strip() for c in body_lines[i + 1].strip().strip("|").split("|")]
            aligns = [
                "RIGHT" if a.endswith(":") and not a.startswith(":") else "LEFT"
                for a in aligns_raw
            ]
            i += 2
            rows = [
                [
                    Paragraph(
                        _inline_rl(h),
                        s_th_r if (idx < len(aligns) and aligns[idx] == "RIGHT") else s_th,
                    )
                    for idx, h in enumerate(headers)
                ]
            ]
            while i < len(body_lines) and body_lines[i].strip().startswith("|"):
                cells = [c.strip() for c in body_lines[i].strip().strip("|").split("|")]
                rows.append(
                    [
                        Paragraph(
                            _inline_rl(c),
                            s_td_r if (idx < len(aligns) and aligns[idx] == "RIGHT") else s_td,
                        )
                        for idx, c in enumerate(cells)
                    ]
                )
                i += 1

            n_cols = len(headers)
            if n_cols == 2:
                widths = [usable_w * 0.62, usable_w * 0.38]
            else:
                widths = [usable_w / n_cols] * n_cols
            tbl = Table(rows, colWidths=widths, repeatRows=1)
            style_cmds = [
                ("BACKGROUND", (0, 0), (-1, 0), tint),
                ("LINEABOVE", (0, 0), (-1, 0), 1.0, navy),
                ("LINEBELOW", (0, 0), (-1, 0), 0.75, hair),
                ("LINEBELOW", (0, 1), (-1, -1), 0.4, colors.HexColor("#E2E8F0")),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 4.5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4.5),
            ]
            for col_idx, al in enumerate(aligns):
                if al == "RIGHT":
                    style_cmds.append(("ALIGN", (col_idx, 0), (col_idx, -1), "RIGHT"))
            tbl.setStyle(TableStyle(style_cmds))
            story.extend([tbl, Spacer(1, 8)])
            continue

        if re.match(r"^[-*]\s+", stripped):
            while i < len(body_lines) and re.match(r"^[-*]\s+", body_lines[i].strip()):
                item = re.sub(r"^[-*]\s+", "", body_lines[i].strip())
                story.append(Paragraph(f"&bull;  {_inline_rl(item)}", s_list))
                i += 1
            story.append(Spacer(1, 4))
            continue

        if re.match(r"^\d+\.\s+", stripped):
            num = 1
            while i < len(body_lines) and re.match(r"^\d+\.\s+", body_lines[i].strip()):
                item = re.sub(r"^\d+\.\s+", "", body_lines[i].strip())
                story.append(Paragraph(f"<b>{num}.</b> {_inline_rl(item)}", s_list))
                num += 1
                i += 1
            story.append(Spacer(1, 4))
            continue

        para = [stripped]
        i += 1
        while i < len(body_lines):
            nxt = body_lines[i].strip()
            if (
                not nxt
                or nxt == "---"
                or nxt.startswith(("#", "|", "```", "$$"))
                or re.match(r"^([-*]|\d+\.)\s+", nxt)
            ):
                break
            para.append(nxt)
            i += 1
        story.append(Paragraph(_inline_rl(" ".join(para)), s_body))

    def draw_chrome(canvas, doc_obj):
        page_num = canvas.getPageNumber()
        if page_num == 1:
            return
        canvas.saveState()
        canvas.setStrokeColor(hair)
        canvas.setLineWidth(0.4)
        canvas.line(21 * mm, A4[1] - 15 * mm, A4[0] - 21 * mm, A4[1] - 15 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(muted)
        canvas.drawString(21 * mm, A4[1] - 13 * mm, "Palo Alto Networks  ·  Engagement & Burnout")
        canvas.drawRightString(A4[0] - 21 * mm, A4[1] - 13 * mm, "People Analytics")
        canvas.drawCentredString(A4[0] / 2.0, 12 * mm, f"Page {page_num}")
        canvas.restoreState()

    doc.build(story, onFirstPage=draw_chrome, onLaterPages=draw_chrome)
    print(f"wrote {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size / 1024:.0f} KB)")
    return 0


def main() -> int:
    if not SOURCE.exists():
        print(f"missing {SOURCE}", file=sys.stderr)
        return 1

    source_text = SOURCE.read_text(encoding="utf-8")
    if shutil.which("pandoc") and shutil.which("xelatex"):
        body = promote_headings(drop_rules(strip_front_matter(source_text)))
        with tempfile.TemporaryDirectory() as tmp:
            body_path = Path(tmp) / "paper.md"
            body_path.write_text(body, encoding="utf-8")
            cmd = [
                "pandoc",
                str(body_path),
                "--from", "markdown+tex_math_dollars",
                "--to", "pdf",
                "--pdf-engine", "xelatex",
                "--toc",
                "--toc-depth", "2",
                "--highlight-style", "tango",
                "--template", str(PDF_DIR / "template.tex"),
                "-V", "mainfont=P052",
                "-V", "sansfont=Carlito",
                "-V", "monofont=DejaVu Sans Mono",
                "-V", "mathfont=Latin Modern Math",
                "-V", "colorlinks=true",
                "-H", str(PDF_DIR / "preamble.tex"),
                "--include-before-body", str(PDF_DIR / "cover.tex"),
                "--resource-path", str(ROOT),
                "-o", str(OUTPUT),
            ]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode != 0:
                print(result.stdout)
                print(result.stderr, file=sys.stderr)
                return result.returncode
            if result.stderr.strip():
                print(result.stderr, file=sys.stderr)
        print(f"wrote {OUTPUT.relative_to(ROOT)} ({OUTPUT.stat().st_size / 1024:.0f} KB)")
        return 0

    return build_with_reportlab(source_text)


if __name__ == "__main__":
    raise SystemExit(main())
