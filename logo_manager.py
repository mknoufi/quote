"""
Logo Manager for Lavanya Quotation App
Handles company logo upload, storage, and display
"""
import streamlit as st
import os
from pathlib import Path
from PIL import Image
from typing import Optional


class LogoManager:
    """Manage company logo for quotations"""
    
    def __init__(self, logo_path: str = "assets/logo.png"):
        """
        Initialize logo manager
        
        Args:
            logo_path: Path to store logo file
        """
        self.logo_path = Path(logo_path)
        self.logo_dir = self.logo_path.parent
        
        # Create assets directory if it doesn't exist
        self.logo_dir.mkdir(parents=True, exist_ok=True)
    
    def upload_logo(self) -> None:
        """Display logo upload interface in settings"""
        st.markdown("#### ?? Company Logo")
        st.caption("Upload your company logo for quotations (PNG/JPG, max 5MB)")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a logo file",
            type=["png", "jpg", "jpeg"],
            key="logo_uploader",
            help="Recommended size: 300x100 pixels for best results",
            label_visibility="collapsed"
        )
        
        if uploaded_file is not None:
            # Validate file size (5MB limit)
            max_size = 5 * 1024 * 1024  # 5MB in bytes
            if uploaded_file.size > max_size:
                st.error("? File too large. Maximum size is 5MB.")
                return
            
            try:
                # Open and validate image
                img = Image.open(uploaded_file)
                
                # Display preview
                col1, col2 = st.columns([1, 2])
                with col1:
                    st.image(img, caption="Preview", use_column_width=True)
                
                with col2:
                    st.info(f"""
                    **Image Details:**
                    - Size: {img.size[0]}x{img.size[1]} pixels
                    - Format: {img.format}
                    - File size: {uploaded_file.size / 1024:.1f} KB
                    """)
                
                # Save button
                if st.button("?? Save Logo", type="primary", key="save_logo_btn"):
                    # Optimize image if too large
                    if img.size[0] > 800 or img.size[1] > 800:
                        img.thumbnail((800, 800), Image.Resampling.LANCZOS)
                        st.info("? Image resized for optimal performance")
                    
                    # Convert to RGB if necessary (for JPEG)
                    if img.mode in ('RGBA', 'LA'):
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        background.paste(img, mask=img.split()[-1])
                        img = background
                    
                    # Save logo
                    img.save(self.logo_path, format='PNG', optimize=True)
                    st.success("? Logo uploaded successfully!")
                    st.rerun()
                    
            except Exception as e:
                st.error(f"? Error processing image: {str(e)}")
                return
        
        # Display current logo if exists
        if self.logo_exists():
            st.markdown("---")
            st.markdown("**Current Logo:**")
            
            col1, col2 = st.columns([1, 2])
            
            with col1:
                st.image(str(self.logo_path), width="stretch")
            
            with col2:
                try:
                    img = Image.open(self.logo_path)
                    file_size = os.path.getsize(self.logo_path)
                    
                    st.caption(f"""
                    **Logo Info:**
                    - Size: {img.size[0]}x{img.size[1]} px
                    - File: {file_size / 1024:.1f} KB
                    - Format: {img.format}
                    """)
                except Exception:
                    pass
                
                # Remove logo button
                if st.button("??? Remove Logo", key="remove_logo_btn"):
                    if self.remove_logo():
                        st.success("? Logo removed successfully!")
                        st.rerun()
                    else:
                        st.error("? Failed to remove logo")
    
    def display_sidebar_logo(self) -> None:
        """Display logo in sidebar"""
        if self.logo_exists():
            try:
                st.sidebar.image(str(self.logo_path), width="stretch")
                st.sidebar.markdown("---")
            except Exception:
                pass  # Silently fail if logo can't be displayed
    
    def get_logo_path(self) -> Optional[str]:
        """
        Get logo file path if it exists
        
        Returns:
            Logo path as string, or None if doesn't exist
        """
        return str(self.logo_path) if self.logo_exists() else None
    
    def logo_exists(self) -> bool:
        """
        Check if logo file exists
        
        Returns:
            True if logo exists, False otherwise
        """
        return self.logo_path.exists() and self.logo_path.is_file()
    
    def remove_logo(self) -> bool:
        """
        Remove logo file
        
        Returns:
            True if removed successfully, False otherwise
        """
        try:
            if self.logo_exists():
                self.logo_path.unlink()
                return True
            return False
        except Exception:
            return False
    
    def get_logo_for_pdf(self) -> Optional[str]:
        """
        Get logo path for PDF generation
        
        Returns:
            Logo path if exists and valid, None otherwise
        """
        if self.logo_exists():
            try:
                # Verify it's a valid image
                img = Image.open(self.logo_path)
                img.close()
                return str(self.logo_path)
            except Exception:
                return None
        return None
    
    def resize_logo(self, max_width: int = 400, max_height: int = 200) -> bool:
        """
        Resize logo to fit within max dimensions
        
        Args:
            max_width: Maximum width in pixels
            max_height: Maximum height in pixels
            
        Returns:
            True if resized successfully, False otherwise
        """
        if not self.logo_exists():
            return False
        
        try:
            img = Image.open(self.logo_path)
            
            # Check if resize needed
            if img.size[0] <= max_width and img.size[1] <= max_height:
                return True  # Already within limits
            
            # Resize maintaining aspect ratio
            img.thumbnail((max_width, max_height), Image.Resampling.LANCZOS)
            
            # Save resized image
            img.save(self.logo_path, format='PNG', optimize=True)
            return True
            
        except Exception:
            return False


# Create global instance
logo_manager = LogoManager()


# Export
__all__ = ['LogoManager', 'logo_manager']
