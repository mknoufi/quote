"""
Streamlit Canvas Compatibility Fix
Handles compatibility issues between streamlit-drawable-canvas and Streamlit versions
"""

import streamlit as st
from typing import Optional
import base64
from io import BytesIO
from PIL import Image


class CanvasCompatibilityHelper:
    """Helper class to handle canvas compatibility issues"""
    
    @staticmethod
    def get_streamlit_version() -> tuple:
        """Get Streamlit version as tuple"""
        try:
            import streamlit
            version_str = streamlit.__version__
            version_parts = version_str.split('.')
            return tuple(int(p) for p in version_parts[:2])
        except Exception:
            return (0, 0)
    
    @staticmethod
    def image_to_base64(img: Image.Image) -> str:
        """
        Convert PIL Image to base64 string
        Replacement for deprecated st_image.image_to_url
        
        Args:
            img: PIL Image object
            
        Returns:
            Base64 encoded image string
        """
        buffered = BytesIO()
        img.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode()
        return f"data:image/png;base64,{img_str}"
    
    @staticmethod
    def check_canvas_compatibility() -> tuple[bool, str]:
        """
        Check if streamlit-drawable-canvas is compatible with current Streamlit version
        
        Returns:
            Tuple of (is_compatible, message)
        """
        st_version = CanvasCompatibilityHelper.get_streamlit_version()
        
        try:
            import streamlit_drawable_canvas
            canvas_version = streamlit_drawable_canvas.__version__
        except ImportError:
            return False, "streamlit-drawable-canvas not installed"
        except AttributeError:
            canvas_version = "unknown"
        
        # Check compatibility
        # streamlit-drawable-canvas works best with Streamlit < 1.32.0
        if st_version >= (1, 32):
            return False, f"Streamlit {st_version[0]}.{st_version[1]} not fully compatible with streamlit-drawable-canvas. Recommend Streamlit < 1.32.0"
        
        return True, f"Compatible: Streamlit {st_version[0]}.{st_version[1]}, Canvas {canvas_version}"
    
    @staticmethod
    def show_compatibility_warning():
        """Display compatibility warning if needed"""
        is_compatible, message = CanvasCompatibilityHelper.check_canvas_compatibility()
        
        if not is_compatible:
            st.warning(f"""
            ?? **Canvas Compatibility Issue**
            
            {message}
            
            **Solutions:**
            1. **Recommended:** Downgrade Streamlit:
               ```bash
               pip install 'streamlit>=1.28.0,<1.32.0'
               ```
            
            2. **Alternative:** Use the fallback number input method below
            
            3. **Wait:** An update to streamlit-drawable-canvas may be available soon
            """)
        else:
            st.success(f"? Canvas Compatibility: {message}")
    
    @staticmethod
    def patch_streamlit_image():
        """
        Monkey patch to fix image_to_url compatibility issue
        This is a temporary workaround
        """
        try:
            import streamlit.elements.image as st_image
            
            # Check if image_to_url already exists
            if not hasattr(st_image, 'image_to_url'):
                # Add our compatibility function
                st_image.image_to_url = CanvasCompatibilityHelper.image_to_base64
                return True, "Compatibility patch applied"
            
            return True, "No patch needed"
        except Exception as e:
            return False, f"Patch failed: {str(e)}"


# Auto-apply patch on import
try:
    success, msg = CanvasCompatibilityHelper.patch_streamlit_image()
    if success:
        print(f"[Canvas Compatibility] {msg}")
except Exception as e:
    print(f"[Canvas Compatibility] Warning: {e}")


__all__ = ['CanvasCompatibilityHelper']
