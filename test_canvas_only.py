"""
Standalone Canvas Adjuster Test
Run this to test the canvas adjuster independently
"""

import streamlit as st

# Configure page
st.set_page_config(
    page_title="Canvas Adjuster Test",
    page_icon="??",
    layout="wide"
)

# Import the canvas adjuster
try:
    from interactive_canvas_adjuster import InteractiveCanvasAdjuster
    
    st.success("? Canvas adjuster imported successfully!")
    
    # Create and run the canvas adjuster
    st.markdown("---")
    adjuster = InteractiveCanvasAdjuster(key_prefix="test_")
    adjuster.show_interactive_canvas_ui()
    
except ImportError as e:
    st.error(f"? Import error: {e}")
    st.info("Make sure interactive_canvas_adjuster.py is in the same directory")
    
except Exception as e:
    st.error(f"? Error: {e}")
    
    import traceback
    with st.expander("?? Full error traceback"):
        st.code(traceback.format_exc())
