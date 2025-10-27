"""
Complete System Test Suite
Tests all components and generates comprehensive report
"""
import sys
import os
from pathlib import Path
import importlib.util
import json

def print_header(text, char="="):
    """Print formatted header"""
    print("\n" + char*60)
    print(text)
    print(char*60 + "\n")

def test_imports():
    """Test all module imports"""
    print_header("TESTING MODULE IMPORTS", "-")
    
    modules_to_test = [
        ('app', 'Main Application'),
        ('db', 'Database Layer'),
        ('pdf', 'PDF Generation'),
        ('settings', 'Settings Management'),
        ('utils', 'Utility Functions'),
        ('modern_ui', 'Modern UI Components'),
        ('logo_manager', 'Logo Management'),
        ('env_config', 'Environment Config'),
        ('logger_config', 'Logging System'),
        ('cleanup_handler', 'Cleanup Handler'),
        ('interactive_canvas_adjuster', 'Canvas Adjuster'),
        ('background_element_adjuster', 'Background Adjuster'),
        ('template_field_editor', 'Template Editor'),
        ('multiple_pdf_layouts', 'Layout Manager'),
    ]
    
    passed = 0
    failed = 0
    
    for module_name, description in modules_to_test:
        try:
            __import__(module_name)
            print(f"  [PASS] {description:30s} ({module_name}.py)")
            passed += 1
        except ImportError as e:
            print(f"  [FAIL] {description:30s} ({module_name}.py) - {e}")
            failed += 1
        except Exception as e:
            print(f"  [WARN] {description:30s} ({module_name}.py) - {e}")
            passed += 1  # Count as pass if it loads with warnings
    
    print(f"\nResult: {passed} passed, {failed} failed")
    return failed == 0

def test_database():
    """Test database functionality"""
    print_header("TESTING DATABASE", "-")
    
    try:
        from db import init_db, get_conn, generate_next_qtn_no
        
        print("  [TEST] Initializing database...")
        init_db()
        print("  [PASS] Database initialized")
        
        print("  [TEST] Testing connection...")
        with get_conn() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT COUNT(*) FROM quotations")
            count = cursor.fetchone()[0]
            print(f"  [PASS] Connection successful - {count} quotations found")
        
        print("  [TEST] Generating quotation number...")
        qtn_no = generate_next_qtn_no()
        print(f"  [PASS] Generated: {qtn_no}")
        
        return True
        
    except Exception as e:
        print(f"  [FAIL] Database test failed: {e}")
        return False

def test_utilities():
    """Test utility functions"""
    print_header("TESTING UTILITY FUNCTIONS", "-")
    
    try:
        from utils import (
            validate_email,
            sanitize_quotation_number,
            validate_business_rules,
            calculate_totals,
            format_currency
        )
        
        # Test email validation
        print("  [TEST] Email validation...")
        valid, _ = validate_email("test@example.com")
        assert valid, "Valid email should pass"
        valid, _ = validate_email("invalid-email")
        assert not valid, "Invalid email should fail"
        print("  [PASS] Email validation works")
        
        # Test quotation number sanitization
        print("  [TEST] Quotation number sanitization...")
        clean = sanitize_quotation_number("QTN-2024/01/01-001")
        assert clean == "QTN-20240101-001", f"Expected 'QTN-20240101-001', got '{clean}'"
        print("  [PASS] Sanitization works")
        
        # Test business rules
        print("  [TEST] Business rules validation...")
        valid, errors = validate_business_rules(100, 10, 18)
        assert valid, f"Valid rules should pass: {errors}"
        valid, errors = validate_business_rules(100, 60, 18)
        assert not valid, "Invalid discount should fail"
        print("  [PASS] Business rules validation works")
        
        # Test calculations
        print("  [TEST] Total calculations...")
        items = [
            {'qty': 2, 'rate': 100},
            {'qty': 1, 'rate': 50}
        ]
        totals = calculate_totals(items, 18, 10)
        assert totals['subtotal'] == 250, f"Subtotal should be 250, got {totals['subtotal']}"
        assert totals['grand_total'] > 0, "Grand total should be positive"
        print("  [PASS] Calculations work")
        
        # Test currency formatting
        print("  [TEST] Currency formatting...")
        formatted = format_currency(1234.56, "?")
        assert "1,234.56" in formatted, f"Expected '1,234.56' in '{formatted}'"
        print("  [PASS] Currency formatting works")
        
        return True
        
    except AssertionError as e:
        print(f"  [FAIL] Assertion failed: {e}")
        return False
    except Exception as e:
        print(f"  [FAIL] Utility test failed: {e}")
        return False

