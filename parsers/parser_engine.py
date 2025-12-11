import pdfplumber
import json
import io
from pathlib import Path

# Relative imports inside package
from .parser_sunviet import parse_sunviet
from .parser_generic import parse_generic

MODULE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = MODULE_DIR / "templates.json"

with TEMPLATE_PATH.open("r", encoding="utf-8") as f:
    TEMPLATE_CFG = json.load(f)

PARSERS = {
    "sunviet": parse_sunviet,
    "generic": parse_generic,
}


def detect_template(text: str) -> str:
    """Detect which template to use based on keywords in text."""
    text_upper = text.upper()

    for template_name, template_data in TEMPLATE_CFG.items():
        for keyword in template_data.get("keywords", []):
            if keyword.upper() in text_upper:
                return template_name

    return "generic"


def parse_invoice_auto(pdf_bytes: bytes) -> dict:
    """Auto-detect invoice template and parse accordingly."""
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        first_page = pdf.pages[0]
        text = first_page.extract_text() or ""

    template = detect_template(text)
    parser = PARSERS.get(template, parse_generic)

    print(f"🔍 Using template: {template}")
    data = parser(pdf_bytes)
    data.setdefault("metadata", {})["template"] = template
    return data
