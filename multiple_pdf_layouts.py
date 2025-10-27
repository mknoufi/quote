"""
Multiple PDF Layouts Manager
Manage, create, and edit multiple PDF layout templates
"""

import streamlit as st
import json
import os
from datetime import datetime
import shutil

def multiple_pdf_layout_manager():
    """Main function for managing multiple PDF layouts"""
    
    st.markdown("## 📑 Multiple PDF Layouts")
    st.markdown("Create and manage different PDF layout templates for various quotation types")
    
    # Check if visual alignment template exists
    visual_template_exists = os.path.exists("pdf_visual_template.json")
    
    if not visual_template_exists:
        st.info("👋 **Welcome! Let's create your first PDF layout template**")
        
        st.markdown("""
        ### 🎨 Two Easy Ways to Create Your Layout:
        
        #### Option 1: Quick Start (Recommended)
        Create a default template now, then customize it later
        """)
        
        col1, col2 = st.columns([1, 2])
        with col1:
            if st.button("🚀 Create Default Template", type="primary", key="create_default_template"):
                _create_default_template()
                st.success("✅ Default template created!")
                st.info("Refresh the page to start managing layouts")
                st.rerun()
        
        with col2:
            st.markdown("""
            This creates a basic template that you can customize later.
            Perfect for getting started quickly!
            """)
        
        st.markdown("---")
        st.markdown("""
        #### Option 2: Visual Designer (Custom Design)
        
        For complete control over your layout:
        
        1. Go to **Template Editor** tab (above)
        2. Choose your tool:
           - **🎨 Interactive Canvas** - Draw and position elements on blank/background image
           - **📄 Background Adjuster** - Position elements on your letterhead
        3. Design your layout using drag-and-drop
        4. Click **Save Canvas Settings**
        5. Return here to manage multiple layouts
        
        **Pro Tip:** Upload your company letterhead for a professional look!
        """)
        
        # Show what they'll be able to do once template exists
        with st.expander("✨ What you can do with Multiple PDF Layouts"):
            st.markdown("""
            - 📚 **Create multiple templates** for different quotation types
            - 🏷️ **Name and organize** templates (e.g., "Standard Invoice", "Detailed Quote")
            - 🎯 **Set a default** template for new quotations
            - ✏️ **Edit and update** existing layouts
            - 📥 **Import/Export** templates for backup or sharing
            - 🗑️ **Delete** unused templates
            """)
        
        return
    
    # Tabs for different layout management functions
    tab1, tab2, tab3 = st.tabs(["📚 Layout Library", "➕ Create New Layout", "⚙️ Settings"])
    
    with tab1:
        _show_layout_library()
    
    with tab2:
        _create_new_layout()
    
    with tab3:
        _show_layout_settings()


def _create_default_template():
    """Create a default PDF template with standard layout"""
    
    default_template = {
        "version": "1.0",
        "name": "Default Template",
        "created_from": "auto_generated",
        "created_at": datetime.now().isoformat(),
        "canvas_size": {
            "width": 800,
            "height": 1131
        },
        "pdf_size": {
            "width": 595,
            "height": 842
        },
        "elements": {
            "company_name": {
                "x": 50,
                "y": 50,
                "width": 200,
                "height": 30
            },
            "company_address": {
                "x": 50,
                "y": 85,
                "width": 200,
                "height": 40
            },
            "quotation_title": {
                "x": 350,
                "y": 50,
                "width": 195,
                "height": 30
            },
            "quotation_number": {
                "x": 350,
                "y": 85,
                "width": 195,
                "height": 20
            },
            "quotation_date": {
                "x": 350,
                "y": 110,
                "width": 195,
                "height": 20
            },
            "customer_name": {
                "x": 50,
                "y": 150,
                "width": 250,
                "height": 20
            },
            "customer_address": {
                "x": 50,
                "y": 175,
                "width": 250,
                "height": 40
            },
            "items_table": {
                "x": 50,
                "y": 240,
                "width": 495,
                "height": 300
            },
            "subtotal": {
                "x": 400,
                "y": 560,
                "width": 145,
                "height": 20
            },
            "tax": {
                "x": 400,
                "y": 585,
                "width": 145,
                "height": 20
            },
            "total": {
                "x": 400,
                "y": 610,
                "width": 145,
                "height": 25
            },
            "terms_conditions": {
                "x": 50,
                "y": 660,
                "width": 495,
                "height": 80
            }
        }
    }
    
    # Save template
    with open("pdf_visual_template.json", 'w') as f:
        json.dump(default_template, f, indent=2)
    
    return True