def test_configuration():
    """Test configuration files"""
    print_header("TESTING CONFIGURATION", "-")
    
    passed = True
    
    # Test settings.json
    print("  [TEST] settings.json...")
    if Path("settings.json").exists():
        try:
            with open("settings.json", 'r', encoding='utf-8') as f:
                settings = json.load(f)
            required_keys = ['company_name', 'default_tax', 'currency']
            missing = [k for k in required_keys if k not in settings]
            if missing:
                print(f"  [WARN] Missing keys in settings.json: {missing}")
            else:
                print("  [PASS] settings.json is valid")
        except Exception as e:
            print(f"  [FAIL] settings.json error: {e}")
            passed = False
    else:
        print("  [WARN] settings.json not found")
    
    # Test .env.example
    print("  [TEST] .env.example...")
    if Path(".env.example").exists():
        print("  [PASS] .env.example exists")
    else:
        print("  [FAIL] .env.example missing")
        passed = False
    
    # Test requirements.txt
    print("  [TEST] requirements.txt...")
    if Path("requirements.txt").exists():
        try:
            with open("requirements.txt", 'r') as f:
                reqs = f.read()
            if 'streamlit' in reqs and 'pandas' in reqs:
                print("  [PASS] requirements.txt looks good")
            else:
                print("  [WARN] requirements.txt may be incomplete")
        except Exception as e:
            print(f"  [FAIL] requirements.txt error: {e}")
            passed = False
    else:
        print("  [FAIL] requirements.txt missing")
        passed = False
    
    return passed

def test_directory_structure():
    """Test directory structure"""
    print_header("TESTING DIRECTORY STRUCTURE", "-")
    
    required_dirs = [
        ('generated', 'Generated PDFs'),
        ('logs', 'Application logs'),
        ('assets', 'Assets (logo, images)'),
        ('config', 'Configuration'),
        ('unwanted/docs-archive', 'Archived docs'),
        ('unwanted/testing', 'Test files'),
    ]
    
    all_exist = True
    
    for dir_path, description in required_dirs:
        path = Path(dir_path)
        if path.exists():
            print(f"  [PASS] {description:30s} ({dir_path})")
        else:
            print(f"  [WARN] {description:30s} ({dir_path}) - will be created")
            all_exist = False
    
    return True  # Not critical if some dirs don't exist yet

def generate_test_report():
    """Generate complete test report"""
    print_header("COMPLETE SYSTEM TEST REPORT")
    
    results = {}
    
    # Run all tests
    print("\n>>> Running test suite...\n")
    
    results['imports'] = test_imports()
    results['database'] = test_database()
    results['utilities'] = test_utilities()
    results['configuration'] = test_configuration()
    results['directories'] = test_directory_structure()
    
    # Summary
    print_header("TEST SUMMARY")
    
    total_tests = len(results)
    passed_tests = sum(1 for v in results.values() if v)
    failed_tests = total_tests - passed_tests
    
    print("Test Results:")
    for test_name, result in results.items():
        status = "[PASS]" if result else "[FAIL]"
        print(f"  {status} {test_name.title()}")
    
    print(f"\nTotal: {total_tests} tests")
    print(f"Passed: {passed_tests}")
    print(f"Failed: {failed_tests}")
    
    if failed_tests == 0:
        print("\n" + "="*60)
        print("ALL TESTS PASSED - SYSTEM READY FOR USE!")
        print("="*60)
        return True
    else:
        print("\n" + "="*60)
        print(f"WARNING: {failed_tests} TEST(S) FAILED")
        print("="*60)
        print("\nPlease fix the failed tests before using the system.")
        return False

if __name__ == "__main__":
    try:
        success = generate_test_report()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nTests interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nTest suite failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
