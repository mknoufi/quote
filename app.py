"""
Final Optimized Quotation System
- Clean white background
- Ultra-fast performance
- Enhanced validation and security
- Export to Excel
- Environment variable support
"""

import streamlit as st
import os
import json
from datetime import datetime
import sqlite3
import pandas as pd
from num2words import num2words
import time

# Altair removed - not used in current implementation

# 🧹 Cleanup handler - Clear cache and temp files on startup
try:
    from cleanup_handler import CleanupHandler
    CleanupHandler.init_app_startup()
except ImportError:
    pass  # Cleanup handler optional

# Import utility functions
try:
    from utils import (
        validate_email,
        sanitize_quotation_number,
        validate_business_rules,
        export_to_excel,
        restore_last_deleted_item,
        save_deleted_item,
        format_currency,
        calculate_totals
    )
    HAS_UTILS = True
except ImportError:
    HAS_UTILS = False

# Import environment config
try:
    from env_config import load_env_config, merge_with_settings
    HAS_ENV_CONFIG = True
except ImportError:
    HAS_ENV_CONFIG = False

# Enhanced features removed - not used in current implementation

# Import modern components (optional)
try:
    from modern_ui import modern_ui
    from logo_manager import logo_manager
    from modern_pdf_generator import modern_pdf_generator, ModernPDFGenerator
    from pdf_settings import pdf_settings_manager
    HAS_MODERN_FEATURES = True
except ImportError:
    HAS_MODERN_FEATURES = False

# Import multiple PDF layouts (separate from modern features)
try:
    from multiple_pdf_layouts import multiple_pdf_layout_manager
    HAS_MULTIPLE_LAYOUTS = True
except ImportError:
    HAS_MULTIPLE_LAYOUTS = False

# Template integration
try:
    from template_pdf_integration import template_pdf_integration
    HAS_TEMPLATE_INTEGRATION = True
except ImportError:
    HAS_TEMPLATE_INTEGRATION = False

# PDF Alignment System integration
try:
    from pdf_alignment_system_integration import pdf_alignment_system
    HAS_PDF_ALIGNMENT_SYSTEM = True
except ImportError:
    HAS_PDF_ALIGNMENT_SYSTEM = False

# Page config - must be first
st.set_page_config(
    page_title="Quotation System",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Accessibility helper script to add aria labels and titles on Streamlit-generated controls
ACCESSIBILITY_SCRIPT = """
<script>
if (!window.__streamlitAccessibilityEnhancer) {
  window.__streamlitAccessibilityEnhancer = true;
  (function () {
    const setAccessibleAttributes = () => {
      const stepDownButtons = document.querySelectorAll('button[data-testid="stNumberInputStepDown"]');
      stepDownButtons.forEach((btn) => {
        if (!btn.getAttribute('aria-label')) {
          btn.setAttribute('aria-label', 'Decrease value');
          btn.setAttribute('title', 'Decrease value');
        }
      });

      const stepUpButtons = document.querySelectorAll('button[data-testid="stNumberInputStepUp"]');
      stepUpButtons.forEach((btn) => {
        if (!btn.getAttribute('aria-label')) {
          btn.setAttribute('aria-label', 'Increase value');
          btn.setAttribute('title', 'Increase value');
        }
      });

      const headerButtons = document.querySelectorAll('button[data-testid="stBaseButton-headerNoPadding"]');
      headerButtons.forEach((btn) => {
        if (!btn.getAttribute('aria-label') || btn.getAttribute('aria-label') === '') {
          const text = (btn.textContent || '').trim();
          btn.setAttribute('aria-label', text || 'Toggle section');
          btn.setAttribute('title', text || 'Toggle section');
        }
      });

      const fields = document.querySelectorAll('input, textarea, select');
      fields.forEach((field) => {
        if (!field.id) {
          field.id = 'field-' + Math.random().toString(36).slice(2);
        }

        if (!field.getAttribute('aria-label')) {
          let labelText = '';

          const labelElement = field.closest('label') || document.querySelector(`label[for="${field.id}"]`);
          if (labelElement) {
            labelText = (labelElement.textContent || '').trim();
          }

          if (!labelText) {
            labelText = field.getAttribute('placeholder') || field.getAttribute('name') || 'Form field';
          }

          field.setAttribute('aria-label', labelText);
        }
      });

      document.querySelectorAll('[aria-expanded]').forEach((el) => {
        const role = el.getAttribute('role');
        if (!role || (role !== 'button' && role !== 'tab' && role !== 'treeitem')) {
          el.removeAttribute('aria-expanded');
        }
      });
    };

    const observer = new MutationObserver(() => setAccessibleAttributes());
    observer.observe(document.body, { childList: true, subtree: true });

    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', setAccessibleAttributes);
    } else {
      setAccessibleAttributes();
    }
  })();
}
</script>
"""

# Apply modern styling
if HAS_MODERN_FEATURES:
    st.markdown(modern_ui.get_modern_css(), unsafe_allow_html=True)
else:
    # Fallback styling
    st.markdown(
        """
    <style>
    .stApp {
        background: white;
        font-family: system-ui, -apple-system, sans-serif;
    }
    .stButton > button {
        background: #007bff;
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.5rem 1rem;
        font-weight: 500;
    }
    </style>
    """,
        unsafe_allow_html=True,
    )

st.markdown(ACCESSIBILITY_SCRIPT, unsafe_allow_html=True)

# Import core functions
try:
    from db import (
        init_db,
        insert_quote,
        list_quotes,
        get_quote,
        update_quote_status,
        get_conn,
        quote_exists,
        search_quotes,
    )
    from pdf import build_pdf
    from settings import load_settings, save_settings
except ImportError:
    st.error("Core modules not found. Please ensure db.py, pdf.py, and settings.py are available.")
    st.stop()

# Constants
DATE_FORMAT = "%d-%m-%Y"
GENERATED_DIR = "generated"
os.makedirs(GENERATED_DIR, exist_ok=True)

# Load configuration (merge environment variables with settings.json)
cfg = load_settings()
if HAS_ENV_CONFIG:
    env_cfg = load_env_config()
    cfg = merge_with_settings(env_cfg, cfg)

CURRENCY = cfg.get("currency", "₹")

# Initialize database
init_db()

# Initialize session state
if 'items' not in st.session_state:
    st.session_state['items'] = [{"item": "", "description": "", "qty": 1.0, "rate": 0.0}]

if 'app_start_time' not in st.session_state:
    st.session_state['app_start_time'] = time.time()

if 'last_deleted_item' not in st.session_state:
    st.session_state['last_deleted_item'] = None

# Enhanced features initialization removed - not used

# Initialize template fields
if 'template_fields' not in st.session_state:
    st.session_state['template_fields'] = []

# Fast dashboard stats
@st.cache_data(ttl=60)
def get_dashboard_stats():
    """Get dashboard statistics with fast caching."""
    try:
        with get_conn() as conn:
            # Check if table exists
            table_check = conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name='quotations'"
            ).fetchone()

            if not table_check:
                return {'total_quotes': 0, 'draft_count': 0, 'sent_count': 0, 'accepted_count': 0, 'total_value': 0}

            # Single optimized query
            query = """
            SELECT
                COUNT(*) as total_quotes,
                SUM(CASE WHEN status = 'Draft' THEN 1 ELSE 0 END) as draft_count,
                SUM(CASE WHEN status = 'Sent' THEN 1 ELSE 0 END) as sent_count,
                SUM(CASE WHEN status = 'Accepted' THEN 1 ELSE 0 END) as accepted_count,
                COALESCE(SUM(grand_total), 0) as total_value
            FROM quotations
            """

            result = conn.execute(query).fetchone()

            return {
                'total_quotes': result[0] or 0,
                'draft_count': result[1] or 0,
                'sent_count': result[2] or 0,
                'accepted_count': result[3] or 0,
                'total_value': result[4] or 0
            }
    except Exception:
        return {'total_quotes': 0, 'draft_count': 0, 'sent_count': 0, 'accepted_count': 0, 'total_value': 0}

