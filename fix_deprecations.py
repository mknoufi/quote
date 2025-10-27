"""
Fix Deprecation Warnings and Minor Errors
Automatically updates deprecated Streamlit parameters across the codebase
"""
import os
import re
from pathlib import Path

def print_success(msg):
    print(f"[OK] {msg}")

def print_error(msg):
    print(f"[ERROR] {msg}")

def print_warning(msg):
    print(f"[WARNING] {msg}")

def print_info(msg):
    print(f"[INFO] {msg}")

def fix_use_column_width(file_path):
    """Replace use_column_width with use_container_width"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Count occurrences
        count = content.count('use_column_width')
        
        if count == 0:
            return 0, "No deprecated parameters found"
        
        # Replace all occurrences
        new_content = content.replace('use_column_width', 'use_container_width')
        
        # Write back
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        return count, f"Fixed {count} occurrence(s)"
        
    except Exception as e:
        return 0, f"Error: {str(e)}"

def scan_and_fix_files():
    """Scan Python files for deprecated parameters and fix them"""
    print("\n" + "="*60)
    print("FIX DEPRECATION WARNINGS")
    print("="*60 + "\n")
    
    # Files to check
    python_files = [
        'logo_manager.py',
        'interactive_canvas_adjuster.py',
        'background_element_adjuster.py',
        'app.py',
        'modern_ui.py',
        'template_field_editor.py',
        'multiple_pdf_layouts.py',
        'pdf_alignment_system_integration.py'
    ]
    
    total_fixes = 0
    files_fixed = 0
    
    print("[STEP 1] Scanning Python files for deprecation issues...\n")
    
    for file_name in python_files:
        if not os.path.exists(file_name):
            print_info(f"Skip: {file_name} (not found)")
            continue
        
        count, message = fix_use_column_width(file_name)
        
        if count > 0:
            print_success(f"{file_name}: {message}")
            total_fixes += count
            files_fixed += 1
        else:
            print_info(f"{file_name}: {message}")
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"\nFiles scanned: {len([f for f in python_files if os.path.exists(f)])}")
    print(f"Files fixed: {files_fixed}")
    print(f"Total fixes: {total_fixes}")
    
    if total_fixes > 0:
        print_success(f"\nFixed {total_fixes} deprecation warning(s)")
        print_info("Restart Streamlit to see changes take effect")
    else:
        print_success("\nNo deprecation warnings found!")
    
    print("\n")
    return total_fixes

def check_other_issues():
    """Check for other common issues"""
    print("\n" + "="*60)
    print("CHECKING FOR OTHER ISSUES")
    print("="*60 + "\n")
    
    issues_found = []
    
    # Check 1: Database initialization
    print("[CHECK 1] Database initialization warnings...")
    if os.path.exists('db.py'):
        print_success("Database file exists")
    else:
        print_warning("Database file not found")
    
    # Check 2: Canvas compatibility
    print("\n[CHECK 2] Canvas compatibility...")
    canvas_files = ['interactive_canvas_adjuster.py', 'background_element_adjuster.py']
    for file in canvas_files:
        if os.path.exists(file):
            with open(file, 'r', encoding='utf-8') as f:
                content = f.read()
                if 'streamlit_drawable_canvas' in content:
                    print_success(f"{file}: Canvas import found")
                else:
                    print_warning(f"{file}: Canvas import missing")
                    issues_found.append(f"Missing canvas import in {file}")
        else:
            print_info(f"{file}: Not found (optional)")
    
    # Check 3: Required files
    print("\n[CHECK 3] Required files...")
    required_files = ['app.py', 'db.py', 'pdf.py', 'settings.py']
    for file in required_files:
        if os.path.exists(file):
            print_success(f"{file}: OK")
        else:
            print_error(f"{file}: Missing")
            issues_found.append(f"Missing required file: {file}")
    
    if len(issues_found) == 0:
        print_success("\nNo issues found")
    else:
        print_warning(f"\nFound {len(issues_found)} issue(s)")
    
    return issues_found

def main():
    """Main function"""
    print("\nDEPRECATION & ERROR FIX UTILITY")
    print("="*60)
    
    # Fix deprecation warnings
    total_fixes = scan_and_fix_files()
    
    # Check for other issues
    other_issues = check_other_issues()
    
    # Final summary
    print("\n" + "="*60)
    print("FINAL SUMMARY")
    print("="*60)
    
    if len(other_issues) == 0 and total_fixes >= 0:
        print_success("\nAll checks passed!")
        print_info("\nNext steps:")
        print("   1. Restart Streamlit: streamlit run app.py")
        print("   2. Check for warnings in terminal output")
        print("   3. Test drag & drop functionality")
    else:
        if total_fixes > 0:
            print_success(f"\nFixed {total_fixes} deprecation(s)")
        if len(other_issues) > 0:
            print_warning(f"\nFound {len(other_issues)} issue(s) that need attention:")
            for issue in other_issues:
                print(f"   - {issue}")
    
    print("\n")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n[CANCELLED] Operation cancelled by user")
    except Exception as e:
        print(f"\n\n[ERROR] Unexpected error: {e}")
        import traceback
        traceback.print_exc()
