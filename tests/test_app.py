import pytest
from db import init_db, insert_quote, list_quotes, get_quote, update_quote_status

# Test database functions
def test_insert_and_get_quote():
    init_db()
    payload = {
        "qtn_no": "TEST-001",
        "qtn_date": "01-01-2023",
        "validity": "30 Days",
        "payment_terms": "100% Advance",
        "customer_name": "Test Customer",
        "customer_address": "Test Address",
        "customer_contact": "1234567890",
        "items": [{"item": "Test Item", "description": "Desc", "rate": 100.0, "qty": 1.0}],
        "sub_total": 100.0,
        "tax_pct": 10.0,
        "tax_amount": 10.0,
        "discount_pct": 0.0,
        "discount_amount": 0.0,
        "grand_total": 110.0,
        "amount_in_words": "One Hundred Ten Rupees",
    }
    qid = insert_quote(payload)
    assert qid is not None
    data = get_quote(qid)
    assert data['qtn_no'] == "TEST-001"
