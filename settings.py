import os
import json

SETTINGS_PATH = os.path.join(os.path.dirname(__file__), "settings.json")

DEFAULTS = {
    "currency": "₹",
    "default_validity": "30 Days",
    "default_payment_terms": "100% Advance",
    # Keep both keys for backward compatibility; app uses default_tax
    "default_tax": 18.0,
    "default_discount_pct": 0.0,
    "company_name": "Lavanya Emart",
    "signature_label": "Authorized Signatory",
    "header_image": "assets/header.jpg",
    "backup_enabled": True,
    "backup_secondary_path": "",
    "backup_retention": 30,
    "default_template_id": None,
    "template_mode": "auto",  # auto | custom | default
    "default_document_template": "default",
}


def load_settings():
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as f:
            data = json.load(f) or {}
            # merge defaults
            out = DEFAULTS.copy(); out.update(data)
            # Migrate legacy key if present
            if "default_tax" not in out and "default_tax_pct" in out:
                try:
                    out["default_tax"] = float(out.get("default_tax_pct", 0.0) or 0.0)
                except Exception:
                    out["default_tax"] = DEFAULTS["default_tax"]
            # Ensure currency present
            if not out.get("currency"):
                out["currency"] = DEFAULTS["currency"]
            return out
    except Exception:
        return DEFAULTS.copy()


def save_settings(data: dict):
    out = DEFAULTS.copy()
    out.update(data or {})
    # Keep legacy compatibility on save
    out["default_tax_pct"] = float(out.get("default_tax", out.get("default_tax_pct", 0.0)) or 0.0)
    with open(SETTINGS_PATH, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    return out
