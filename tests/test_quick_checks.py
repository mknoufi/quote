import pytest

import importlib
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
def test_imports():
    for mod in ["app", "template_pdf_integration", "pdf"]:
        try:
            importlib.import_module(mod)
        except Exception as e:
            pytest.fail(f"Import failed for {mod}: {e}")

def test_template_file_exists():
    import os
    assert os.path.exists('data/pdf_templates/pdf_visual_template.json'), "Template file missing!"

def test_field_config_exists():
    import os
    assert os.path.exists('data/pdf_templates/template_field_config.json'), "Field config file missing!"
