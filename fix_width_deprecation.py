"""
Fix New Deprecation Warning: use_container_width ? width
Streamlit changed parameters AGAIN in newer versions
"""
import os
import re

def fix_container_width_to_width(file_path):
    """Replace use_container_width with width parameter"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Count occurrences
        count_true = content.count('use_container_width=True')
        count_false = content.count('use_container_width=False')
        total = count_true + count_false
        
        if total == 0:
            return 0, "No use_container_width found"
        
        # Replace
        # use_container_width=True ? width="stretch"
        new_content = content.replace('use_container_width=True', 'width="stretch"')
        
        # use_container_width=False ? width="content"  
        new_content = new_content.replace('use_container_width=False', 'width="content"')
        
        # Write back
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        return total, f"Fixed {count_true} True + {count_false} False = {total} total"
        
    except Exception as e:
        return 0, f"Error: {str(e)}"

def main():
    print("\n" + "="*60)
    print("FIX NEW DEPRECATION WARNING")
    print("="*60)
    
    print("\nWarning to fix:")
    print("  'use_container_width' will be removed after 2025-12-31")
    print("  Replace with 'width' parameter")
    
    files = [
        'logo_manager.py',
        'interactive_canvas_adjuster.py',
        'background_element_adjuster.py',
        'template_field_editor.py',
        'multiple_pdf_layouts.py',
        'app.py',
        'modern_ui.py'
    ]
    
    total_fixes = 0
    files_fixed = 0
    
    print("\n[STEP 1] Scanning files...")
    
    for file in files:
        if not os.path.exists(file):
            print(f"[SKIP] {file} - not found")
            continue
        
        count, msg = fix_container_width_to_width(file)
        
        if count > 0:
            print(f"[OK] {file}: {msg}")
            total_fixes += count
            files_fixed += 1
        else:
            print(f"[INFO] {file}: {msg}")
    
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    print(f"\nFiles fixed: {files_fixed}")
    print(f"Total replacements: {total_fixes}")
    
    if total_fixes > 0:
        print(f"\n[SUCCESS] Fixed {total_fixes} deprecation(s)!")
        print("\n[INFO] Restart Streamlit to apply changes")
    else:
        print("\n[INFO] No deprecations found")
    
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