# Popup functionality
def show_popup(title: str, content_func, key: str):
    """Show popup modal window."""
    if st.session_state.get(f"show_{key}"):
        st.markdown(
            """
        <div style="
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.5);
            z-index: 999;
        "></div>
        """,
            unsafe_allow_html=True,
        )

        with st.container():
            if not st.session_state.get(f"_shown_{key}"):
                st.markdown(f"### {title}")
                st.session_state[f"_shown_{key}"] = True
            content_func()

            if st.button("❌ Close", key=f"close_{key}"):
                st.session_state[f"show_{key}"] = False


def resolve_template_selection(cfg, payload):
    """Return (template, fields) honoring template mode configuration."""
    mode = cfg.get("template_mode", "auto")
    if not HAS_TEMPLATE_INTEGRATION:
        return None, None
    template, fields = template_pdf_integration.get_template_for_pdf()
    has_custom = bool(template and fields)
    if mode == "custom":
        return (template, fields) if has_custom else (None, None)
    if mode == "default":
        return None, None
    # auto fallback
    return (template, fields) if has_custom else (None, None)

# Modern header with logo
if HAS_MODERN_FEATURES:
    logo_manager.display_sidebar_logo()
    modern_ui.create_modern_header(
        "📋 Lavanya Emart",
        "Professional Quotation Management System"
    )
else:
    st.title("📋 Lavanya Emart - Quotation System")
    st.markdown("**Professional Quotation Management System**")

# Layout Status Indicator in Sidebar
st.sidebar.markdown("---")
st.sidebar.markdown("### 📐 Current Layout")
if os.path.exists("pdf_visual_template.json"):
    try:
        with open("pdf_visual_template.json", "r", encoding="utf-8") as f:
            layout_data = json.load(f)
        created_from = layout_data.get("created_from", "unknown")
        created_at = layout_data.get("created_at", "")
        if created_at:
            from datetime import datetime
            dt = datetime.fromisoformat(created_at)
            time_str = dt.strftime("%b %d, %I:%M %p")
        else:
            time_str = "Recently"
        
        st.sidebar.success("✅ Custom Layout Active")
        st.sidebar.caption(f"📍 From: {created_from}")
        st.sidebar.caption(f"🕒 Updated: {time_str}")
        
        if st.sidebar.button("🔄 Reset to Basic PDF", key="sidebar_reset_layout"):
            try:
                os.remove("pdf_visual_template.json")
                st.sidebar.success("Layout reset!")
                st.rerun()
            except Exception as e:
                st.sidebar.error(f"Error: {e}")
    except Exception:
        st.sidebar.warning("⚠️ Layout file error")
