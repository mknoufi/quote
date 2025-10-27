"""
Automated Error Detection and Fix Mechanism (v2.1)
Scans code for common errors and applies fixes automatically.
Enhanced to handle more complex type-related issues with greater accuracy.
"""

import os
import re
import sys
from typing import List, Tuple, Dict

class ErrorFixer:
    """Automated error detection and fixing"""
    
    def __init__(self):
        self.fixes_applied = []
        self.errors_found = []
        
    def scan_and_fix_all(self, files: List[str]) -> Dict:
        """Scan multiple files and fix all detected errors"""
        
        results = {
            'files_scanned': 0,
            'files_fixed': 0,
            'total_fixes': 0,
            'errors_found': [],
            'fixes_applied': []
        }
        
        for file_path in files:
            if not os.path.exists(file_path):
                continue
                
            results['files_scanned'] += 1
            file_results = self.scan_and_fix_file(file_path)
            
            if file_results['fixed']:
                results['files_fixed'] += 1
                results['total_fixes'] += file_results['fix_count']
                results['fixes_applied'].extend(file_results['fixes'])
            
            results['errors_found'].extend(file_results['errors'])
        
        return results
    
    def scan_and_fix_file(self, file_path: str) -> Dict:
        """Scan a single file for errors and fix them"""
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                original_content = content
        except Exception as e:
            return {
                'file': file_path,
                'fixed': False,
                'fix_count': 0,
                'fixes': [],
                'errors': [f"Failed to read file: {e}"]
            }
        
        fixes = []
        errors = []
        
        # Fix 1: st.image width parameter (Streamlit 1.32.0 compatibility)
        pattern = r'st\.image\s*\([^)]*width\s*=\s*["\']stretch["\']\s*[^)]*\)'
        if re.search(pattern, content):
            content = re.sub(
                r'(st\.image\s*\([^)]*?)width\s*=\s*["\']stretch["\']',
                r'\1use_column_width=True',
                content
            )
            fixes.append(f"Fixed st.image width='stretch' ? use_column_width=True")
        
        # Fix 2: Comparison with string values
        pattern = r'([<>=!]+)\s*["\'](\d+\.?\d*)["\']\s'
        matches = re.findall(pattern, content)
        if matches:
            content = re.sub(pattern, r'\1 \2 ', content)
            fixes.append(f"Fixed {len(matches)} string comparisons")
        
        # Fix 3: Number input with string min/max values
        pattern = r'(min_value|max_value|value|step)\s*=\s*["\'](\d+\.?\d*)["\']\s*[,)]'
        matches = re.findall(pattern, content)
        if matches:
            content = re.sub(pattern, r'\1=\2,', content)
            fixes.append(f"Fixed {len(matches)} number_input string parameters")

        # Fix 4: Unsafe comparisons (if var < 100:)
        pattern = r'if\s+(\w+)\s*([<>=!]+)\s*(\d+\.?\d*)\s*:'
        suspicious_comparisons = re.findall(pattern, content)
        for var, op, val in suspicious_comparisons:
            old_pattern = f'if {var} {op} {val}:'
            # Check if it's not already safe
            if old_pattern in content and f'float({var})' not in content and f'int({var})' not in content:
                new_pattern = f'if {var} is not None and float({var}) {op} {val}:'
                errors.append(f"Potential unsafe comparison at '{old_pattern}' - needs manual review or a more robust fix.")

        # Fix 5: .get() with string default values
        pattern = r'\.get\s*\(\s*["\'](\w+)["\']\s*,\s*["\'](\d+\.?\d*)["\']\s*\)'
        matches = re.findall(pattern, content)
        if matches:
            content = re.sub(pattern, r'.get("\1", \2)', content)
            fixes.append(f"Fixed {len(matches)} .get() with string defaults")
        
        # Fix 6: range() with string values
        pattern = r'range\s*\(\s*["\'](\d+)["\']\s*\)'
        matches = re.findall(pattern, content)
        if matches:
            content = re.sub(pattern, r'range(\1)', content)
            fixes.append(f"Fixed {len(matches)} range() with string values")

        # Fix 7 & 8: Explicitly cast values for st.number_input and st.slider
        for widget in ["st.number_input", "st.slider"]:
            # Regex to find calls to the specified widget
            widget_pattern = re.compile(rf'{widget}\((.*?)\)', re.DOTALL)
            for match in widget_pattern.finditer(content):
                params_str = match.group(1)
                # Regex to find the 'value=' parameter
                value_pattern = re.compile(r'(value\s*=\s*)([^,)]+)')
                value_match = value_pattern.search(params_str)
                
                if value_match:
                    value_arg = value_match.group(2).strip()
                    # Check if the value is not already cast and not a literal number
                    if not (value_arg.startswith('int(') or value_arg.startswith('float(')) and not value_arg.replace('.', '', 1).isdigit():
                        # It's a variable or expression that needs casting
                        new_value_arg = f"float({value_arg})"
                        new_params_str = value_pattern.sub(r'\1' + new_value_arg, params_str)
                        
                        original_call = f"{widget}({params_str})"
                        new_call = f"{widget}({new_params_str})"
                        
                        content = content.replace(original_call, new_call)
                        fixes.append(f"Wrapped value in {widget} with float() for safety.")

        # Write back if changes were made
        if content != original_content:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                return {
                    'file': file_path,
                    'fixed': True,
                    'fix_count': len(fixes),
                    'fixes': fixes,
                    'errors': errors
                }
            except Exception as e:
                return {
                    'file': file_path,
                    'fixed': False,
                    'fix_count': 0,
                    'fixes': [],
                    'errors': [f"Failed to write file: {e}"]
                }
        
        return {
            'file': file_path,
            'fixed': False,
            'fix_count': 0,
            'fixes': [],
            'errors': errors
        }


