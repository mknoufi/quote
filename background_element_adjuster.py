"""
Background Element Adjuster for PDF Layout Design
Letterhead-based element positioning tool
"""

import streamlit as st
from streamlit_drawable_canvas import st_canvas
from PIL import Image
import json
import os
from datetime import datetime
import shutil

class BackgroundElementAdjuster:
    """Background/letterhead-based PDF layout editor"""
    
    def __init__(self, key_prefix=""):
        """
        Initialize the Background Element Adjuster
        
        Args:
            key_prefix: Unique prefix for all widget keys to prevent duplicate key errors
        """
        self.key_prefix = key_prefix
        self.canvas_width = 794
        self.canvas_height = 1123  # A4 aspect ratio
        self.pdf_width = 595
        self.pdf_height = 842
        self.layout_file = "pdf_visual_template.json"
        self.backup_dir = "layout_backups"
        
    def show_background_adjuster_ui(self):
        """Main UI for background-based adjuster"""
        
        st.markdown("### 🖼️ Background Element Adjuster")
        st.info("📝 Upload your letterhead and position text elements on top of it")
        
        # Upload letterhead
        uploaded_file = st.file_uploader(
            "Upload Letterhead/Background Image", 
            type=["jpg", "jpeg", "png"],
            key=f"{self.key_prefix}letterhead_upload"
        )
        
        if uploaded_file:
            background_image = Image.open(uploaded_file)
            background_image = background_image.resize((self.canvas_width, self.canvas_height))
            
            # Show canvas with background
            st.markdown("#### Position Elements on Letterhead")
            
            # Drawing tools
            col1, col2 = st.columns(2)
            with col1:
                drawing_mode = st.selectbox(
                    "Tool:",
                    ["rect", "transform"],
                    key=f"{self.key_prefix}drawing_mode"
                )
            with col2:
                stroke_color = st.color_picker("Color:", "#0000FF", key=f"{self.key_prefix}stroke_color")
            
            # Canvas
            canvas_result = st_canvas(
                fill_color="rgba(0, 0, 255, 0.2)",
                stroke_width=2,
                stroke_color=stroke_color,
                background_image=background_image,
                update_streamlit=True,
                height=self.canvas_height,
                width=self.canvas_width,
                drawing_mode=drawing_mode,
                key=f"{self.key_prefix}bg_canvas",
            )
            
            # Element mapping
            if canvas_result.json_data is not None:
                objects = canvas_result.json_data.get("objects", [])
                
                if len(objects) > 0:
                    st.markdown("---")
                    st.markdown("### Map Elements")
                    
                    col1, col2, col3 = st.columns([2, 2, 1])
                    
                    with col1:
                        object_options = [f"Object {i+1}" for i in range(len(objects))]
                        selected_idx = st.selectbox(
                            "Select Object:",
                            range(len(objects)),
                            format_func=lambda x: object_options[x],
                            key=f"{self.key_prefix}select_obj"
                        )
                    
                    with col2:
                        elements = [
                            "quotation_title", "quotation_number", "quotation_date",
                            "customer_name", "customer_address",
                            "items_table", "total", "signature"
                        ]
                        selected_elem = st.selectbox(
                            "Map to:",
                            elements,
                            key=f"{self.key_prefix}map_elem"
                        )
                    
                    with col3:
                        if st.button("Apply", key=f"{self.key_prefix}apply_map"):
                            mapping_key = f"{self.key_prefix}bg_mappings"
                            if mapping_key not in st.session_state:
                                st.session_state[mapping_key] = {}
                            
                            obj = objects[selected_idx]
                            st.session_state[mapping_key][selected_elem] = {
                                'left': obj.get('left', 0),
                                'top': obj.get('top', 0),
                                'width': obj.get('width', 100),
                                'height': obj.get('height', 50)
                            }
                            st.success(f"✅ Mapped {selected_elem}")
                            st.rerun()
                    
                    # Show mappings
                    mapping_key = f"{self.key_prefix}bg_mappings"
                    if mapping_key in st.session_state and st.session_state[mapping_key]:
                        st.markdown("#### Mappings:")
                        for elem, coords in st.session_state[mapping_key].items():
                            st.text(f"• {elem}: ({coords['left']:.0f}, {coords['top']:.0f})")
            
            # Save buttons
            st.markdown("---")
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("💾 Save Layout", type="primary", key=f"{self.key_prefix}save_bg"):
                    self._save_background_layout()
            
            with col2:
                if st.button("📄 Reset to Basic PDF", key=f"{self.key_prefix}reset_bg"):
                    self._reset_to_basic_pdf()
        
        else:
            st.warning("⚠️ Please upload a letterhead image to continue")
    
    def _save_background_layout(self):
        """Save background layout to JSON with backup"""
        
        mapping_key = f"{self.key_prefix}bg_mappings"
        mappings = st.session_state.get(mapping_key, {})
        
        if not mappings:
            st.error("❌ No mappings defined")
            return
        
        # Convert to PDF template
        template = self._convert_to_pdf_template(mappings)
        
        # Save
        try:
            with open(self.layout_file, 'w') as f:
                json.dump(template, f, indent=2)
            
            st.success(f"✅ Layout saved to {self.layout_file}")
            st.success("✅ Backup created")
            
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")
    
    def _convert_to_pdf_template(self, mappings):
        """Convert mappings to PDF template with auto-backup"""
        
        # Create backup
        os.makedirs(self.backup_dir, exist_ok=True)
        
        if os.path.exists(self.layout_file):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(self.backup_dir, f"bg_layout_backup_{timestamp}.json")
            shutil.copy2(self.layout_file, backup_file)
            
            # Keep last 10 backups
            backups = sorted([f for f in os.listdir(self.backup_dir) if f.startswith("bg_layout_backup_")])
            if len(backups) > 10:
                for old in backups[:-10]:
                    os.remove(os.path.join(self.backup_dir, old))
        
        # Convert coordinates
        template = {
            "canvas_size": {"width": self.canvas_width, "height": self.canvas_height},
            "pdf_size": {"width": self.pdf_width, "height": self.pdf_height},
            "elements": {}
        }
        
        for elem_name, coords in mappings.items():
            pdf_x = (coords['left'] / self.canvas_width) * self.pdf_width
            pdf_y = (coords['top'] / self.canvas_height) * self.pdf_height
            pdf_width = (coords['width'] / self.canvas_width) * self.pdf_width
            pdf_height = (coords['height'] / self.canvas_height) * self.pdf_height
            
            template["elements"][elem_name] = {
                "x": round(pdf_x, 2),
                "y": round(pdf_y, 2),
                "width": round(pdf_width, 2),
                "height": round(pdf_height, 2)
            }
        
        return template
    
    def _reset_to_basic_pdf(self):
        """Reset to basic PDF by removing template"""
        
        if os.path.exists(self.layout_file):
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(self.backup_dir, f"bg_deleted_{timestamp}.json")
            os.makedirs(self.backup_dir, exist_ok=True)
            shutil.copy2(self.layout_file, backup_file)
            os.remove(self.layout_file)
            
            st.success("✅ Reset to Basic PDF")
            st.info(f"💾 Backed up to: {backup_file}")
            st.rerun()
        else:
            st.info("ℹ️ Already using Basic PDF")


def main():
    """Standalone test"""
    st.set_page_config(page_title="Background Element Adjuster", layout="wide")
    
    adjuster = BackgroundElementAdjuster(key_prefix="test_")
    adjuster.show_background_adjuster_ui()


if __name__ == "__main__":
    main()
