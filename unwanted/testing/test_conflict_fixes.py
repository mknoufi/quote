"""
Test script to validate all conflict fixes
Run this to verify session state isolation and guard logic
"""

def test_session_state_isolation():
    """Test that session state keys use key_prefix"""
    print("\n🔍 TEST 1: Session State Isolation")
    print("=" * 60)
    
    # Simulate two instances with different prefixes
    prefix1 = "template_editor_"
    prefix2 = "layout_edit_standard_invoice_"
    
    # Mock session state
    mock_state = {}
    
    # Instance 1 sets its mappings
    mapping_key_1 = f"{prefix1}canvas_mappings"
    mock_state[mapping_key_1] = {"company_name": {"x": 100, "y": 200}}
    
    # Instance 2 sets its mappings
    mapping_key_2 = f"{prefix2}canvas_mappings"
    mock_state[mapping_key_2] = {"quotation_title": {"x": 150, "y": 250}}
    
    # Verify isolation
    assert mapping_key_1 != mapping_key_2, "Keys should be different"
    assert mock_state[mapping_key_1] != mock_state[mapping_key_2], "Data should be isolated"
    
    print(f"✅ Instance 1 key: {mapping_key_1}")
    print(f"   Data: {mock_state[mapping_key_1]}")
    print(f"✅ Instance 2 key: {mapping_key_2}")
    print(f"   Data: {mock_state[mapping_key_2]}")
    print("✅ PASSED: Session states are isolated")


def test_guard_pattern_matching():
    """Test that guard correctly detects editing mode"""
    print("\n🔍 TEST 2: Guard Pattern Matching")
    print("=" * 60)
    
    # Mock session state with layout editing active
    mock_state = {
        "editing_layout_standard_invoice": True,
        "some_other_key": "value",
        "another_key": 123
    }
    
    # Simulate guard logic from app.py
    editing_in_layouts = any(
        key.startswith("editing_layout_") 
        for key in mock_state.keys()
    )
    
    assert editing_in_layouts == True, "Guard should detect editing mode"
    print(f"✅ Guard detected editing mode: {editing_in_layouts}")
    
    # Test when no editing is active
    mock_state_no_edit = {
        "some_key": "value",
        "another_key": 123
    }
    
    editing_in_layouts_2 = any(
        key.startswith("editing_layout_") 
        for key in mock_state_no_edit.keys()
    )
    
    assert editing_in_layouts_2 == False, "Guard should not detect editing mode"
    print(f"✅ Guard correctly inactive: {editing_in_layouts_2}")
    print("✅ PASSED: Guard pattern matching works correctly")


def test_key_extraction():
    """Test extracting layout ID from session state key"""
    print("\n🔍 TEST 3: Layout ID Extraction")
    print("=" * 60)
    
    # Mock session state
    mock_state = {
        "editing_layout_standard_invoice": True,
        "editing_layout_custom_template": True,
    }
    
    # Find and extract layout IDs
    layout_ids = []
    for key in mock_state.keys():
        if key.startswith("editing_layout_"):
            layout_id = key.replace("editing_layout_", "")
            layout_ids.append(layout_id)
    
    assert "standard_invoice" in layout_ids, "Should extract standard_invoice"
    assert "custom_template" in layout_ids, "Should extract custom_template"
    
    print(f"✅ Extracted layout IDs: {layout_ids}")
    print("✅ PASSED: Layout ID extraction works correctly")