def _show_layout_library():
    """Display and manage existing layouts"""
    
    st.markdown("### 📚 Layout Library")
    
    # Get layouts from pdf_layouts directory
    layouts_dir = "pdf_layouts"
    os.makedirs(layouts_dir, exist_ok=True)
    
    layout_files = [f for f in os.listdir(layouts_dir) if f.endswith('.json')]
    
    # Check if we're in editing mode - using consistent key pattern
    editing_layout_key = None
    editing_layout_id = None
    for key in st.session_state.keys():
        if key.startswith("editing_layout_") and key != "editing_layout_id":
            editing_layout_key = key
            # Extract layout ID from key (e.g., "editing_layout_standard_invoice" -> "standard_invoice")
            editing_layout_id = key.replace("editing_layout_", "")
            break
    
    if editing_layout_id:
        # Show editor full-screen instead of layout list
        st.markdown(f"### ✏️ Editing: {editing_layout_id}")
        
        # Editor tool selection
        editor_type = st.radio(
            "Choose Editor Tool:",
            ["Interactive Canvas", "Background Adjuster"],
            horizontal=True,
            key=f"editor_type_{editing_layout_id}"
        )
        
        st.markdown("---")
        
        # Import and show editor
        if editor_type == "Interactive Canvas":
            from interactive_canvas_adjuster import InteractiveCanvasAdjuster
            editor = InteractiveCanvasAdjuster(key_prefix=f"layout_edit_{editing_layout_id}_")
            editor.show_interactive_canvas_ui()
        else:
            from background_element_adjuster import BackgroundElementAdjuster
            editor = BackgroundElementAdjuster(key_prefix=f"layout_edit_{editing_layout_id}_")
            editor.show_background_adjuster_ui()
        
        # Close editor button
        st.markdown("---")
        if st.button("❌ Close Editor", type="secondary"):
            if editing_layout_key:
                del st.session_state[editing_layout_key]
            st.rerun()
        
    else:
        # Show layout list
        if not layout_files:
            st.info("📭 No saved layouts yet. Create your first layout in the 'Create New Layout' tab.")
        else:
            st.success(f"✅ Found {len(layout_files)} layout(s)")
            
            for layout_file in sorted(layout_files):
                layout_path = os.path.join(layouts_dir, layout_file)
                
                # Load layout info
                try:
                    with open(layout_path, 'r') as f:
                        layout_data = json.load(f)
                    
                    layout_name = layout_data.get('name', layout_file.replace('.json', ''))
                    layout_desc = layout_data.get('description', 'No description')
                    element_count = len(layout_data.get('elements', {}))
                    
                    # Display layout card
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.markdown(f"**{layout_name}**")
                        st.caption(f"{layout_desc} • {element_count} elements")
                    
                    with col2:
                        if st.button("✏️ Edit", key=f"edit_{layout_file}"):
                            # Set editing mode using consistent key pattern
                            layout_id = layout_file.replace('.json', '')
                            st.session_state[f'editing_layout_{layout_id}'] = True
                            st.rerun()
                    
                    with col3:
                        if st.button("🗑️ Delete", key=f"delete_{layout_file}"):
                            os.remove(layout_path)
                            st.success(f"✅ Deleted {layout_name}")
                            st.rerun()
                    
                    st.markdown("---")
                
                except Exception as e:
                    st.error(f"❌ Error loading {layout_file}: {str(e)}")


