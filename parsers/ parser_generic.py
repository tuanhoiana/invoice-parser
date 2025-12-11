import pdfplumber
import io
import re
from datetime import datetime


def extract_invoice_fields(text: str) -> dict:
    fields = {
        "invoice_number": None,
        "invoice_date": None,
        "total_amount": None,
    }

    # Very generic patterns – used only for fallback
    number_patterns = [
        r'(?:Invoice|Bill|Hóa đơn|Số)[#\s:]*([A-Z0-9\-]+)',
        r'(?:No\.?)\s*[:\s]*([A-Z0-9\-]+)',
    ]
    for p in number_patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            fields["invoice_number"] = m.group(1).strip()
            break

    date_patterns = [
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
    ]
    for p in date_patterns:
        m = re.search(p, text)
        if m:
            fields["invoice_date"] = m.group(1)
            break

    amount_patterns = [
        r'(?:Total|Tổng cộng)[^\d]*([\d\.,]+)',
    ]
    for p in amount_patterns:
        m = re.search(p, text, re.IGNORECASE)
        if m:
            raw = re.sub(r"[^\d]", "", m.group(1))
            if raw:
                fields["total_amount"] = int(raw)
                break

    return fields


def parse_generic(pdf_bytes: bytes) -> dict:
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        all_text = ""
        for page in pdf.pages:
            all_text += (page.extract_text() or "") + "\n"

    fields = extract_invoice_fields(all_text)

    return {
        "invoice": {
            "invoice_number": fields.get("invoice_number"),
            "invoice_date": fields.get("invoice_date"),
            "invoice_type": "Generic Invoice",
        },
        "seller": {},
        "buyer": {},
        "items": [],
        "totals": {
            "subtotal": None,
            "vat_rate": None,
            "vat_amount": None,
            "grand_total": fields.get("total_amount"),
            "amount_in_words": None,
        },
        "metadata": {
            "parser": "generic",
            "version": "1.0",
            "parsed_at": datetime.now().isoformat(),
        },
    }
