"""
Fix Comparison Errors: '<=' not supported between 'str' and 'int'
This script finds and fixes all problematic str/int comparisons in canvas adjusters
"""
import os
import re

def fix_number_input_comparisons(file_path):
    """Fix number_input and slider parameters to ensure int/float types"""
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        changes = []
        
        # Pattern 1: Fix number_input with string min/max values
        # Before: min_value="0" or min_value='0'
        # After: min_value=0
        
        patterns = [
            (r'min_value\s*=\s*["\'](\d+)["\']', r'min_value=\1'),  # min_value="0" -> min_value=0
            (r'max_value\s*=\s*["\'](\d+)["\']', r'max_value=\1'),  # max_value="800" -> max_value=800
            (r'value\s*=\s*int\(["\'](\d+)["\']\)', r'value=\1'),  # value=int("50") -> value=50
            (r'step\s*=\s*["\'](\d+)["\']', r'step=\1'),  # step="5" -> step=5
        ]
        
        for pattern, replacement in patterns:
            matches = re.findall(pattern, content)
            if matches:
                content = re.sub(pattern, replacement, content)
                changes.append(f"Fixed {len(matches)} occurrences of {pattern}")
        
        # Pattern 2: Fix slider with string min/max values
        # st.slider(..., min_value="0", max_value="800") -> min_value=0, max_value=800
        
        # Pattern 3: Fix range() with potential string values
        # range(len(something)) is OK, but range("10") would fail
        range_pattern = r'range\s*\(\s*["\'](\d+)["\']\s*\)'
        range_matches = re.findall(range_pattern, content)
        if range_matches:
            content = re.sub(range_pattern, r'range(\1)', content)
            changes.append(f"Fixed {len(range_matches)} range() with string values")
        
        # Pattern 4: Fix comparison operations with mixed types
        # if x <= "100" -> if x <= 100
        comparison_pattern = r'([<>=!]+)\s*["\'](\d+)["\']'
        comp_matches = re.findall(comparison_pattern, content)
        if comp_matches:
            content = re.sub(comparison_pattern, r'\1 \2', content)
            changes.append(f"Fixed {len(comp_matches)} comparison operations")
        
        # Pattern 5: Ensure int() wrapping for positions
        # left=obj.get("left", 0) is OK
        # left=obj.get("left", "0") -> left=int(obj.get("left", 0))
        get_pattern = r'\.get\s*\(\s*["\'](\w+)["\']\s*,\s*["\'](\d+)["\']\s*\)'
        get_matches = re.findall(get_pattern, content)
        if get_matches:
            content = re.sub(get_pattern, r'.get("\1", \2)', content)
            changes.append(f"Fixed {len(get_matches)} .get() with string defaults")
        
        # Only write if changes were made
        if content != original_content:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return True, changes
        else:
            return False, ["No changes needed"]
        
    except Exception as e:
        return False, [f"Error: {str(e)}"]

def main():
    """Main fix function"""
    print("\n" + "="*60)
    print("FIX COMPARISON ERRORS (str vs int)")
    print("="*60 + "\n")
    
    files_to_check = [
        'interactive_canvas_adjuster.py',
        'background_element_adjuster.py',
        'template_field_editor.py',
        'multiple_pdf_layouts.py',
        'drag_drop_enhancer.py'
    ]
    
    total_fixed = 0
    
    for file_path in files_to_check:
        if not os.path.exists(file_path):
            print(f"[SKIP] {file_path} - not found")
            continue
        
        print(f"\n[CHECKING] {file_path}...")
        fixed, changes = fix_number_input_comparisons(file_path)
        
        if fixed:
            print(f"[FIXED] {file_path}")
            for change in changes:
                print(f"  - {change}")
            total_fixed += 1
        else:
            print(f"[OK] {file_path} - {changes[0]}")
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"\nFiles checked: {len([f for f in files_to_check if os.path.exists(f)])}")
    print(f"Files fixed: {total_fixed}")
    
    if total_fixed > 0:
        print(f"\n[SUCCESS] Fixed {total_fixed} file(s)")
        print("\n[INFO] Restart Streamlit to see changes")
    else:
        print("\n[INFO] No comparison errors found")
    
    print("\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED]")
    except Exception as e:
        print(f"\n\n[ERROR] {e}")
        import traceback
        traceback.print_exc()