else:
    st.sidebar.info("ℹ️ Using Basic PDF")
    st.sidebar.caption("💡 Create custom layout in Settings")
st.sidebar.markdown("---")

# Dashboard metrics
stats = get_dashboard_stats()

col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

with col1:
    st.metric("Total Quotes", stats['total_quotes'])

with col2:
    st.metric("Draft", stats['draft_count'])

with col3:
    st.metric("Sent", stats['sent_count'])

with col4:
    st.metric("Total Value", f"{CURRENCY}{stats['total_value']:,.0f}")

# Welcome message for new users
if stats['total_quotes'] == 0:
    if HAS_MODERN_FEATURES:
        modern_ui.create_info_card(
            "Welcome to Lavanya Emart!",
            "Start by creating your first professional quotation below. Our system will guide you through each step.",
            "🎉"
        )
    else:
        st.info("🎉 **Welcome!** Start by creating your first quotation below.")

st.markdown("---")

# Enhanced tabs
tab_new, tab_history, tab_reports, tab_alignment, tab_settings = st.tabs([
    "➕ New Quotation",
    "📋 History",
    "📊 Reports",
    "🎯 PDF Alignment",
    "⚙️ Settings"
])

# If a component requested staying on Alignment after a rerun, try to reselect it via a small JS nudge.
if st.session_state.get("stay_on_alignment"):
        st.session_state["stay_on_alignment"] = False
        st.markdown(
                """
                <script>
                window.addEventListener('load', () => {
                    try {
                        const tabs = Array.from(document.querySelectorAll('[role="tab"], [data-baseweb="tab"]'));
                        const match = tabs.find(el => (el.textContent || '').includes('PDF Alignment'));
                        if (match) { match.click(); }
                    } catch (e) { /* ignore */ }
                });
                </script>
                """,
                unsafe_allow_html=True
        )

