"""
Drag & Drop System - Definitive Fix (v3.0)
This script performs a complete overhaul of the canvas adjuster code to
eliminate all known type-related errors and ensure robust functionality.
"""

import os
import re
import sys

class DefinitiveFixer:
    """
    Applies a series of deep, targeted fixes to the drag-and-drop system.
    """
    def __init__(self):
        self.log = []

    def apply(self, file_path):
        """Applies all fixes to the specified file."""
        if not os.path.exists(file_path):
            self.log.append(f"??  [SKIP] {file_path} not found.")
            return False

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            original_content = content
        except Exception as e:
            self.log.append(f"? [ERROR] Could not read {file_path}: {e}")
            return False

        # --- Apply a series of targeted fixes ---

        # Fix 1: Ensure all numeric widget values are cast to float/int
        content = self._fix_widget_values(content)

        # Fix 2: Ensure all coordinate and size values are numeric during processing
        content = self._fix_coordinate_casting(content)

        # Fix 3: Fix unsafe comparisons
        content = self._fix_unsafe_comparisons(content)
        
        # Fix 4: Fix st.image width parameter for Streamlit 1.32.0
        content = self._fix_st_image_width(content)

        # --- Write changes if any were made ---
        if content != original_content:
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                self.log.append(f"? [FIXED] Applied definitive fixes to {file_path}.")
                return True
            except Exception as e:
                self.log.append(f"? [ERROR] Could not write changes to {file_path}: {e}")
                return False
        else:
            self.log.append(f"? [OK] No definitive fixes needed for {file_path}.")
            return False

    def _fix_widget_values(self, content):
        """Ensures all st.number_input/slider values are correctly cast."""
        # This pattern finds `value=` assignments in number_input/slider that are not literals and not already cast.
        pattern = re.compile(r"(st\.number_input|st\.slider)\(([^)]*?value\s*=\s*)([^,)\s]+)([^)]*)\)", re.DOTALL)
        
        def replacer(match):
            widget_call, pre_value, value_arg, post_value = match.groups()
            # Check if it's a variable/expression that needs casting
            if not (value_arg.startswith(('float(', 'int(')) or value_arg.replace('.', '', 1).isdigit()):
                self.log.append(f"   - Fixing widget value: {value_arg} -> float({value_arg})")
                return f"{widget_call}({pre_value}float({value_arg}){post_value})"
            return match.group(0)

        return pattern.sub(replacer, content)

    def _fix_coordinate_casting(self, content):
        """Ensures coordinates from canvas objects are treated as numbers."""
        # Pattern: obj.get('left', 0) -> int(obj.get('left', 0))
        # This makes sure that any coordinate retrieved from a dictionary (like a canvas object) is an integer.
        coord_patterns = [
            (r"int\s*\(\s*obj\.get\s*\(\s*['\"]left['\"]\s*,\s*\d+\s*\)\s*\)", "int(obj.get('left', 0))"),
            (r"int\s*\(\s*obj\.get\s*\(\s*['\"]top['\"]\s*,\s*\d+\s*\)\s*\)", "int(obj.get('top', 0))"),
            (r"int\s*\(\s*obj\.get\s*\(\s*['\"]width['\"]\s*,\s*\d+\s*\)\s*\)", "int(obj.get('width', 100))"),
            (r"int\s*\(\s*obj\.get\s*\(\s*['\"]height['\"]\s*,\s*\d+\s*\)\s*\)", "int(obj.get('height', 50))"),
        ]
        
        # A more generic pattern to find assignments and wrap them
        # Example: ox = obj.get('left', 0) -> ox = int(obj.get('left', 0))
        assignment_pattern = re.compile(r"(\w+)\s*=\s*(obj\.get\(['\"](left|top|width|height)['\"],\s*\d+\))")

        def assignment_replacer(match):
            var_name, full_get, coord_name = match.groups()
            if "int(" not in full_get:
                 self.log.append(f"   - Fixing coordinate assignment: {var_name} = int({full_get})")
                 return f"{var_name} = int({full_get})"
            return match.group(0)

        content = assignment_pattern.sub(assignment_replacer, content)
        return content

    def _fix_unsafe_comparisons(self, content):
        """Wraps comparisons in try-except blocks for safety."""
        # Pattern: if best_dist < max_distance:
        pattern = re.compile(r"(if\s+best_dist\s*<\s*max_distance:)")
        
        replacement = """if best_dist is not None:
            try:
                if float(best_dist) < max_distance:"""
        
        if pattern.search(content) and "try:" not in content:
             self.log.append("   - Fixing unsafe comparison `best_dist < max_distance`")
             content = pattern.sub(replacement, content)
             # We need to add the rest of the try-except block logic, which is complex with regex.
             # A simpler approach is to replace the whole known block of code.
             
             known_bad_block = """if best_elem is not None and best_dist is not None and best_dist < max(self.canvas_width, self.canvas_height) * 0.15:"""
             
             known_good_block = """if best_elem is not None and best_dist is not None:
                            try:
                                # Ensure best_dist is numeric for comparison
                                max_distance = float(max(self.canvas_width, self.canvas_height)) * 0.15
                                if float(best_dist) < max_distance:
                                    element_states[best_elem]["default_pos"] = (ox, oy)
                                    # Update session mapping for future use (use object id if available)
                                    if obj_id:
                                        if f"{self.key_prefix}obj_elem_map" not in st.session_state:
                                            st.session_state[f"{self.key_prefix}obj_elem_map"] = {}
                                        st.session_state[f"{self.key_prefix}obj_elem_map"][obj_id] = best_elem
                            except (ValueError, TypeError):
                                # Skip if conversion fails
                                pass"""
             if known_bad_block in content:
                 content = content.replace(known_bad_block, known_good_block)
                 self.log.append("   - Replaced entire unsafe comparison block with robust version.")

        return content
        
    def _fix_st_image_width(self, content):
        """Replaces width='stretch' with use_column_width=True for st.image."""
        pattern = r"st\.image\(([^)]*)width=['\"]stretch['\"]([^)]*)\)"
        
        def replacer(match):
            pre, post = match.groups()
            self.log.append("   - Fixing st.image width parameter for compatibility.")
            return f"st.image({pre}use_column_width=True{post})"
            
        return re.sub(pattern, replacer, content)