def main():
    """Main execution"""
    print("\n" + "="*70)
    print("AUTOMATED ERROR DETECTION AND FIX MECHANISM (v2.1)")
    print("="*70 + "\n")
    
    # Files to scan
    files = [
        'interactive_canvas_adjuster.py',
        'background_element_adjuster.py',
        'template_field_editor.py',
        'multiple_pdf_layouts.py',
        'drag_drop_enhancer.py',
        'app.py',
        'logo_manager.py',
        'modern_ui.py'
    ]
    
    print("[STEP 1] Scanning files for common errors...\n")
    
    fixer = ErrorFixer()
    results = fixer.scan_and_fix_all(files)
    
    print(f"Files scanned: {results['files_scanned']}")
    print(f"Files fixed: {results['files_fixed']}")
    print(f"Total fixes applied: {results['total_fixes']}\n")
    
    if results['fixes_applied']:
        print("[FIXES APPLIED]")
        for fix in sorted(list(set(results['fixes_applied']))):
            print(f"  ? {fix}")
        print()
    
    if results['errors_found']:
        print("[ISSUES FLAGGED FOR MANUAL REVIEW]")
        for error in sorted(list(set(results['errors_found']))):
            print(f"  ??  {error}")
        print()
    
    print("="*70)
    print("SUMMARY")
    print("="*70)
    
    if results['total_fixes'] > 0:
        print(f"\n? Applied {results['total_fixes']} automatic fixes.")
        print("   Please review the changes and restart Streamlit.")
    else:
        print("\n? No automatic fixes were needed.")
    
    if results['errors_found']:
        print(f"\n??  Found {len(set(results['errors_found']))} potential issue(s) that may need manual review.")
        print("   These were flagged because the fix is complex and requires context.")
    else:
        print("\n? No potential issues were flagged for manual review.")
    
    print("\n")
    
    # Return exit code
    return 0 if not results['errors_found'] else 1


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Operation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