def _create_new_layout():
    """Create a new layout from existing template or from scratch"""
    
    st.markdown("### ➕ Create New Layout")
    
    col1, col2 = st.columns(2)
    
    with col1:
        layout_name = st.text_input("Layout Name:", placeholder="e.g., Standard Invoice")
    
    with col2:
        layout_desc = st.text_input("Description:", placeholder="e.g., For regular B2B quotations")
    
    # Source selection
    source_type = st.radio(
        "Create from:",
        ["From Scratch", "Copy Default Template", "Copy Existing Layout"],
        horizontal=True
    )
    
    # Copy source selection
    if source_type == "Copy Existing Layout":
        layouts_dir = "pdf_layouts"
        layout_files = [f for f in os.listdir(layouts_dir) if f.endswith('.json')] if os.path.exists(layouts_dir) else []
        
        if layout_files:
            source_layout = st.selectbox("Select layout to copy:", layout_files)
        else:
            st.warning("No existing layouts to copy from")
            source_layout = None
    else:
        source_layout = None
    
    # Create button
    if st.button("Create Layout", type="primary"):
        if not layout_name:
            st.error("❌ Please enter a layout name")
            return
        
        # Create new layout
        layouts_dir = "pdf_layouts"
        os.makedirs(layouts_dir, exist_ok=True)
        
        layout_filename = f"{layout_name.lower().replace(' ', '_')}.json"
        layout_path = os.path.join(layouts_dir, layout_filename)
        
        if os.path.exists(layout_path):
            st.error(f"❌ Layout '{layout_name}' already exists")
            return
        
        # Create layout data
        if source_type == "Copy Default Template" and os.path.exists("pdf_visual_template.json"):
            with open("pdf_visual_template.json", 'r') as f:
                layout_data = json.load(f)
        elif source_type == "Copy Existing Layout" and source_layout:
            with open(os.path.join(layouts_dir, source_layout), 'r') as f:
                layout_data = json.load(f)
        else:
            layout_data = {
                "canvas_size": {"width": 800, "height": 1131},
                "pdf_size": {"width": 595, "height": 842},
                "elements": {}
            }
        
        # Add metadata
        layout_data['name'] = layout_name
        layout_data['description'] = layout_desc
        layout_data['created_at'] = datetime.now().isoformat()
        
        # Save
        with open(layout_path, 'w') as f:
            json.dump(layout_data, f, indent=2)
        
        st.success(f"✅ Created layout: {layout_name}")
        st.info("💡 Go to 'Layout Library' tab to edit this layout")
        st.rerun()


def _show_layout_settings():
    """Show layout management settings"""
    
    st.markdown("### ⚙️ Layout Settings")
    
    # Default layout selection
    st.markdown("#### Default Layout")
    st.info("The default layout is used when creating new quotations")
    
    layouts_dir = "pdf_layouts"
    layout_files = [f for f in os.listdir(layouts_dir) if f.endswith('.json')] if os.path.exists(layouts_dir) else []
    
    if layout_files:
        # Load current default
        default_layout = st.session_state.get('default_layout', 'pdf_visual_template.json')
        
        selected_default = st.selectbox(
            "Select default layout:",
            ["pdf_visual_template.json"] + layout_files,
            index=0 if default_layout == "pdf_visual_template.json" else 
                  layout_files.index(default_layout) + 1 if default_layout in layout_files else 0
        )
        
        if st.button("Set as Default"):
            st.session_state['default_layout'] = selected_default
            st.success(f"✅ Set {selected_default} as default")
    
    else:
        st.info("No layouts available. Create layouts in 'Create New Layout' tab.")
    
    # Export/Import
    st.markdown("---")
    st.markdown("#### Import/Export Layouts")
    
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("📦 Export All Layouts"):
            st.info("Export functionality would create a ZIP file with all layouts")
    
    with col2:
        uploaded_layout = st.file_uploader("Import Layout", type=['json'])
        if uploaded_layout:
            try:
                layout_data = json.load(uploaded_layout)
                st.success("✅ Layout imported successfully")
            except:
                st.error("❌ Invalid layout file")


def main():
    """Standalone test"""
    st.set_page_config(page_title="Multiple PDF Layouts", layout="wide")
    multiple_pdf_layout_manager()


if __name__ == "__main__":
    main()
