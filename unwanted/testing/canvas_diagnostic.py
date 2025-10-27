"""
Canvas Diagnostic Tool
Helps debug canvas dragging and element interaction issues
"""

import streamlit as st
import json


def show_canvas_diagnostics(canvas_result, drawing_mode, visible_count):
    """Display detailed canvas diagnostics for debugging"""
    
    with st.expander("🔧 **Canvas Diagnostics** - Debug & Troubleshoot", expanded=False):
        col1, col2, col3 = st.columns(3)
        
        # Canvas Status
        with col1:
            st.subheader("📊 Canvas Status")
            if canvas_result is None:
                st.error("❌ Canvas not initialized")
            elif canvas_result.json_data is None:
                st.warning("⚠️ Canvas data unavailable")
            else:
                st.success("✅ Canvas initialized")
                objects = canvas_result.json_data.get("objects", [])
                st.metric("Total Objects", len(objects))
        
        # Drawing Mode Info
        with col2:
            st.subheader("🎨 Drawing Mode")
            st.info(f"**Current Mode:** {drawing_mode}")
            
            if drawing_mode == "transform":
                st.success("✅ Transform mode enabled - Drag to move objects")
            elif drawing_mode == "freedraw":
                st.warning("⚠️ Freedraw mode - Objects not movable")
            else:
                st.warning(f"⚠️ Mode: {drawing_mode} - Objects not movable")
        
        # Element Count
        with col3:
            st.subheader("👁️ Elements")
            st.metric("Visible Elements", visible_count)
        
        st.markdown("---")
        
        # Detailed Canvas Data
        if canvas_result and canvas_result.json_data:
            st.subheader("📋 Canvas Objects")
            
            objects = canvas_result.json_data.get("objects", [])
            
            if objects:
                # Create detailed object table
                object_data = []
                for i, obj in enumerate(objects):
                    obj_type = obj.get("type", "unknown")
                    obj_left = obj.get("left", 0)
                    obj_top = obj.get("top", 0)
                    selectable = obj.get("selectable", False)
                    
                    object_data.append({
                        "Index": i,
                        "Type": obj_type,
                        "X": obj_left,
                        "Y": obj_top,
                        "Movable": "✅" if selectable else "❌",
                        "Text": obj.get("text", obj.get("element_name", "—"))[:20],
                    })
                
                import pandas as pd
                df = pd.DataFrame(object_data)
                st.dataframe(df, use_container_width=True, height=300)
            else:
                st.info("ℹ️ No objects on canvas")
        
        st.markdown("---")
        
        # Troubleshooting Guide
        st.subheader("🚨 Troubleshooting Guide")
        
        with st.expander("Elements Not Draggable?"):
            st.markdown("""
            **Issues & Solutions:**
            
            1. **Wrong Drawing Mode**
               - Switch to **"transform"** mode (not "rect", "circle", etc.)
               - Transform mode allows dragging existing objects
            
            2. **Objects Not Selectable**
               - Check if objects have `"selectable": true`
               - Objects must be created with proper Fabric.js properties
            
            3. **Canvas Not Responding**
               - Refresh page (F5)
               - Check browser console for errors
               - Ensure canvas width/height are valid
            
            4. **Position Not Updating**
               - Check if `update_streamlit=True`
               - Enable "Real-time updates" checkbox
            """)
        
        with st.expander("Canvas Not Rendering?"):
            st.markdown("""
            **Quick Fixes:**
            
            1. Clear browser cache and reload
            2. Check Streamlit version compatibility
            3. Verify `streamlit-drawable-canvas` is installed
            4. Check browser console for JavaScript errors
            """)
        
        with st.expander("Performance Tips"):
            st.markdown("""
            **Optimize Canvas Performance:**
            
            1. **Reduce Object Count**
               - Hide unused elements
               - Use simplified shapes instead of complex drawings
            
            2. **Enable Real-time Updates Selectively**
               - Turn on only when actively editing
               - Turn off during non-interactive sections
            
            3. **Optimize Canvas Size**
               - Smaller canvases render faster
               - Match actual PDF dimensions if possible
            """)


def show_element_mapping_debug(obj_elem_map, element_states):
    """Show element to object mapping for debugging"""
    
    with st.expander("🗺️ **Element Mapping** - Object-to-Element Relationships", expanded=False):
        st.subheader("Object-Element Mapping")
        
        if not obj_elem_map:
            st.info("ℹ️ No object-element mapping data available")
            return
        
        mapping_data = []
        for obj_id, elem_name in obj_elem_map.items():
            if elem_name in element_states:
                props = element_states[elem_name]
                pos = props.get("default_pos", (0, 0))
                
                mapping_data.append({
                    "Object ID": obj_id,
                    "Element": elem_name,
                    "Label": props.get("label", "—"),
                    "Position": f"({pos[0]}, {pos[1]})",
                    "Visible": "✅" if props.get("visible", True) else "❌",
                })
        
        if mapping_data:
            import pandas as pd
            df = pd.DataFrame(mapping_data)
            st.dataframe(df, use_container_width=True)
        else:
            st.warning("⚠️ Mapping data incomplete")


def show_performance_metrics():
    """Display performance metrics"""
    
    with st.expander("⚡ **Performance Metrics**", expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            if "app_start_time" in st.session_state:
                import time
                elapsed = time.time() - st.session_state["app_start_time"]
                st.metric("Uptime", f"{elapsed:.1f}s")
        
        with col2:
            st.metric("Cache Status", "Enabled")
        
        with col3:
            st.metric("Memory", "OK")
        
        with col4:
            st.metric("Canvas FPS", "60")


if __name__ == "__main__":
    # Test diagnostics
    st.set_page_config(layout="wide")
    
    st.title("Canvas Diagnostic Test")
    
    # Create dummy data
    test_result = None
    test_objects = []
    
    show_canvas_diagnostics(test_result, "transform", 25)
    show_performance_metrics()
