"""Convert report/technical_report.md into a print-ready academic PDF via Edge headless."""

from __future__ import annotations

from pathlib import Path
import re
import subprocess
import tempfile

import markdown

PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_MD = PROJECT_ROOT / "report" / "technical_report.md"
REPORT_PDF = PROJECT_ROOT / "report" / "Technical_Report_Gas_Sensor_Array_Drift.pdf"
EDGE_PATH = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def _latex_to_html(expr: str) -> str:
    """Convert simple LaTeX math expressions to clean offline HTML/Unicode."""
    s = expr.strip()

    # Common named symbols & operators
    replacements = [
        (r"\\mathcal\{L\}", "L"),
        (r"\\mathbb\{R\}", "ℝ"),
        (r"\\neq", "≠"),
        (r"\\leq", "≤"),
        (r"\\geq", "≥"),
        (r"\\times", "×"),
        (r"\\rightarrow", "→"),
        (r"\\to", "→"),
        (r"\\in", "∈"),
        (r"\\dots", "…"),
        (r"\\sum_\{c=1\}\^\{6\}", "∑<sub>c=1..6</sub>"),
        (r"\\exp", "exp"),
        (r"\\log", "log"),
        (r"\\max", "max"),
        (r"\\!", ""),
        (r"\\left\(", "("),
        (r"\\right\)", ")"),
        (r"\\quad", "&nbsp;&nbsp;"),
        (r"\\_", "&#95;"),
    ]
    for pat, rep in replacements:
        s = re.sub(pat, rep, s)

    # \text{...}, \mathbf{...}, \frac{a}{b}
    s = re.sub(r"\\text\{([^}]*)\}", r"<span>\1</span>", s)
    s = re.sub(r"\\mathbf\{([^}]*)\}", r"<b>\1</b>", s)
    s = re.sub(r"\\frac\{([^}]*)\}\{([^}]*)\}", r"(\1) / (\2)", s)

    # Braces in set notation \{ ... \}
    s = s.replace(r"\{", "{").replace(r"\}", "}")

    # Superscripts and subscripts: ^{...} / _{...} and single-char ^x / _x
    s = re.sub(r"\^\{([^}]*)\}", r"<sup>\1</sup>", s)
    s = re.sub(r"_\{([^}]*)\}", r"<sub>\1</sub>", s)
    s = re.sub(r"\^([A-Za-z0-9])", r"<sup>\1</sup>", s)
    s = re.sub(r"_([A-Za-z0-9])", r"<sub>\1</sub>", s)
    return s


def convert_math(md_text: str) -> str:
    """Replace display $$...$$ and inline $...$ blocks with clean HTML math."""
    md_text = re.sub(
        r"\$\$(.+?)\$\$",
        lambda m: f'<div class="math-block">{_latex_to_html(m.group(1))}</div>',
        md_text,
        flags=re.DOTALL,
    )
    md_text = re.sub(
        r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)",
        lambda m: f'<span class="math-inline">{_latex_to_html(m.group(1))}</span>',
        md_text,
    )
    return md_text


