"""
Template PDF Integration
Integrates custom templates with PDF generation
"""

import os
import json
import io
from typing import Tuple, Optional, Dict, Any


class TemplatePDFIntegration:
    """Handles template integration for PDF generation"""
    
    def __init__(self):
        self.template_file = os.path.join("data", "pdf_templates", "pdf_visual_template.json")
        self.preview_image = os.path.join("data", "pdf_templates", "template_preview.png")
        self.layout_export = os.path.join("data", "pdf_templates", "exported_layout.json")
        
    def get_template_for_pdf(self) -> Tuple[Optional[Dict], Optional[Dict]]:
        """
        Get template and fields for PDF generation
        
        Returns:
            Tuple of (template_data, fields_data)
        """
        template = None
        fields = None
        
        # Load visual template if exists
        if os.path.exists(self.template_file):
            try:
                with open(self.template_file, 'r') as f:
                    template = json.load(f)
            except Exception as e:
                print(f"Error loading template: {e}")
        
        # Load field configuration if exists
        field_config_file = os.path.join("data", "pdf_templates", "template_field_config.json")
        if os.path.exists(field_config_file):
            try:
                with open(field_config_file, 'r') as f:
                    fields = json.load(f)
            except Exception as e:
                print(f"Error loading fields: {e}")
        
        return template, fields
    
    def has_custom_template(self) -> bool:
        """Check if a custom template exists"""
        return os.path.exists(self.template_file)
    
    def save_uploaded_layout(self, uploaded_file) -> Tuple[bool, str]:
        """
        Save uploaded layout file
        
        Args:
            uploaded_file: Streamlit uploaded file object
            
        Returns:
            Tuple of (success, message)
        """
        try:
            if uploaded_file is None:
                return False, "No file uploaded"
            
            # Read and validate JSON
            content = uploaded_file.read()
            layout_data = json.loads(content)
            
            # Save to template file
            with open(self.template_file, 'w') as f:
                json.dump(layout_data, f, indent=2)
            
            return True, f"✅ Layout uploaded successfully to {self.template_file}"
            
        except json.JSONDecodeError:
            return False, "❌ Invalid JSON file"
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def save_preview_image(self, uploaded_image) -> Tuple[bool, str]:
        """
        Save uploaded preview image
        
        Args:
            uploaded_image: Streamlit uploaded file object
            
        Returns:
            Tuple of (success, message)
        """
        try:
            if uploaded_image is None:
                return False, "No image uploaded"
            
            # Save image
            with open(self.preview_image, 'wb') as f:
                f.write(uploaded_image.read())
            
            return True, f"✅ Preview image saved to {self.preview_image}"
            
        except Exception as e:
            return False, f"❌ Error: {str(e)}"
    
    def export_layout_bytes(self) -> bytes:
        """
        Export current layout as bytes for download
        
        Returns:
            JSON bytes of current layout
        """
        try:
            if os.path.exists(self.template_file):
                with open(self.template_file, 'r') as f:
                    layout_data = json.load(f)
                return json.dumps(layout_data, indent=2).encode('utf-8')
            else:
                # Return empty template
                empty_template = {
                    "canvas_size": {"width": 800, "height": 1131},
                    "pdf_size": {"width": 595, "height": 842},
                    "elements": {}
                }
                return json.dumps(empty_template, indent=2).encode('utf-8')
        except Exception as e:
            print(f"Error exporting layout: {e}")
            return b"{}"
    
    def get_template_data(self) -> Optional[Dict[str, Any]]:
        """Get the current template data"""
        if os.path.exists(self.template_file):
            try:
                with open(self.template_file, 'r') as f:
                    return json.load(f)
            except:
                return None
        return None
    
    def delete_template(self) -> bool:
        """Delete the current template"""
        try:
            if os.path.exists(self.template_file):
                os.remove(self.template_file)
                return True
            return False
        except:
            return False


# Create singleton instance
template_pdf_integration = TemplatePDFIntegration()


if __name__ == "__main__":
    # Test functionality
    integration = TemplatePDFIntegration()
    
    print(f"Has custom template: {integration.has_custom_template()}")
    template, fields = integration.get_template_for_pdf()
    print(f"Template loaded: {template is not None}")
    print(f"Fields loaded: {fields is not None}")
