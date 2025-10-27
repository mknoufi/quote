import os
import sys
from pathlib import Path
from datetime import datetime

# Ensure project root is importable
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from aligned_pdf_output import generate_pdf_with_visual_layout

try:
    from settings import load_settings
except Exception:
    def load_settings():
        return {}

def main():
    cfg = load_settings() or {}
    currency = cfg.get("currency", "₹")

    payload = {
        "qtn_no": f"QTN-{datetime.now().strftime('%Y%m%d')}-SMOKE",
        "customer_name": "Test Customer",
        "customer_address": "123 Street\nCity",
        "customer_contact": "9876543210",
        "qtn_date": datetime.now().strftime("%d-%m-%Y"),
        "validity": "30 Days",
        "payment_terms": "100% Advance",
        "items": [
            {"item": "Item A", "description": "Desc", "qty": 1, "rate": 1000.0, "total": 1000.0},
            {"item": "Item B", "description": "Desc", "qty": 2, "rate": 200.0, "total": 400.0},
        ],
        "sub_total": 1400.0,
        "tax_pct": 18.0,
        "tax_amount": 252.0,
        "discount_pct": 0.0,
        "discount_amount": 0.0,
        "grand_total": 1652.0,
        "amount_in_words": "One Thousand Six Hundred Fifty Two Rupees Only",
    }

    os.makedirs("generated", exist_ok=True)
    out = os.path.join("generated", f"SMOKE_aligned_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf")
    res = generate_pdf_with_visual_layout(out, cfg, payload, currency_symbol=currency)
    print(res)
    print(os.path.exists(res))


if __name__ == "__main__":
    main()