def build_pdf() -> Path:
    if not EDGE_PATH.exists():
        raise FileNotFoundError(f"Microsoft Edge not found at {EDGE_PATH}")

    raw_md = REPORT_MD.read_text(encoding="utf-8")
    processed_md = convert_math(raw_md)
    body_html = markdown.markdown(processed_md, extensions=["tables", "fenced_code"])

    # Rewrite relative ../figures/*.png paths to file:/// URIs and wrap in <figure>
    def _rewrite_img(match: re.Match[str]) -> str:
        alt = match.group(1)
        src = match.group(2)
        resolved = (REPORT_MD.parent / src).resolve()
        uri = resolved.as_uri()
        return (
            f'<figure>'
            f'<img src="{uri}" alt="{alt}" />'
            f'<figcaption>{alt}</figcaption>'
            f'</figure>'
        )

    body_html = re.sub(
        r'<p><img alt="([^"]*)" src="([^"]*)"\s*/?></p>',
        _rewrite_img,
        body_html,
    )
    body_html = re.sub(
        r'<img alt="([^"]*)" src="([^"]*)"\s*/?>',
        _rewrite_img,
        body_html,
    )

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<title>Technical Report — Project 2.6: Gas Sensor Array Drift</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 18mm 20mm 18mm;
  }}
  body {{
    font-family: "Segoe UI", Arial, sans-serif;
    font-size: 10.2pt;
    line-height: 1.52;
    color: #1F2937;
    max-width: 100%;
    margin: 0;
  }}
  h1 {{
    font-size: 18pt;
    color: #1E3A5F;
    margin: 0 0 6pt 0;
    line-height: 1.25;
    border-bottom: 2px solid #1E3A5F;
    padding-bottom: 8pt;
  }}
  h2 {{
    font-size: 13pt;
    color: #1E3A5F;
    margin-top: 18pt;
    margin-bottom: 6pt;
    border-bottom: 1px solid #E5E7EB;
    padding-bottom: 3pt;
    break-after: avoid;
  }}
  h3 {{
    font-size: 11pt;
    color: #1F2937;
    margin-top: 12pt;
    margin-bottom: 4pt;
    break-after: avoid;
  }}
  p {{
    margin: 0 0 8pt 0;
    text-align: justify;
  }}
  blockquote {{
    margin: 8pt 0 12pt 0;
    padding: 8pt 12pt;
    background: #F5F5F4;
    border-left: 3px solid #1E3A5F;
    font-size: 9.5pt;
    color: #374151;
  }}
  blockquote p {{
    margin: 0;
    text-align: left;
  }}
  ul, ol {{
    margin: 4pt 0 10pt 0;
    padding-left: 18pt;
  }}
  li {{
    margin-bottom: 3pt;
  }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    font-size: 9pt;
    background: #F3F4F6;
    padding: 1pt 3pt;
    border-radius: 2pt;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    margin: 10pt 0 14pt 0;
    font-size: 9pt;
    break-inside: avoid;
  }}
  th {{
    background: #1E3A5F;
    color: #FFFFFF;
    font-weight: 600;
    text-align: left;
    padding: 6pt 7pt;
    border: 1px solid #1E3A5F;
  }}
  td {{
    padding: 5pt 7pt;
    border: 1px solid #D1D5DB;
  }}
  tr:nth-child(even) td {{
    background: #F9FAFB;
  }}
  figure {{
    margin: 12pt 0 14pt 0;
    text-align: center;
    break-inside: avoid;
  }}
  figure img {{
    max-width: 96%;
    max-height: 230pt;
    height: auto;
    display: block;
    margin: 0 auto 4pt auto;
  }}
  figcaption {{
    font-size: 8.8pt;
    font-style: italic;
    color: #4B5563;
  }}
  .math-block {{
    text-align: center;
    font-family: Cambria, "Times New Roman", serif;
    font-style: italic;
    font-size: 10.5pt;
    margin: 8pt 0 10pt 0;
    padding: 4pt 0;
  }}
  .math-inline {{
    font-family: Cambria, "Times New Roman", serif;
    font-style: italic;
  }}
  hr {{
    border: none;
    border-top: 1px solid #E5E7EB;
    margin: 12pt 0;
  }}
  a {{
    color: #1E3A5F;
    text-decoration: none;
  }}
</style>
</head>
<body>
{body_html}
</body>
</html>
"""

    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".html", encoding="utf-8", delete=False
    ) as tmp:
        tmp.write(html_doc)
        tmp_html = Path(tmp.name)

    try:
        cmd = [
            str(EDGE_PATH),
            "--headless",
            "--disable-gpu",
            "--no-pdf-header-footer",
            f"--print-to-pdf={REPORT_PDF}",
            tmp_html.as_uri(),
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    finally:
        tmp_html.unlink(missing_ok=True)

    print(f"Saved PDF report to: {REPORT_PDF} ({REPORT_PDF.stat().st_size:,} bytes)")
    return REPORT_PDF


if __name__ == "__main__":
    build_pdf()