with tab_new:
    if HAS_MODERN_FEATURES:
        modern_ui.create_modern_header("📝 Create New Quotation", "Fill in the details below to generate a professional quotation")
    else:
        st.subheader("📝 Create New Quotation")

    # Progress indicator
    progress_col1, progress_col2, progress_col3 = st.columns([1, 1, 1])
    with progress_col1:
        st.markdown("**Step 1:** Customer Details")
    with progress_col2:
        st.markdown("**Step 2:** Line Items")
    with progress_col3:
        st.markdown("**Step 3:** Generate & Send")

    st.markdown("---")

    col1, col2 = st.columns([2, 1])

    with col1:
        st.markdown("#### Customer Details")
        customer_name = st.text_input("Customer Name *", placeholder="Enter customer name", key="customer_name")
        customer_address = st.text_area("Address", height=80, placeholder="Enter customer address", key="customer_address")
        customer_contact = st.text_input("Contact", placeholder="Phone/Email", key="customer_contact")
        customer_email = st.text_input("Email", placeholder="customer@email.com", key="customer_email")

        # Validate email in real-time
        if customer_email and HAS_UTILS:
            is_valid, error_msg = validate_email(customer_email)
            if not is_valid:
                st.error(f"❌ {error_msg}")

    with col2:
        st.markdown("#### Quotation Details")
        if 'generated_qtn_no' not in st.session_state:
            try:
                from db import generate_next_qtn_no
                st.session_state['generated_qtn_no'] = generate_next_qtn_no()
            except Exception:
                st.session_state['generated_qtn_no'] = f"QTN-{datetime.now().strftime('%Y%m%d')}-001"

        qtn_no_raw = st.text_input("Quotation No *", value=st.session_state['generated_qtn_no'], key="qtn_no_input")
        # Sanitize quotation number
        if HAS_UTILS:
            qtn_no = sanitize_quotation_number(qtn_no_raw)
            if qtn_no != qtn_no_raw:
                st.info(f"✓ Auto-formatted to: {qtn_no}")
        else:
            qtn_no = qtn_no_raw

        qtn_date = st.date_input("Date", value=datetime.now().date(), key="qtn_date")
        validity = st.text_input("Validity", value=cfg.get("default_validity", "30 Days"), key="validity")
        payment_terms = st.text_input("Payment Terms", value=cfg.get("default_payment_terms", "100% Advance"), key="payment_terms")

    st.markdown("#### Line Items")

    # Restore deleted item button
    if HAS_UTILS and st.session_state.get('last_deleted_item'):
        if st.button("↩️ Restore Last Deleted Item", key="restore_deleted_item"):
            if restore_last_deleted_item(st.session_state):
                st.success("✅ Item restored!")
                st.rerun()

    # Add item button
    col_add, col_spacer = st.columns([1, 3])
    with col_add:
        if st.button("➕ Add Item", key="add_item_button"):
            st.session_state['items'].append({"item": "", "description": "", "qty": 1.0, "rate": 0.0})
            st.rerun()

    # Item headers
    header_col1, header_col2, header_col3, header_col4, header_col5 = st.columns([2, 3, 1, 1.5, 0.5])
    with header_col1:
        st.markdown("**Item Name***")
    with header_col2:
        st.markdown("**Description**")
    with header_col3:
        st.markdown("**Qty**")
    with header_col4:
        st.markdown(f"**Rate ({CURRENCY})**")
    with header_col5:
        st.markdown("**Action**")

    st.markdown("---")

    items_data = []
    for i, item in enumerate(st.session_state['items']):
        col_item, col_desc, col_qty, col_rate, col_del = st.columns([2, 3, 1, 1.5, 0.5])

        with col_item:
            item['item'] = st.text_input(
                "Item",
                value=item['item'],
                key=f"item_{i}",
                label_visibility="collapsed",
                placeholder="Enter item name"
            )

        with col_desc:
            item['description'] = st.text_input(
                "Description",
                value=item['description'],
                key=f"desc_{i}",
                label_visibility="collapsed",
                placeholder="Item description (optional)"
            )

        with col_qty:
            item['qty'] = st.number_input(
                "Qty",
                value=float(item['qty']),
                min_value=0.1,
                step=1.0,
                key=f"qty_{i}",
                label_visibility="collapsed",
                format="%.1f"
            )

        with col_rate:
            item['rate'] = st.number_input(
                "Rate",
                value=float(item['rate']),
                min_value=0.0,
                step=0.01,
                key=f"rate_{i}",
                label_visibility="collapsed",
                format="%.2f"
            )

        with col_del:
            if st.button("🗑️", key=f"del_{i}") and len(st.session_state['items']) > 1:
                if HAS_UTILS:
                    save_deleted_item(st.session_state, item)
                st.session_state['items'].pop(i)
                st.rerun()

        # Calculate total
        item['total'] = item['qty'] * item['rate']
        items_data.append([item['item'], item['description'], item['qty'], item['rate'], item['total']])

    # Items summary
    if items_data:
        df_items = pd.DataFrame(items_data, columns=['Item', 'Description', 'Qty', 'Rate', 'Total'])
        df_items['Rate'] = df_items['Rate'].apply(lambda x: f"{CURRENCY}{x:,.2f}")
        df_items['Total'] = df_items['Total'].apply(lambda x: f"{CURRENCY}{x:,.2f}")

        st.markdown("#### Items Summary")
        st.dataframe(
            df_items,
            column_config={
                'Item': st.column_config.TextColumn('Item Name', width='medium'),
                'Description': st.column_config.TextColumn('Description', width='large'),
                'Qty': st.column_config.NumberColumn('Quantity', format='%.1f'),
                'Rate': st.column_config.TextColumn('Rate'),
                'Total': st.column_config.TextColumn('Total')
            }
        )

    # Financial Summary
    st.markdown("#### Financial Summary")
    
    # Layout Preview Info
    st.markdown("---")
    st.markdown("#### 📐 PDF Layout Preview")
    if os.path.exists("pdf_visual_template.json"):
        try:
            with open("pdf_visual_template.json", "r", encoding="utf-8") as f:
                layout_preview = json.load(f)
            created_from = layout_preview.get("created_from", "drag-and-drop")
            fields_count = len(layout_preview.get("fields", []))
            
            col_prev1, col_prev2 = st.columns([3, 1])
            with col_prev1:
                st.success(f"✅ Custom Layout Active - {fields_count} positioned elements")
                st.caption(f"📍 Created from: {created_from}")
            with col_prev2:
                if st.button("🔄 Use Basic", key="reset_layout_preview", help="Remove custom layout and use basic PDF"):
                    try:
                        os.remove("pdf_visual_template.json")
                        st.success("Switched to basic PDF!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error: {e}")
        except Exception:
            st.warning("⚠️ Layout file error - will use basic PDF")
    else:
        st.info("ℹ️ Using Basic PDF Layout")
        st.caption("💡 Create custom layout: Settings → Interactive Canvas Adjuster")
    st.markdown("---")
    
    col_calc1, col_calc2, col_calc3 = st.columns([1, 1, 1])

    with col_calc1:
        tax_pct = st.number_input(
            "Tax %",
            value=float(cfg.get("default_tax", 18.0) or 18.0),
            min_value=0.0,
            max_value=100.0,
            step=0.1,
            help="GST or other applicable taxes",
            key="tax_pct"
        )

    with col_calc2:
        discount_pct = st.number_input(
            "Discount %",
            value=0.0,
            min_value=0.0,
            max_value=100.0,
            step=0.1,
            help="Discount percentage (max 50%)",
            key="discount_pct"
        )

    # Calculate totals using utility if available
    if HAS_UTILS:
        totals = calculate_totals(st.session_state['items'], tax_pct, discount_pct)
        subtotal = totals['subtotal']
        tax_amount = totals['tax_amount']
        discount_amount = totals['discount_amount']
        grand_total = totals['grand_total']
    else:
        subtotal = sum(item['total'] for item in st.session_state['items'])
        tax_amount = subtotal * tax_pct / 100
        discount_amount = subtotal * discount_pct / 100
        grand_total = subtotal + tax_amount - discount_amount

    st.markdown(f"**Subtotal: {CURRENCY}{subtotal:,.2f}**")
    st.caption(f"Tax Amount: {CURRENCY}{tax_amount:,.2f}")
    st.caption(f"Discount Amount: {CURRENCY}{discount_amount:,.2f}")

    with col_calc3:
        if HAS_MODERN_FEATURES:
            modern_ui.create_metric_card("Grand Total", f"{CURRENCY}{grand_total:,.2f}", color="success")
        else:
            st.metric("Grand Total", f"{CURRENCY}{grand_total:,.2f}")

    # Generate quotation
    if st.button("💾 Generate Quotation", type="primary", key="generate_quotation_button"):
        validation_errors = []

        # Basic validation
        if not customer_name:
            validation_errors.append("Customer name is required")
        if not qtn_no:
            validation_errors.append("Quotation number is required")
        if not any(item['item'].strip() for item in st.session_state['items']):
            validation_errors.append("At least one item must be added")

        # Email validation
        if customer_email and HAS_UTILS:
            is_valid, error_msg = validate_email(customer_email)
            if not is_valid:
                validation_errors.append(error_msg)

        # Business rules validation
        if HAS_UTILS:
            rules_valid, rules_errors = validate_business_rules(subtotal, discount_pct, tax_pct)
            if not rules_valid:
                validation_errors.extend(rules_errors)

        # Check duplicate quotation number
        try:
            if quote_exists(qtn_no):
                validation_errors.append(f"Quotation number '{qtn_no}' already exists")
        except Exception:
            pass

        if validation_errors:
            st.error("**Please fix the following issues:**")
            for error in validation_errors:
                st.error(f"• {error}")
        else:
            try:
                # Save quotation
                amount_words = num2words(int(grand_total), lang='en_IN').title() + " Rupees Only"

                payload = {
                    "qtn_no": qtn_no,
                    "customer_name": customer_name,
                    "customer_address": customer_address,
                    "customer_contact": customer_contact,
                    "qtn_date": qtn_date.strftime(DATE_FORMAT),
                    "validity": validity,
                    "payment_terms": payment_terms,
                    "items": st.session_state['items'],
                    "sub_total": subtotal,
                    "tax_pct": tax_pct,
                    "tax_amount": tax_amount,
                    "discount_pct": discount_pct,
                    "discount_amount": discount_amount,
                    "grand_total": grand_total,
                    "amount_in_words": amount_words,
                }

                try:
                    qid = insert_quote(payload)
                except ValueError as ve:
                    st.error(str(ve))
                    st.stop()

                # Generate PDF
                pdf_name = f"Quotation_{qtn_no}_{qid}.pdf"
                pdf_path = os.path.join(GENERATED_DIR, pdf_name)

                # SIMPLIFIED: Use ONE default layout (updated by drag-and-drop tools)
                # pdf_visual_template.json is updated when you save in:
                # - Interactive Canvas Adjuster
                # - Background Element Adjuster
                
                if os.path.exists("pdf_visual_template.json"):
                    try:
                        # Load default layout created by drag-and-drop tools
                        with open("pdf_visual_template.json", "r", encoding="utf-8") as f:
                            default_layout = json.load(f)
                        
                        # Convert template format: elements dict → fields list
                        # Canvas adjuster uses "elements": {name: {x, y, w, h}}
                        # PDF generator expects "fields": [{field_key, left_ratio, top_ratio, width_ratio, height_ratio}, ...]
                        
                        if "elements" in default_layout and default_layout["elements"]:
                            # Get PDF dimensions from template
                            pdf_size = default_layout.get("pdf_size", {})
                            pdf_width = pdf_size.get("width", 595)  # A4 width in points
                            pdf_height = pdf_size.get("height", 842)  # A4 height in points
                            
                            # Map user-friendly names to PDF field keys
                            field_name_mapping = {
                                "company_name": "company_name",
                                "company_address": "company_address",
                                "company_contact": "company_contact",
                                "quotation_title": "quotation_title",
                                "quotation_number": "qtn_no",
                                "quotation_date": "qtn_date",
                                "customer_name": "customer_name",
                                "customer_address": "customer_address",
                                "customer_contact": "customer_contact",
                                "items_table": "items_table",
                                "subtotal": "sub_total",
                                "sub_total": "sub_total",
                                "tax": "tax_amount",
                                "tax_amount": "tax_amount",
                                "total": "grand_total",
                                "grand_total": "grand_total",
                                "terms_conditions": "payment_terms",
                                "payment_terms": "payment_terms",
                                "signature": "signature",
                                "logo": "company_logo",
                                "company_logo": "company_logo",
                                "watermark": "watermark",
                                "amount_in_words": "amount_in_words",
                                "validity": "validity",
                                "discount": "discount_amount",
                                "discount_amount": "discount_amount"
                            }
                            
                            # Convert elements dict to fields list with ratios
                            layout_fields = []
                            for field_name, coords in default_layout["elements"].items():
                                # Convert absolute coordinates to ratios (0.0 - 1.0)
                                x = coords.get("x", 0)
                                y = coords.get("y", 0)
                                width = coords.get("width", 100)
                                height = coords.get("height", 20)
                                
                                # Map to PDF field key
                                pdf_field_key = field_name_mapping.get(field_name, field_name)
                                
                                layout_fields.append({
                                    "field_key": pdf_field_key,
                                    "left_ratio": x / pdf_width,
                                    "top_ratio": y / pdf_height,
                                    "width_ratio": width / pdf_width,
                                    "height_ratio": height / pdf_height,
                                    "font_size": 10,
                                    "align": "left"
                                })
                            
                            # Use custom layout
                            build_pdf(pdf_path, cfg, payload, currency_symbol=CURRENCY,
                                    template=default_layout, template_fields=layout_fields)
                            st.success(f"✅ **Quotation #{qid} created with your custom layout!**")
                            created_from = default_layout.get("created_from", "drag-and-drop")
                            st.info(f"💡 Layout source: {created_from} ({len(layout_fields)} elements)")
                            
                        elif "fields" in default_layout and default_layout["fields"]:
                            # Already in correct format (legacy support)
                            layout_fields = default_layout.get("fields", [])
                            build_pdf(pdf_path, cfg, payload, currency_symbol=CURRENCY,
                                    template=default_layout, template_fields=layout_fields)
                            st.success(f"✅ **Quotation #{qid} created with your custom layout!**")
                            
                        else:
                            # No valid layout data, use basic PDF
                            build_pdf(pdf_path, cfg, payload, currency_symbol=CURRENCY)
                            st.success(f"✅ **Quotation #{qid} created successfully!**")
                            st.info("ℹ️ Using default layout (no custom template found)")
                    
                    except Exception as e:
                        # Layout file error, use basic PDF
                        build_pdf(pdf_path, cfg, payload, currency_symbol=CURRENCY)
                        st.warning(f"Layout error (using basic PDF): {str(e)}")
                        st.success(f"✅ **Quotation #{qid} created successfully!**")
                
                else:
                    # No layout file, use basic PDF
                    build_pdf(pdf_path, cfg, payload, currency_symbol=CURRENCY)
                    st.success(f"✅ **Quotation #{qid} created successfully!**")
                    st.info("💡 Tip: Use Settings → Interactive Canvas Adjuster to create custom layouts!")

                # Download button
                with open(pdf_path, "rb") as f:
                    st.download_button(
                        "📥 Download PDF",
                        f,
                        file_name=pdf_name,
                        mime="application/pdf",
                    )

                # Clear cache
                st.cache_data.clear()

            except Exception as e:
                st.error(f"Error creating quotation: {str(e)}")

