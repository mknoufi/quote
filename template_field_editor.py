"""
Template Field Editor
Simple field list editor for template configuration
"""

import streamlit as st
import json
import os


def show_template_field_editor():
    """Show template field editor interface"""
    
    st.markdown("#### 📝 Field List Editor")
    st.info("💡 Configure which fields appear in your PDF quotations")
    
    # Default fields
    default_fields = {
        "company_info": {
            "company_name": {"enabled": True, "label": "Company Name"},
            "company_address": {"enabled": True, "label": "Company Address"},
            "company_contact": {"enabled": True, "label": "Contact Info"},
        },
        "quotation_info": {
            "quotation_title": {"enabled": True, "label": "Quotation Title"},
            "quotation_number": {"enabled": True, "label": "Quotation Number"},
            "quotation_date": {"enabled": True, "label": "Date"},
        },
        "customer_info": {
            "customer_name": {"enabled": True, "label": "Customer Name"},
            "customer_address": {"enabled": True, "label": "Customer Address"},
            "customer_contact": {"enabled": True, "label": "Customer Contact"},
        },
        "content": {
            "items_table": {"enabled": True, "label": "Items Table"},
            "subtotal": {"enabled": True, "label": "Subtotal"},
            "tax": {"enabled": True, "label": "Tax"},
            "total": {"enabled": True, "label": "Total"},
        },
        "footer": {
            "terms_conditions": {"enabled": True, "label": "Terms & Conditions"},
            "signature": {"enabled": False, "label": "Signature"},
            "logo": {"enabled": True, "label": "Logo"},
        }
    }
    
    # Load or use defaults
    if 'template_field_config' not in st.session_state:
        st.session_state.template_field_config = default_fields
    
    # Show field groups
    for group_name, fields in st.session_state.template_field_config.items():
        with st.expander(f"📂 {group_name.replace('_', ' ').title()}", expanded=False):
            for field_name, field_config in fields.items():
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.text(field_config['label'])
                
                with col2:
                    enabled = st.checkbox(
                        "Enable",
                        value=field_config['enabled'],
                        key=f"field_{group_name}_{field_name}",
                        label_visibility="collapsed"
                    )
                    field_config['enabled'] = enabled
    
    # Save button
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("💾 Save Field Configuration", type="primary"):
            # Save to file
            config_file = "template_field_config.json"
            with open(config_file, 'w') as f:
                json.dump(st.session_state.template_field_config, f, indent=2)
            st.success(f"✅ Field configuration saved to {config_file}")
    
    with col2:
        if st.button("🔄 Reset to Defaults"):
            st.session_state.template_field_config = default_fields
            st.success("✅ Reset to default fields")
            st.rerun()
    
    with col3:
        if st.button("📋 Show Summary"):
            enabled_count = sum(
                1 for group in st.session_state.template_field_config.values()
                for field in group.values()
                if field['enabled']
            )
            st.info(f"✅ {enabled_count} fields enabled")


def load_field_configuration():
    """Load field configuration from file"""
    config_file = "template_field_config.json"
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            return json.load(f)
    return None


if __name__ == "__main__":
    st.set_page_config(page_title="Template Field Editor", layout="wide")
    show_template_field_editor()
