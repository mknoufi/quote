import os
import sys
from datetime import datetime

sys.path.insert(0, r"D:\test app\lavanya_quotation_app_v3")
from pdf_visual_alignment_tool import pdf_visual_alignment_tool

settings = pdf_visual_alignment_tool.load_settings()

sample_data = {
    "quote_number": "QT-2025-TEST",
    "date": datetime.now().strftime("%d-%b-%Y"),
    "valid_until": "30 days",
    "company_name": "Lavanya Emart",
    "company_address": "123 Business Street\nMumbai, Maharashtra 400001\nIndia",
    "client_name": "ABC Corporation",
    "items": [
        {"name": "Product A", "description": "High-quality product", "quantity": 2, "unit": "pcs", "unit_price": 1500.00, "total": 3000.00},
        {"name": "Service B", "description": "Professional service", "quantity": 1, "unit": "pkg", "unit_price": 2500.00, "total": 2500.00}
    ],
    "subtotal": 5500.00,
    "tax_amount": 990.00,
    "discount": 100.00,
    "total_amount": 6390.00,
}

out = pdf_visual_alignment_tool._generate_actual_pdf(settings, sample_data)
print(out)
print(os.path.exists(out))