with tab_history:
    if HAS_MODERN_FEATURES:
        modern_ui.create_modern_header("📋 Quotation History", "View and manage all your quotations")
    else:
        st.subheader("📋 Quotation History")

    # Search and filters
    col_search, col_filter, col_refresh = st.columns([2, 1, 1])

    with col_search:
        search_term = st.text_input("🔍 Search", placeholder="Search by customer or quote number...", key="search_quotations")

    with col_filter:
        status_filter = st.selectbox("Status", ["All", "Draft", "Sent", "Accepted", "Rejected"], key="status_filter")

    with col_refresh:
        if st.button("🔄 Refresh", key="refresh_quotations_list"):
            st.cache_data.clear()
            st.rerun()

    try:
        rows = search_quotes(term=search_term, status=status_filter if status_filter != "All" else None, limit=1000)
        if not rows:
            st.info("📝 No quotations found. Create your first quotation!")
        else:
            display_df = pd.DataFrame(rows, columns=["id", "qtn_no", "qtn_date", "customer_name", "grand_total", "status", "created_at", "template_id"])
            display_df['grand_total'] = display_df['grand_total'].apply(lambda x: f"{CURRENCY}{x:,.2f}" if pd.notna(x) else f"{CURRENCY}0.00")
            display_subset = display_df[['id', 'qtn_no', 'customer_name', 'qtn_date', 'grand_total', 'status']].copy()
            st.dataframe(
                display_subset,
                column_config={
                    'id': st.column_config.NumberColumn('ID', width='small'),
                    'qtn_no': 'Quote #',
                    'customer_name': 'Customer',
                    'qtn_date': 'Date',
                    'grand_total': 'Amount',
                    'status': 'Status'
                },
                hide_index=True
            )
    except Exception as e:
        st.error(f"Error loading history: {e}")

