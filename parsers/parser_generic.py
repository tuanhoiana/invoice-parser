import pdfplumber
import io
import re
from datetime import datetime

def extract_invoice_fields(text: str) -> dict:
    """Extract common invoice fields using flexible regex patterns."""
    fields = {
        "invoice_number": None,
        "invoice_date": None,
        "due_date": None,
        "company_name": None,
        "customer_name": None,
        "total_amount": None,
        "tax_amount": None,
        "subtotal": None,
        "currency": None,
    }
    
    # Invoice number - try multiple patterns
    number_patterns = [
        r'(?:Invoice|Bill|Hóa đơn|Số)[#\s:]*([A-Z0-9\-]+)',
        r'(?:No\.?)\s*[:\s]*([A-Z0-9\-]+)',
        r'Invoice\s+([0-9]+)',
    ]
    for pattern in number_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            candidate = match.group(1).strip()
            if len(candidate) > 2:
                fields["invoice_number"] = candidate
                break
    
    # Date - multiple formats
    date_patterns = [
        r'(?:Invoice Date|Date|Ngày|Dated)[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
        r'(\d{4}[-/]\d{1,2}[-/]\d{1,2})',
    ]
    for pattern in date_patterns:
        match = re.search(pattern, text)
        if match:
            fields["invoice_date"] = match.group(1)
            break
    
    # Total amount - very flexible
    amount_patterns = [
        r'(?:Total|Amount|Tổng cộng|Grand Total|Subtotal)[:\s$€£¥₹]*\s*([\d,\.]+)',
        r'([A-Z$€£¥₹])\s*([\d,\.]+)',
        r'([\d,\.]+)\s*(?:USD|EUR|VND|đ|₫)',
    ]
    for pattern in amount_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                if len(match.groups()) == 2:
                    amount_str = match.group(2).replace(',', '').replace('.', '')
                else:
                    amount_str = match.group(1).replace(',', '').replace('.', '')
                amount_val = float(amount_str)
                if amount_val > 0:
                    fields["total_amount"] = amount_val
                    break
            except:
                pass
    
    return fields

def parse_generic(pdf_bytes):
    """Generic parser for invoices without specific template."""
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            all_text = ""
            
            # Extract text from all pages
            for page_num, page in enumerate(pdf.pages, 1):
                page_text = page.extract_text() or ""
                all_text += page_text
                all_text += "\n"
                print(f"[DEBUG PAGE {page_num}] Extracted {len(page_text)} chars")
        
        print(f"\n[DEBUG] ========== FULL EXTRACTED TEXT ==========")
        print(all_text[:2000])  # Print first 2000 characters
        print(f"[DEBUG] ========== END TEXT ==========\n")
        
        # Extract structured fields
        extracted_fields = extract_invoice_fields(all_text)
        
        print(f"[DEBUG] Extracted fields: {extracted_fields}")
        
        # Return structured format
        result = {
            "invoice": {
                "invoice_number": extracted_fields.get("invoice_number"),
                "invoice_date": extracted_fields.get("invoice_date"),
                "invoice_type": "Generic Invoice"
            },
            "seller": {},
            "buyer": {},
            "items": [],
            "totals": {
                "subtotal": extracted_fields.get("subtotal"),
                "vat_rate": 0,
                "vat_amount": 0,
                "grand_total": extracted_fields.get("total_amount"),
                "amount_in_words": None
            },
            "metadata": {
                "template": "generic",
                "version": "1.0",
                "parsed_at": datetime.now().isoformat()
            }
        }
        
        return result
        
    except Exception as e:
        print(f"[DEBUG] Error in parse_generic: {str(e)}")
        import traceback
        traceback.print_exc()
        return {"error": str(e)}