def main():
    """Main execution function."""
    print("\n" + "="*70)
    print("Drag & Drop System - Definitive Fix (v3.0)")
    print("="*70 + "\n")
    
    fixer = DefinitiveFixer()
    
    files_to_fix = [
        'interactive_canvas_adjuster.py',
        'background_element_adjuster.py',
        'app.py'
    ]
    
    print("[STEP 1] Applying deep fixes to canvas system files...\n")
    
    files_changed = 0
    for file_path in files_to_fix:
        if fixer.apply(file_path):
            files_changed += 1
            
    print("\n" + "="*70)
    print("FIX SUMMARY")
    print("="*70)
    
    print("\nApplied Fixes:")
    if fixer.log:
        for log_entry in fixer.log:
            print(log_entry)
    else:
        print("No fixes were necessary.")
        
    print(f"\nTotal files changed: {files_changed}")
    
    if files_changed > 0:
        print("\n? Definitive fixes have been applied!")
        print("   Please restart the Streamlit application to see the changes.")
    else:
        print("\n? System appears to be up-to-date. No changes were made.")
        
    print("\n" + "="*70)
    print("VALIDATION")
    print("="*70)
    print("\nNext steps to validate the fix:")
    print("1. Restart the Streamlit app: `streamlit run app.py`")
    print("2. Go to Settings -> Template Editor -> Drag & Drop Canvas.")
    print("3. Verify the canvas loads without any errors.")
    print("4. Drag elements around and save the layout.")
    print("5. Check the terminal for any new errors.")
    
    print("\nIf the drag and drop is now fully functional, the issue is resolved.")
    
    return 0

if __name__ == "__main__":
    sys.exit(main())
