"""Render docs/research_paper.md to a typeset PDF.

Run:  python scripts/build_paper_pdf.py

Strips the markdown front matter (the cover carries it), then hands the
body to pandoc + XeLaTeX with the report styling in scripts/pdf/.
"""
from __future__ import annotations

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
        if line.startswith("#### "):
            out.append(line[1:])
        elif line.startswith("### "):
            out.append(line[1:])
        elif line.startswith("## "):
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


def main() -> int:
    if not SOURCE.exists():
        print(f"missing {SOURCE}", file=sys.stderr)
        return 1
    for tool in ("pandoc", "xelatex"):
        if shutil.which(tool) is None:
            print(f"{tool} is required but not on PATH", file=sys.stderr)
            return 1

    body = promote_headings(drop_rules(strip_front_matter(SOURCE.read_text())))
    with tempfile.TemporaryDirectory() as tmp:
        body_path = Path(tmp) / "paper.md"
        body_path.write_text(body)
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


if __name__ == "__main__":
    raise SystemExit(main())
