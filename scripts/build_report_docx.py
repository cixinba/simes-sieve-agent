#!/usr/bin/env python3
"""Build a formatted Chinese DOCX from docs/report.md.

This is a small, deliberately dependency-light Markdown -> DOCX converter for
the project report.  It handles the subset of Markdown used in report.md:
headings, paragraphs, quotes, bullets, fenced code, pipe tables, images,
bold/inline code and LaTeX-like inline/display math (rendered as readable
Unicode/linear text, not as editable Word equations).
"""
from __future__ import annotations

import re
from pathlib import Path

from pylatexenc.latex2text import LatexNodes2Text
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
MD = ROOT / "docs" / "report.md"
OUT = ROOT / "docs" / "SIEVE_作业报告_2350911张乐琦.docx"


def latex_to_text(s: str) -> str:
    """Turn the report's LaTeX subset into readable Unicode/linear text."""
    s = s.replace("\n", " ")
    # pylatexenc has no text rendering for \Pr in its default command table.
    s = s.replace(r"\Pr", r"\mathrm{Pr}")
    conv = LatexNodes2Text(math_mode="text")
    out = conv.latex_to_text(s)
    # Breathing room around the most common relations makes linear formulas
    # much easier to read in Word.
    for a, b in [("=", " = "), ("≤", " ≤ "), ("≥", " ≥ "), ("≈", " ≈ "),
                 ("∼", " ∼ "), ("→", " → "), ("∈", " ∈ "), ("×", " × "),
                 ("∪", " ∪ "), ("∩", " ∩ "), ("⇔", " ⇔ ")]:
        out = out.replace(a, b)
    out = re.sub(r"[ \t]+", " ", out).strip()
    return out