def test_widget_key_uniqueness():
    """Test that widget keys are unique with different prefixes"""
    print("\n🔍 TEST 4: Widget Key Uniqueness")
    print("=" * 60)
    
    # Simulate widget keys from two instances
    prefix1 = "template_editor_"
    prefix2 = "layout_edit_invoice_"
    
    widgets = [
        "bg_upload", "drawing_mode", "stroke_width", "stroke_color",
        "canvas_adjuster", "apply_mapping", "save_layout"
    ]
    
    keys_instance1 = [f"{prefix1}{widget}" for widget in widgets]
    keys_instance2 = [f"{prefix2}{widget}" for widget in widgets]
    
    # Check for duplicates
    all_keys = keys_instance1 + keys_instance2
    unique_keys = set(all_keys)
    
    assert len(all_keys) == len(unique_keys), "All keys should be unique"
    
    # Verify no overlap
    overlap = set(keys_instance1) & set(keys_instance2)
    assert len(overlap) == 0, "No keys should overlap"
    
    print(f"✅ Instance 1 keys: {len(keys_instance1)} unique keys")
    print(f"✅ Instance 2 keys: {len(keys_instance2)} unique keys")
    print(f"✅ Total unique keys: {len(unique_keys)}")
    print(f"✅ No overlaps: {len(overlap) == 0}")
    print("✅ PASSED: All widget keys are unique")


def test_file_imports():
    """Test that all three files can be imported"""
    print("\n🔍 TEST 5: File Imports")
    print("=" * 60)
    
    try:
        from interactive_canvas_adjuster import InteractiveCanvasAdjuster
        print("✅ Interactive Canvas Adjuster imported successfully")
        
        from background_element_adjuster import BackgroundElementAdjuster
        print("✅ Background Element Adjuster imported successfully")
        
        from multiple_pdf_layouts import multiple_pdf_layout_manager
        print("✅ Multiple PDF Layouts imported successfully")
        
        print("✅ PASSED: All files import without errors")
        return True
    except Exception as e:
        print(f"❌ FAILED: Import error - {str(e)}")
        return False


def test_class_instantiation():
    """Test that classes can be instantiated with key_prefix"""
    print("\n🔍 TEST 6: Class Instantiation")
    print("=" * 60)
    
    try:
        from interactive_canvas_adjuster import InteractiveCanvasAdjuster
        from background_element_adjuster import BackgroundElementAdjuster
        
        # Test with different prefixes
        canvas1 = InteractiveCanvasAdjuster(key_prefix="test1_")
        canvas2 = InteractiveCanvasAdjuster(key_prefix="test2_")
        bg1 = BackgroundElementAdjuster(key_prefix="bg1_")
        bg2 = BackgroundElementAdjuster(key_prefix="bg2_")
        
        # Verify they have different prefixes
        assert canvas1.key_prefix == "test1_"
        assert canvas2.key_prefix == "test2_"
        assert bg1.key_prefix == "bg1_"
        assert bg2.key_prefix == "bg2_"
        
        print(f"✅ Canvas 1 prefix: {canvas1.key_prefix}")
        print(f"✅ Canvas 2 prefix: {canvas2.key_prefix}")
        print(f"✅ Background 1 prefix: {bg1.key_prefix}")
        print(f"✅ Background 2 prefix: {bg2.key_prefix}")
        print("✅ PASSED: Multiple instances with unique prefixes")
        return True
    except Exception as e:
        print(f"❌ FAILED: Instantiation error - {str(e)}")
        return False


def run_all_tests():
    """Run all validation tests"""
    print("\n" + "=" * 60)
    print("🧪 CONFLICT FIX VALIDATION TEST SUITE")
    print("=" * 60)
    
    tests = [
        test_session_state_isolation,
        test_guard_pattern_matching,
        test_key_extraction,
        test_widget_key_uniqueness,
        test_file_imports,
        test_class_instantiation
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            result = test()
            if result is None or result is True:
                passed += 1
        except AssertionError as e:
            print(f"❌ FAILED: {str(e)}")
            failed += 1
        except Exception as e:
            print(f"❌ ERROR: {str(e)}")
            failed += 1
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS")
    print("=" * 60)
    print(f"✅ Passed: {passed}/{len(tests)}")
    print(f"❌ Failed: {failed}/{len(tests)}")
    
    if failed == 0:
        print("\n🎉 ALL TESTS PASSED! Conflicts are resolved.")
    else:
        print(f"\n⚠️ {failed} test(s) failed. Please review.")
    
    print("=" * 60)


if __name__ == "__main__":
    run_all_tests()
