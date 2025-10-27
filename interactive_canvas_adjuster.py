"""
Interactive Canvas Adjuster for PDF Layout Design (v4.0)
- Undo/Redo functionality for all actions
- Improved state synchronization
- Centralized history management
- Layer management for showing/hiding elements
"""

import streamlit as st
from streamlit_drawable_canvas import st_canvas
from PIL import Image
import json
import base64
from io import BytesIO

# --- Constants ---
CANVAS_WIDTH = 800
CANVAS_HEIGHT = 1131  # A4 aspect ratio
PDF_WIDTH = 595
PDF_HEIGHT = 842
LAYOUT_FILE = "pdf_visual_template.json"

# --- Default Element Definitions ---
ALL_PDF_ELEMENTS = {
    "company_name": {"label": "Company Name", "font": "Helvetica-Bold", "size": 16, "color": "#000000", "visible": True, "default_pos": (50, 50)},
    "company_address": {"label": "Company Address", "font": "Helvetica", "size": 10, "color": "#333333", "visible": True, "default_pos": (50, 75)},
    "company_contact": {"label": "Company Contact", "font": "Helvetica", "size": 10, "color": "#333333", "visible": True, "default_pos": (50, 90)},
    "company_email": {"label": "Company Email", "font": "Helvetica", "size": 10, "color": "#0066CC", "visible": True, "default_pos": (50, 105)},
    "company_gst": {"label": "GST Number", "font": "Helvetica", "size": 10, "color": "#333333", "visible": True, "default_pos": (50, 120)},
    "logo": {"label": "Company Logo", "font": "Helvetica", "size": 12, "color": "#000000", "visible": True, "default_pos": (650, 30)},
    "quotation_title": {"label": "Quotation Title", "font": "Helvetica-Bold", "size": 18, "color": "#000000", "visible": True, "default_pos": (250, 180)},
    "quotation_number": {"label": "Quotation Number", "font": "Helvetica-Bold", "size": 12, "color": "#CC0000", "visible": True, "default_pos": (50, 220)},
    "quotation_date": {"label": "Date", "font": "Helvetica", "size": 11, "color": "#000000", "visible": True, "default_pos": (50, 240)},
    "validity": {"label": "Validity", "font": "Helvetica", "size": 10, "color": "#666666", "visible": True, "default_pos": (50, 255)},
    "payment_terms": {"label": "Payment Terms", "font": "Helvetica", "size": 10, "color": "#666666", "visible": True, "default_pos": (50, 270)},
    "customer_name": {"label": "Customer Name", "font": "Helvetica-Bold", "size": 12, "color": "#000000", "visible": True, "default_pos": (50, 320)},
    "customer_address": {"label": "Customer Address", "font": "Helvetica", "size": 10, "color": "#333333", "visible": True, "default_pos": (50, 340)},
    "customer_contact": {"label": "Customer Contact", "font": "Helvetica", "size": 10, "color": "#333333", "visible": True, "default_pos": (50, 355)},
    "customer_email": {"label": "Customer Email", "font": "Helvetica", "size": 10, "color": "#0066CC", "visible": True, "default_pos": (50, 370)},
    "items_header": {"label": "Items Table Header", "font": "Helvetica-Bold", "size": 11, "color": "#FFFFFF", "visible": True, "default_pos": (50, 420)},
    "items_table": {"label": "Items Table", "font": "Helvetica", "size": 10, "color": "#000000", "visible": True, "default_pos": (50, 440)},
    "subtotal": {"label": "Subtotal", "font": "Helvetica", "size": 11, "color": "#000000", "visible": True, "default_pos": (500, 700)},
    "tax": {"label": "Tax/GST", "font": "Helvetica", "size": 11, "color": "#000000", "visible": True, "default_pos": (500, 720)},
    "discount": {"label": "Discount", "font": "Helvetica", "size": 11, "color": "#CC0000", "visible": True, "default_pos": (500, 740)},
    "grand_total": {"label": "Grand Total", "font": "Helvetica-Bold", "size": 14, "color": "#000000", "visible": True, "default_pos": (500, 770)},
    "terms_conditions": {"label": "Terms & Conditions", "font": "Helvetica", "size": 9, "color": "#666666", "visible": True, "default_pos": (50, 850)},
    "notes": {"label": "Notes", "font": "Helvetica-Oblique", "size": 9, "color": "#666666", "visible": True, "default_pos": (50, 950)},
    "signature": {"label": "Signature", "font": "Helvetica", "size": 10, "color": "#000000", "visible": True, "default_pos": (500, 1000)},
    "footer": {"label": "Footer", "font": "Helvetica", "size": 8, "color": "#999999", "visible": True, "default_pos": (250, 1080)},
}