with tab_reports:
    st.subheader("📊 Business Reports")

    try:
        rows = list_quotes(1000)
        if rows:
            df = pd.DataFrame(rows, columns=["ID", "QTN No", "Date", "Customer", "Grand Total", "Status", "Created", "TemplateId"])

            # Quick stats
            col1, col2, col3, col4 = st.columns([1, 1, 1, 1])

            with col1:
                st.metric("Total Quotes", len(df))

            with col2:
                total_revenue = df['Grand Total'].sum()
                st.metric("Total Revenue", f"{CURRENCY}{total_revenue:,.2f}")

            with col3:
                accepted = len(df[df['Status'].astype(str).str.lower() == 'accepted'])
                st.metric("Accepted", accepted)

            with col4:
                conversion_rate = (accepted / len(df)) * 100 if len(df) > 0 else 0
                st.metric("Conversion Rate", f"{conversion_rate:.1f}%")

            # Export to Excel
            if HAS_UTILS:
                st.markdown("---")
                export_df = df[['QTN No', 'Date', 'Customer', 'Grand Total', 'Status']].copy()
                excel_bytes = export_to_excel(export_df)
                st.download_button(
                    "📥 Export to Excel",
                    data=excel_bytes,
                    file_name=f"quotations_export_{datetime.now().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

            # Status distribution
            st.markdown("#### Status Distribution")
            status_counts = df['Status'].value_counts()
            st.bar_chart(status_counts)

        else:
            st.info("📊 No data available for reports.")
    except Exception as e:
        st.error(f"Error loading reports: {str(e)}")

with tab_alignment:
    st.subheader("🎯 PDF Visual Alignment System")

    # Import PDF alignment system
    try:
        from pdf_alignment_system_integration import pdf_alignment_system

        # Try to load each component separately to isolate the error
        try:
            pdf_alignment_system.show_pdf_alignment_system()
        except Exception as component_error:
            st.error(f"Error in PDF alignment system component: {component_error}")
            import traceback
            st.code(traceback.format_exc())

    except ImportError as e:
        st.info("ℹ️ **PDF Alignment System** (Advanced Tool) - Not Installed")
        
        st.success("""
        ✅ **You already have working PDF layout tools!**
        
        Use the **Template Editor** tab above to design your layouts:
        - 🎨 **Interactive Canvas** - Drag & drop elements on blank/background canvas
        - 📄 **Background Element Adjuster** - Position elements on letterhead
        - 📝 **Field List Editor** - Configure which fields to show
        
        These tools provide the same functionality as the PDF Alignment System.
        """)
        
        with st.expander("ℹ️ About PDF Alignment System (Optional Advanced Tool)"):
            st.markdown("""
            The **PDF Alignment System** is an optional advanced tool that requires:
            - `pdf_alignment_system_integration.py`
            - `pdf_visual_alignment_tool.py`
            - `enhanced_letterhead_manager.py`
            - `realtime_pdf_preview.py`
            - `precise_positioning_controls.py`
            
            **Note:** You don't need this - your existing tools are fully functional!
            """)
    except Exception as e:
        st.error(f"Error loading PDF Alignment System: {e}")
        st.info("Please check the system logs for more details.")

with tab_settings:
    st.subheader("⚙️ System Settings")

    # Show environment config status
    if HAS_ENV_CONFIG:
        st.info("✅ Environment variables loaded from .env file")

    # Template Status
    if HAS_TEMPLATE_INTEGRATION:
        if template_pdf_integration.has_custom_template():
            st.success("✅ **Custom Template Active**")
        else:
            st.info("ℹ️ **Default Template**")

    # Logo upload
    if HAS_MODERN_FEATURES:
        st.markdown("---")
        logo_manager.upload_logo()
        st.markdown("---")

    # Layout Management
    if HAS_TEMPLATE_INTEGRATION:
        st.markdown("### 📥 Layout Management")

        # Check if upload just completed
        if st.session_state.get('layout_upload_success'):
            st.success("✅ Template layout uploaded successfully!")
            st.cache_data.clear()
            st.session_state['layout_upload_success'] = False

        if st.session_state.get('preview_upload_success'):
            st.success("✅ Preview image uploaded successfully!")
            st.cache_data.clear()
            st.session_state['preview_upload_success'] = False

        col_import_json, col_import_bg, col_export = st.columns([1, 1, 1])
        with col_import_json:
            uploaded_layout = st.file_uploader("Upload Layout JSON", type=["json"], key="layout_json_import", 
                                                help="Max 5MB. Only .json files allowed.")
            if uploaded_layout is not None:
                # Validate file before processing
                from config.file_paths import (validate_file_extension, validate_file_size, 
                                              ALLOWED_JSON_EXTENSIONS, MAX_JSON_SIZE_BYTES)
                
                if not validate_file_extension(uploaded_layout.name, ALLOWED_JSON_EXTENSIONS):
                    st.error("❌ Invalid file type. Only .json files are allowed.")
                elif not validate_file_size(uploaded_layout.size, MAX_JSON_SIZE_BYTES):
                    st.error(f"❌ File too large. Maximum size is {MAX_JSON_SIZE_BYTES / (1024*1024):.1f}MB.")
                else:
                    ok, msg = template_pdf_integration.save_uploaded_layout(uploaded_layout)
                    if ok:
                        st.session_state['layout_upload_success'] = True
                    else:
                        st.error(msg)
                        st.session_state['layout_upload_success'] = False

        with col_import_bg:
            uploaded_bg = st.file_uploader("Upload Preview Image", type=["png", "jpg", "jpeg"], key="layout_bg_import",
                                          help="Max 10MB. Supported: PNG, JPG, JPEG")
            if uploaded_bg is not None:
                # Validate file before processing
                from config.file_paths import (validate_file_extension, validate_file_size, 
                                              ALLOWED_IMAGE_EXTENSIONS, MAX_IMAGE_SIZE_BYTES)
                
                if not validate_file_extension(uploaded_bg.name, ALLOWED_IMAGE_EXTENSIONS):
                    st.error("❌ Invalid file type. Only image files are allowed.")
                elif not validate_file_size(uploaded_bg.size, MAX_IMAGE_SIZE_BYTES):
                    st.error(f"❌ File too large. Maximum size is {MAX_IMAGE_SIZE_BYTES / (1024*1024):.1f}MB.")
                else:
                    ok, msg = template_pdf_integration.save_preview_image(uploaded_bg)
                    if ok:
                        st.session_state['preview_upload_success'] = True
                    else:
                        st.error(msg)
                        st.session_state['preview_upload_success'] = False

        with col_export:
            st.download_button(
                "📤 Export Layout",
                data=template_pdf_integration.export_layout_bytes() if HAS_TEMPLATE_INTEGRATION else b"",
                file_name=f"layout_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )

        st.markdown("---")

        # Enhanced Template Field Editor with Drag-and-Drop
        st.markdown("### 🎨 Template Editor")
        
        # Check if layout editor is active
        editing_in_layouts = any(st.session_state.get(f"editing_layout_{key}", False) for key in st.session_state.keys() if key.startswith("editing_layout_"))
        
        if editing_in_layouts:
            st.info("ℹ️ Template editor is disabled while editing a layout below. Close the layout editor to use this.")
        else:
            # Add tabs for different editing modes
            editor_tab1, editor_tab2 = st.tabs(["📝 Field List Editor", "🖱️ Drag & Drop Canvas"])
            
            with editor_tab1:
                st.markdown("*Configure template fields with element selection*")
                try:
                    from template_field_editor import show_template_field_editor
                    show_template_field_editor()
                except ImportError:
                    st.warning("Template field editor not available")
                except Exception as e:
                    st.error(f"Error loading field editor: {str(e)}")
            
            with editor_tab2:
                st.markdown("*Visual drag-and-drop template editor*")
                st.info("💡 **Quick Tip**: This editor lets you visually position template fields by dragging them on a canvas.")
                
                # Option to choose which drag-and-drop tool to use
                drag_tool = st.radio(
                    "Choose editing tool:",
                    ["🎨 Interactive Canvas (Blank)", "📄 Background Element Adjuster (Letterhead)"],
                    key="template_drag_tool"
                )
                
                if "Interactive Canvas" in drag_tool:
                    try:
                        from interactive_canvas_adjuster import InteractiveCanvasAdjuster
                        st.markdown("#### 🎨 Interactive Canvas Adjuster")
                        st.markdown("Position template fields on a blank canvas with drag-and-drop")
                        adjuster = InteractiveCanvasAdjuster(key_prefix="template_editor_")
                        adjuster.show_interactive_canvas_ui()
                    except ImportError:
                        st.warning("Interactive Canvas Adjuster not available")
                    except Exception as e:
                        st.error(f"Error loading canvas adjuster: {str(e)}")
                else:
                    try:
                        from background_element_adjuster import BackgroundElementAdjuster
                        st.markdown("#### 📄 Background Element Adjuster")
                        st.markdown("Position template fields on your letterhead background")
                        adjuster = BackgroundElementAdjuster(key_prefix="template_editor_")
                        adjuster.show_background_adjuster_ui()
                    except ImportError:
                        st.warning("Background Element Adjuster not available")
                    except Exception as e:
                        st.error(f"Error loading background adjuster: {str(e)}")

        st.markdown("---")

    # Multiple PDF Layout Manager
    st.markdown("### 📐 Multiple PDF Layouts")
    st.markdown("*Create and manage multiple PDF layout templates*")
    
    if HAS_MULTIPLE_LAYOUTS:
        try:
            multiple_pdf_layout_manager()
        except Exception as e:
            st.error(f"Error loading layout manager: {str(e)}")
    else:
        st.warning("⚠️ Multiple PDF Layouts feature not available - module not found")

    st.markdown("---")

    # Settings form
    with st.form("settings_form"):
        st.markdown("#### Company Information")

        col1, col2 = st.columns([1, 1])

        with col1:
            company_name = st.text_input("Company Name", value=cfg.get("company_name", ""), key="settings_company_name")
            phone = st.text_input("Phone", value=cfg.get("phone", ""), key="settings_phone")
            address = st.text_area("Address", value=cfg.get("address", ""), key="settings_address")

        with col2:
            email = st.text_input("Email", value=cfg.get("email", ""), key="settings_email")
            website = st.text_input("Website", value=cfg.get("website", ""), key="settings_website")
            gst_no = st.text_input("GST Number", value=cfg.get("gst_no", ""), key="settings_gst_no")

        st.markdown("#### Default Settings")

        col3, col4 = st.columns([1, 1])

        with col3:
            default_validity = st.text_input("Default Validity", value=cfg.get("default_validity", "30 Days"), key="settings_default_validity")
            default_payment_terms = st.text_input("Default Payment Terms", value=cfg.get("default_payment_terms", "100% Advance"), key="settings_default_payment_terms")

        with col4:
            default_tax = st.number_input("Default Tax %", value=float(cfg.get("default_tax", 18.0) or 18.0), key="settings_default_tax")

        if st.form_submit_button("💾 Save Settings", type="primary"):
            cfg.update({
                "company_name": company_name,
                "phone": phone,
                "address": address,
                "email": email,
                "website": website,
                "gst_no": gst_no,
                "default_validity": default_validity,
                "default_payment_terms": default_payment_terms,
                "default_tax": default_tax,
            })

            save_settings(cfg)
            st.success("✅ Settings saved successfully!")
            st.info("💡 Tip: Use .env file for sensitive credentials (see .env.example)")

# Sidebar
with st.sidebar:
    st.markdown("### 🚀 Quick Actions")

    if st.button("📝 New Quote", key="sidebar_new_quote"):
        st.session_state['items'] = [{"item": "", "description": "", "qty": 1.0, "rate": 0.0}]
        st.rerun()

    # System status
    st.markdown("### 📈 System Status")

    uptime = time.time() - st.session_state.app_start_time
    st.metric("Uptime", f"{uptime/60:.1f}m")
    st.metric("Cache", "Active")

    # Show features status
    st.markdown("### 🔧 Features")
    st.caption(f"✅ Utils: {'Yes' if HAS_UTILS else 'No'}")
    st.caption(f"✅ Env Config: {'Yes' if HAS_ENV_CONFIG else 'No'}")
    st.caption(f"✅ Templates: {'Yes' if HAS_TEMPLATE_INTEGRATION else 'No'}")
    st.caption(f"🎯 PDF Alignment: {'Yes' if HAS_PDF_ALIGNMENT_SYSTEM else 'No'}")

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #6c757d; padding: 1rem;'>"
    "Lavanya Emart Quotation System | Optimized for Speed & Performance"
    "</div>",
    unsafe_allow_html=True
)
