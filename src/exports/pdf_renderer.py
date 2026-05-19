from __future__ import annotations

from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


def _register_cjk_font() -> str:
    candidates = [
        ("MicrosoftYaHei", "C:/Windows/Fonts/msyh.ttc"),
        ("SimSun", "C:/Windows/Fonts/simsun.ttc"),
        ("NotoSansCJK", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
        ("NotoSansCJK", "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.otf"),
        ("WenQuanYi", "/usr/share/fonts/truetype/wqy/wqy-microhei.ttc"),
        ("WenQuanYi", "/usr/share/fonts/truetype/wqy/wqy-microhei.ttf"),
    ]
    for font_name, font_path in candidates:
        path = Path(font_path)
        if path.exists():
            try:
                pdfmetrics.registerFont(TTFont(font_name, str(path)))
                return font_name
            except Exception:
                continue
    return "Helvetica"


def render_markdown_to_pdf(markdown_text: str, pdf_path: Path) -> None:
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    styles = getSampleStyleSheet()
    font_name = _register_cjk_font()
    for style_name in ("BodyText", "Title", "Heading2", "Heading3"):
        styles[style_name].fontName = font_name
    story = []

    for raw_line in markdown_text.splitlines():
        line = raw_line.strip()
        if not line:
            story.append(Spacer(1, 8))
            continue
        escaped = line.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
        style = styles["BodyText"]
        if line.startswith("# "):
            escaped = escaped[2:]
            style = styles["Title"]
        elif line.startswith("## "):
            escaped = escaped[3:]
            style = styles["Heading2"]
        elif line.startswith("### "):
            escaped = escaped[4:]
            style = styles["Heading3"]
        story.append(Paragraph(escaped, style))
        story.append(Spacer(1, 6))

    doc = SimpleDocTemplate(str(pdf_path), pagesize=A4)
    doc.build(story)