class InteractiveCanvasAdjuster:
    """Interactive canvas-based PDF layout editor with modernized features."""
    
    def __init__(self, key_prefix=""):
        self.key_prefix = key_prefix
        self._initialize_state()

    def _initialize_state(self):
        """Initializes all necessary session state variables."""
        state_defaults = {
            "element_states": {elem: props.copy() for elem, props in ALL_PDF_ELEMENTS.items()},
            "drawing_mode": "transform",
            "stroke_color": "#0064FF",
            "bg_image_data": None,
            "has_background": False,
            "snap_to_grid": True,
            "grid_size": 20,
            "selected_element": "company_name",
            "history": [],
            "history_index": -1,
        }
        for key, default_value in state_defaults.items():
            session_key = f"{self.key_prefix}{key}"
            if session_key not in st.session_state:
                st.session_state[session_key] = default_value

    def show_interactive_canvas_ui(self):
        """Main UI for the interactive canvas adjuster."""
        st.markdown("### 🎨 Interactive Canvas Layout Designer (v4.0)")
        
        # Sync widget states at the beginning of the script run
        self._sync_widget_states()
        
        self._show_tutorial()
        
        with st.sidebar:
            st.markdown("## 🛠️ Controls")
            self._display_toolbar()
            self._display_element_manager()

        # Prepare the background image
        base_background = self._handle_background_image()
        
        # Build the canvas objects, including the base64 background to prevent crashes
        initial_drawing = self._build_initial_drawing(base_background)
        
        st.markdown("#### 🖼️ Canvas (Drag elements in 'Transform' mode)")
        self._display_live_coordinates()
        
        # Display the canvas
        canvas_result = self._display_canvas(initial_drawing)
        
        if canvas_result and canvas_result.json_data:
            self._process_canvas_result(canvas_result)

    def _sync_widget_states(self):
        """
        Fix for KeyError.
        Reads widget values from session_state and updates the main element_states dictionary.
        This is the robust way to handle state changes in Streamlit, avoiding faulty callbacks.
        """
        element_states = st.session_state[f"{self.key_prefix}element_states"]
        selected = st.session_state.get(f"{self.key_prefix}selected_element", "company_name")

        # Sync properties for the currently selected element
        props_to_sync = {
            "visible": f"visibility_{selected}",
            "font": f"font_{selected}",
            "size": f"size_{selected}",
            "color": f"color_{selected}",
        }
        for prop, key in props_to_sync.items():
            widget_key = f"{self.key_prefix}{key}"
            if widget_key in st.session_state:
                element_states[selected][prop] = st.session_state[widget_key]

        # Sync position for the currently selected element
        pos_x_key = f"{self.key_prefix}pos_x_{selected}"
        pos_y_key = f"{self.key_prefix}pos_y_{selected}"
        if pos_x_key in st.session_state and pos_y_key in st.session_state:
            new_pos = (
                int(st.session_state[pos_x_key]),
                int(st.session_state[pos_y_key])
            )
            element_states[selected]["default_pos"] = new_pos
        
        st.session_state[f"{self.key_prefix}element_states"] = element_states

    def _show_tutorial(self):
        with st.expander("📖 Quick Tutorial", expanded=False):
            st.markdown(
                "- Click and drag element groups (box + name).\n"
                "- Click 'Hide Selected' to quickly toggle visibility off.\n"
                "- Selected element is highlighted in yellow.\n"
                "- Use 'transform' mode to move/resize groups."
            )

    def _display_toolbar(self):
        """Displays the main toolbar for canvas operations."""
        st.markdown("#### Toolbar")
        
        st.selectbox("Drawing Mode:", ["transform", "rect", "circle", "line"], key=f"{self.key_prefix}drawing_mode")
        st.slider("Stroke width:", 1, 25, 2, key=f"{self.key_prefix}stroke_width")
        st.color_picker("Stroke color:", key=f"{self.key_prefix}stroke_color")
        
        st.markdown("---")
        st.checkbox("Snap to Grid", key=f"{self.key_prefix}snap_to_grid")
        st.slider("Grid Size (px)", 5, 50, 20, 5, key=f"{self.key_prefix}grid_size", 
                  disabled=not st.session_state[f"{self.key_prefix}snap_to_grid"])

        st.markdown("---")
        if st.button("💾 Save Layout", type="primary"):
            self.save_all_element_settings()
        
        st.download_button(
            label="📥 Export Layout (JSON)",
            data=self._get_layout_json_str(),
            file_name="pdf_visual_template.json",
            mime="application/json",
        )

        if st.button("🗑️ Hide Selected"):
            sel = st.session_state.get(f"{self.key_prefix}selected_element")
            if sel:
                st.session_state[f"{self.key_prefix}element_states"][sel]["visible"] = False
                st.rerun()

        if st.button("🔄 Reset All Positions"):
            self._reset_positions()

        if st.button("↔️ Undo"):
            self._undo()

        if st.button("↩️ Redo"):
            self._redo()

    def _display_element_manager(self):
        """Displays the centralized manager for all PDF elements. No on_change callbacks."""
        st.markdown("#### Element Manager")
        
        st.selectbox(
            "Select Element:",
            list(ALL_PDF_ELEMENTS.keys()),
            format_func=lambda x: f"{ALL_PDF_ELEMENTS[x]['label']} ({x})",
            key=f"{self.key_prefix}selected_element"
        )
        
        selected = st.session_state[f"{self.key_prefix}selected_element"]
        props = st.session_state[f"{self.key_prefix}element_states"][selected]

        visibility = st.checkbox("Visible", value=props.get("visible", True), key=f"{self.key_prefix}visibility_{selected}")

        with st.expander("Styling", expanded=True):
            font_options = ["Helvetica", "Helvetica-Bold", "Helvetica-Oblique", "Times-Roman", "Times-Bold", "Courier"]
            current_font = props.get("font", "Helvetica")
            font_index = font_options.index(current_font) if current_font in font_options else 0
            st.selectbox("Font:", font_options, index=font_index, key=f"{self.key_prefix}font_{selected}")
            st.slider("Size (pt):", 8, 36, props.get("size", 11), key=f"{self.key_prefix}size_{selected}")
            st.color_picker("Color:", props.get("color", "#000000"), key=f"{self.key_prefix}color_{selected}")

        with st.expander("Positioning", expanded=True):
            pos = props.get("default_pos", (0, 0))
            st.number_input("X Coordinate:", value=int(pos[0]), step=5, key=f"{self.key_prefix}pos_x_{selected}")
            st.number_input("Y Coordinate:", value=int(pos[1]), step=5, key=f"{self.key_prefix}pos_y_{selected}")

        # Update visibility state
        if visibility != props.get("visible", True):
            st.session_state[f"{self.key_prefix}element_states"][selected]["visible"] = visibility
            st.session_state[f"{self.key_prefix}history_index"] = -1  # Invalidate history on manual change

    def _handle_background_image(self):
        """Manages background image upload and processing."""
        with st.sidebar:
            st.markdown("#### Background")
            uploaded_file = st.file_uploader("Upload Letterhead", type=["png", "jpg"])
            if uploaded_file:
                st.session_state[f"{self.key_prefix}bg_image_data"] = uploaded_file.read()
                st.session_state[f"{self.key_prefix}has_background"] = True
            
            if st.session_state[f"{self.key_prefix}has_background"] and st.button("Remove Background"):
                st.session_state[f"{self.key_prefix}bg_image_data"] = None
                st.session_state[f"{self.key_prefix}has_background"] = False
                st.rerun()

        if st.session_state[f"{self.key_prefix}has_background"] and st.session_state[f"{self.key_prefix}bg_image_data"]:
            return Image.open(BytesIO(st.session_state[f"{self.key_prefix}bg_image_data"])).resize((CANVAS_WIDTH, CANVAS_HEIGHT))
        return Image.new('RGB', (CANVAS_WIDTH, CANVAS_HEIGHT), 'white')

    def _image_to_base64(self, img):
        """Converts a PIL Image to a base64 string."""
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        return base64.b64encode(buffered.getvalue()).decode()

    def _build_initial_drawing(self, background_image):
        """
        Builds the initial JSON for the canvas.
        Fix for image_to_url error by embedding the background as base64.
        """
        element_states = st.session_state[f"{self.key_prefix}element_states"]
        selected = st.session_state.get(f"{self.key_prefix}selected_element", "company_name")

        objects = []
        for elem, props in element_states.items():
            if not props.get("visible", True):
                continue

            pos = props.get("default_pos", (50, 50))
            font_size = props.get("size", 11)
            label = props.get("label", elem)
            color = props.get("color", "#000000")

            # Approximate text width for a simple layout box
            text_width = max(60, int(len(label) * (font_size * 0.6)))
            text_height = int(font_size * 1.4)

            rect_width = max(150, text_width + 20)
            rect_height = max(30, text_height + 14)

            stroke = "#FFD400" if elem == selected else "#0064FF"
            stroke_width = 3 if elem == selected else 2

            rect_obj = {
                "type": "rect",
                "left": 0,
                "top": 0,
                "width": rect_width,
                "height": rect_height,
                "rx": 4,
                "ry": 4,
                "fill": "rgba(0, 100, 255, 0.12)",
                "stroke": stroke,
                "strokeWidth": stroke_width,
                "evented": False,
                "selectable": False,
            }

            text_obj = {
                "type": "textbox",
                "text": label,
                "left": 10,
                "top": 8,
                "fontSize": font_size,
                "fill": color,
                "editable": False,
                "evented": False,
                "selectable": False,
            }

            group_obj = {
                "type": "group",
                "left": int(pos[0]),
                "top": int(pos[1]),
                "objects": [rect_obj, text_obj],
                "hasControls": True,
                "hasBorders": True,
                "selectable": True,
                "evented": True,
                "id": elem,
            }
            objects.append(group_obj)

        bg_src = f"data:image/png;base64,{self._image_to_base64(background_image)}"
        return {
            "version": "4.4.0",
            "objects": objects,
            "backgroundImage": {
                "type": "image",
                "src": bg_src,
                "left": 0,
                "top": 0
            }
        }

    def _display_live_coordinates(self):
        """Displays the live coordinates of the selected element."""
        selected = st.session_state.get(f"{self.key_prefix}selected_element", "company_name")
        pos = st.session_state[f"{self.key_prefix}element_states"][selected].get("default_pos", (0,0))
        st.caption(f"Live Position for **{ALL_PDF_ELEMENTS[selected]['label']}**: `X: {int(pos[0])}, Y: {int(pos[1])}`")

    def _display_canvas(self, initial_drawing):
        """Renders the st_canvas component, avoiding the background_image parameter."""
        try:
            return st_canvas(
                fill_color="rgba(255, 165, 0, 0.3)",  # Not used for rects, but required
                stroke_width=st.session_state[f"{self.key_prefix}stroke_width"],
                stroke_color=st.session_state[f"{self.key_prefix}stroke_color"],
                background_image=None,  # DEFINITIVE FIX: Avoid this parameter
                update_streamlit=True,
                height=CANVAS_HEIGHT,
                width=CANVAS_WIDTH,
                drawing_mode=st.session_state[f"{self.key_prefix}drawing_mode"],
                initial_drawing=initial_drawing,
                key=f"{self.key_prefix}canvas_adjuster"
            )
        except Exception as e:
            st.error(f"❌ Canvas failed to load: {e}")
            st.code(f"Traceback: {e}")
            return None

    def _process_canvas_result(self, canvas_result):
        """
        Processes canvas data. Updates positions and handles selection changes.
        This version correctly syncs state to prevent blank canvas errors.
        """
        objects = canvas_result.json_data.get("objects", [])
        active_object = canvas_result.json_data.get("active_object")
        element_states = st.session_state[f"{self.key_prefix}element_states"]
        current_selected_id = st.session_state.get(f"{self.key_prefix}selected_element")

        should_rerun = False
        newly_selected_id = None
        if active_object and active_object.get("id"):
            newly_selected_id = active_object["id"]

        # Update positions for all elements returned by the canvas
        for obj in objects:
            obj_id = obj.get("id")
            if obj_id and obj_id in element_states:
                new_x, new_y = int(obj.get("left", 0)), int(obj.get("top", 0))
                
                if st.session_state[f"{self.key_prefix}snap_to_grid"]:
                    grid_size = st.session_state[f"{self.key_prefix}grid_size"]
                    new_x = round(new_x / grid_size) * grid_size
                    new_y = round(new_y / grid_size) * grid_size

                if element_states[obj_id]["default_pos"] != (new_x, new_y):
                    element_states[obj_id]["default_pos"] = (new_x, new_y)
                    should_rerun = True

        # Check if the selection has changed
        if newly_selected_id and newly_selected_id != current_selected_id:
            st.session_state[f"{self.key_prefix}selected_element"] = newly_selected_id
            should_rerun = True

        # Only rerun if a change has actually occurred
        if should_rerun:
            st.session_state[f"{self.key_prefix}element_states"] = element_states
            self._update_history()
            st.rerun()

    def _update_history(self):
        """Updates the history stack for undo/redo functionality."""
        history = st.session_state[f"{self.key_prefix}history"]
        history_index = st.session_state[f"{self.key_prefix}history_index"]
        current_state = json.dumps(st.session_state[f"{self.key_prefix}element_states"])

        # Trim history if we're in the middle of the stack
        if history_index < len(history) - 1:
            history = history[:history_index + 1]

        history.append(current_state)
        st.session_state[f"{self.key_prefix}history"] = history
        st.session_state[f"{self.key_prefix}history_index"] = len(history) - 1

    def _undo(self):
        """Performs an undo action."""
        history_index = st.session_state[f"{self.key_prefix}history_index"]
        if history_index > 0:
            history_index -= 1
            st.session_state[f"{self.key_prefix}element_states"] = json.loads(st.session_state[f"{self.key_prefix}history"][history_index])
            st.session_state[f"{self.key_prefix}history_index"] = history_index
            st.experimental_rerun()

    def _redo(self):
        """Performs a redo action."""
        history_index = st.session_state[f"{self.key_prefix}history_index"]
        history = st.session_state[f"{self.key_prefix}history"]
        if history_index < len(history) - 1:
            history_index += 1
            st.session_state[f"{self.key_prefix}element_states"] = json.loads(history[history_index])
            st.session_state[f"{self.key_prefix}history_index"] = history_index
            st.experimental_rerun()

    def _reset_positions(self):
        """Resets all elements to their default positions."""
        for elem, props in ALL_PDF_ELEMENTS.items():
            st.session_state[f"{self.key_prefix}element_states"][elem]["default_pos"] = props["default_pos"]
        st.success("✅ All element positions have been reset.")
        st.rerun()

    def _get_layout_json_str(self):
        """Generates the layout JSON string for downloading."""
        element_states = st.session_state.get(f"{self.key_prefix}element_states", {})
        template = {
            "version": "3.2", "mode": "all_elements",
            "canvas_size": {"width": CANVAS_WIDTH, "height": CANVAS_HEIGHT},
            "pdf_size": {"width": PDF_WIDTH, "height": PDF_HEIGHT},
            "elements": {}
        }
        
        bg_data = st.session_state.get(f"{self.key_prefix}bg_image_data")
        if bg_data:
            template["background_image_base64"] = base64.b64encode(bg_data).decode()

        for elem, props in element_states.items():
            if props.get("visible", True):
                pos = props.get("default_pos", (50, 50))
                template["elements"][elem] = {
                    "label": props["label"],
                    "x_ratio": pos[0] / CANVAS_WIDTH, "y_ratio": pos[1] / CANVAS_HEIGHT,
                    "font": props.get("font", "Helvetica"), "size": props.get("size", 11),
                    "color": props.get("color", "#000000"), "visible": True
                }
        return json.dumps(template, indent=2)

    def save_all_element_settings(self):
        """Saves all element settings to the JSON layout file."""
        layout_str = self._get_layout_json_str()
        self._backup_existing_layout()
        try:
            with open(LAYOUT_FILE, "w", encoding="utf-8") as f:
                f.write(layout_str)
            st.success(f"✅ Saved layout to {LAYOUT_FILE}")
        except Exception as e:
            st.error(f"❌ Error saving layout: {e}")

    def _backup_existing_layout(self):
        """Creates a timestamped backup of the current layout file."""
        if not os.path.exists(LAYOUT_FILE): return
        os.makedirs(BACKUP_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(BACKUP_DIR, f"layout_backup_{timestamp}.json")
        try:
            shutil.copy2(LAYOUT_FILE, backup_file)
            backups = sorted([f for f in os.listdir(BACKUP_DIR) if f.startswith("layout_backup_")])
            if len(backups) > 10:
                os.remove(os.path.join(BACKUP_DIR, backups[0]))
        except Exception as e:
            st.warning(f"⚠️ Backup failed: {e}")

def main():
    """Standalone test function."""
    st.set_page_config(page_title="Interactive Canvas Adjuster", layout="wide")
    adjuster = InteractiveCanvasAdjuster(key_prefix="test_")
    adjuster.show_interactive_canvas_ui()

if __name__ == "__main__":
    main()