def add_runs(par, text: str, bold_default=False):
    r"""Add text with **bold**, `code` and inline \(math\) handled."""
    # Convert inline math first.
    text = re.sub(r"\\\((.*?)\\\)", lambda m: latex_to_text(m.group(1)), text)
    text = re.sub(r"\$([^$]+)\$", lambda m: latex_to_text(m.group(1)), text)
    # Links: [label](target)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", lambda m: f"{m.group(1)}（{m.group(2)}）", text)
    # Split on ** and backticks, alternately.
    text = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"\1", text)
    parts = re.split(r"(\*\*.*?\*\*|`[^`]+`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) >= 4:
            run = par.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`") and len(part) >= 2:
            run = par.add_run(part[1:-1])
            run.font.name = "Consolas"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Consolas")
            run.font.size = Pt(9)
        else:
            run = par.add_run(part)
            if bold_default:
                run.bold = True
    return par


def shade(par, fill="F2F4F7"):
    pPr = par._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    pPr.append(shd)


def set_cell_bg(cell, color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), color)
    tcPr.append(shd)


def main():
    doc = Document()
    sec = doc.sections[0]
    sec.top_margin = Inches(0.75)
    sec.bottom_margin = Inches(0.7)
    sec.left_margin = Inches(0.8)
    sec.right_margin = Inches(0.8)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Microsoft YaHei"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
    normal.font.size = Pt(10.2)
    normal.paragraph_format.line_spacing = 1.18
    normal.paragraph_format.space_after = Pt(4)

    for name, size, color in [
        ("Title", 25, "14213D"),
        ("Heading 1", 15.5, "14213D"),
        ("Heading 2", 12.5, "1F5FA8"),
    ]:
        st = styles[name]
        st.font.name = "Microsoft YaHei"
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = RGBColor.from_string(color)

    # Header / footer
    header = sec.header.paragraphs[0]
    header.text = "SIEVE · 人工智能与数学课程作业 · 2026-12-23"
    header.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    for r in header.runs:
        r.font.size = Pt(8)
        r.font.color.rgb = RGBColor.from_string("777777")
    footer = sec.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("SIEVE: Simes Inequality Exploration & Verification Engine")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string("888888")

    lines = MD.read_text(encoding="utf-8").splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # Display math block \[ ... \]
        if stripped.startswith("\\["):
            buf = [stripped[2:]]
            if "\\]" in stripped[2:]:
                buf = [stripped[2:].split("\\]")[0]]
                i += 1
            else:
                i += 1
                while i < len(lines) and "\\]" not in lines[i]:
                    buf.append(lines[i].strip())
                    i += 1
                if i < len(lines):
                    buf.append(lines[i].split("\\]")[0].strip())
                    i += 1
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(latex_to_text(" ".join(buf)))
            r.font.name = "Cambria Math"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria Math")
            r.font.size = Pt(10.5)
            continue

        # Code block
        if stripped.startswith("```"):
            i += 1
            code = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1
            p = doc.add_paragraph()
            shade(p, "F2F4F7")
            r = p.add_run("\n".join(code))
            r.font.name = "Consolas"
            r._element.rPr.rFonts.set(qn("w:eastAsia"), "Microsoft YaHei")
            r.font.size = Pt(8.3)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(7)
            continue

        # Image
        m = re.match(r"!\[(.*?)\]\((.*?)\)", stripped)
        if m:
            alt, rel = m.group(1), m.group(2)
            img = (ROOT / "docs" / rel).resolve()
            if img.exists():
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.add_run().add_picture(str(img), width=Inches(6.25))
                cp = doc.add_paragraph()
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cr = cp.add_run(alt)
                cr.italic = True
                cr.font.size = Pt(8.6)
                cr.font.color.rgb = RGBColor.from_string("555555")
            i += 1
            continue

        # Table
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i].strip())
                i += 1
            rows = []
            for j, tl in enumerate(tbl_lines):
                if j == 1:
                    continue
                cells = [c.strip() for c in tl.strip("|").split("|")]
                rows.append(cells)
            ncol = max(len(r) for r in rows)
            table = doc.add_table(rows=len(rows), cols=ncol)
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            for ri, row in enumerate(rows):
                for ci in range(ncol):
                    cell = table.cell(ri, ci)
                    cell.text = ""
                    p = cell.paragraphs[0]
                    txt = row[ci] if ci < len(row) else ""
                    add_runs(p, txt, bold_default=(ri == 0))
                    for r in p.runs:
                        r.font.size = Pt(8.5)
                    if ri == 0:
                        set_cell_bg(cell, "DCE6F1")
            doc.add_paragraph()
            continue

        # Headings
        if stripped.startswith("# "):
            p = doc.add_paragraph(style="Title")
            add_runs(p, stripped[2:])
            i += 1
            continue
        if stripped.startswith("## "):
            p = doc.add_paragraph(style="Heading 1")
            add_runs(p, stripped[3:])
            # accent bottom border
            i += 1
            continue
        if stripped.startswith("### "):
            p = doc.add_paragraph(style="Heading 2")
            add_runs(p, stripped[4:])
            i += 1
            continue

        # Quote / frontmatter lines are grouped
        if stripped.startswith(">"):
            qlines = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                qlines.append(lines[i].strip()[1:].strip())
                i += 1
            p = doc.add_paragraph()
            shade(p, "EEF4FB")
            add_runs(p, " ".join(qlines))
            for r in p.runs:
                r.italic = True
                r.font.color.rgb = RGBColor.from_string("1F3A5F")
                r.font.size = Pt(9.5)
            continue

        # Bullets
        if re.match(r"^[-*] ", stripped):
            p = doc.add_paragraph(style="List Bullet")
            add_runs(p, stripped[2:])
            i += 1
            continue

        # Numbered list: keep visible numbering (more robust than Word numbering restarts)
        m = re.match(r"^(\d+)\. (.*)$", stripped)
        if m:
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.first_line_indent = Inches(-0.22)
            p.add_run(m.group(1) + ". ")
            add_runs(p, m.group(2))
            i += 1
            continue

        # Ordinary paragraph: join continuation lines until blank/special
        para = [stripped]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith(("#", ">", "- ", "![", "```", "|", "\\[", "---"))
                    or re.match(r"^\d+\. ", nxt)):
                break
            para.append(nxt)
            i += 1
        p = doc.add_paragraph()
        add_runs(p, " ".join(para))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
