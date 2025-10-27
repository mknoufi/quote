"""
Utility functions for Lavanya Quotation App
Provides validation, formatting, and helper functions
"""
import re
from typing import Tuple, List, Dict, Any
import pandas as pd
from io import BytesIO


def validate_email(email: str) -> Tuple[bool, str]:
    """
    Validate email format
    
    Args:
        email: Email address to validate
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not email or not email.strip():
        return True, ""  # Empty email is allowed
    
    # RFC 5322 simplified pattern
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    
    if re.match(pattern, email.strip()):
        return True, ""
    
    return False, "Invalid email format. Please use format: user@example.com"


def sanitize_quotation_number(qtn_no: str) -> str:
    """
    Remove invalid characters from quotation number
    Allows only alphanumeric, hyphens, and underscores
    
    Args:
        qtn_no: Raw quotation number
        
    Returns:
        Sanitized quotation number
    """
    if not qtn_no:
        return ""
    
    # Keep only alphanumeric, hyphens, and underscores
    sanitized = re.sub(r'[^\w\-]', '', qtn_no)
    
    # Remove leading/trailing hyphens
    sanitized = sanitized.strip('-_')
    
    return sanitized


def validate_business_rules(
    subtotal: float, 
    discount_pct: float, 
    tax_pct: float,
    max_discount: float = 50.0
) -> Tuple[bool, List[str]]:
    """
    Validate business rules for quotation
    
    Args:
        subtotal: Subtotal amount
        discount_pct: Discount percentage
        tax_pct: Tax percentage
        max_discount: Maximum allowed discount percentage
        
    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []
    
    # Validate discount
    if discount_pct < 0:
        errors.append("Discount cannot be negative")
    elif discount_pct > max_discount:
        errors.append(f"Discount cannot exceed {max_discount}%")
    
    # Validate tax
    if tax_pct < 0:
        errors.append("Tax cannot be negative")
    elif tax_pct > 100:
        errors.append("Tax cannot exceed 100%")
    
    # Validate subtotal
    if subtotal < 0:
        errors.append("Subtotal cannot be negative")
    
    return len(errors) == 0, errors


def export_to_excel(df: pd.DataFrame, sheet_name: str = 'Quotations') -> bytes:
    """
    Export DataFrame to Excel file (bytes)
    
    Args:
        df: Pandas DataFrame to export
        sheet_name: Name of the Excel sheet
        
    Returns:
        Excel file as bytes
    """
    output = BytesIO()
    
    try:
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name=sheet_name)
        
        return output.getvalue()
    except Exception as e:
        raise Exception(f"Failed to export to Excel: {str(e)}")


def save_deleted_item(session_state: Dict, item: Dict) -> None:
    """
    Save deleted item for undo functionality
    
    Args:
        session_state: Streamlit session state
        item: Item dictionary to save
    """
    if item:
        session_state['last_deleted_item'] = item.copy()


def restore_last_deleted_item(session_state: Dict) -> bool:
    """
    Restore last deleted item
    
    Args:
        session_state: Streamlit session state
        
    Returns:
        True if item was restored, False otherwise
    """
    if session_state.get('last_deleted_item'):
        if 'items' not in session_state:
            session_state['items'] = []
        
        session_state['items'].append(session_state['last_deleted_item'].copy())
        session_state['last_deleted_item'] = None
        return True
    
    return False


def format_currency(amount: float, currency: str = "?") -> str:
    """
    Format currency with symbol and proper formatting
    
    Args:
        amount: Amount to format
        currency: Currency symbol
        
    Returns:
        Formatted currency string
    """
    try:
        return f"{currency}{amount:,.2f}"
    except (ValueError, TypeError):
        return f"{currency}0.00"


def calculate_totals(
    items: List[Dict], 
    tax_pct: float, 
    discount_pct: float
) -> Dict[str, float]:
    """
    Calculate all financial totals
    
    Args:
        items: List of item dictionaries with 'qty' and 'rate' keys
        tax_pct: Tax percentage
        discount_pct: Discount percentage
        
    Returns:
        Dictionary with subtotal, tax_amount, discount_amount, grand_total
    """
    try:
        # Calculate subtotal
        subtotal = sum(
            float(item.get('qty', 0)) * float(item.get('rate', 0)) 
            for item in items
        )
        
        # Calculate tax
        tax_amount = subtotal * float(tax_pct) / 100.0
        
        # Calculate discount
        discount_amount = subtotal * float(discount_pct) / 100.0
        
        # Calculate grand total
        grand_total = subtotal + tax_amount - discount_amount
        
        return {
            'subtotal': round(subtotal, 2),
            'tax_amount': round(tax_amount, 2),
            'discount_amount': round(discount_amount, 2),
            'grand_total': round(grand_total, 2)
        }
    except (ValueError, TypeError, KeyError) as e:
        # Return zeros if calculation fails
        return {
            'subtotal': 0.0,
            'tax_amount': 0.0,
            'discount_amount': 0.0,
            'grand_total': 0.0
        }


def validate_phone_number(phone: str, country_code: str = "+91") -> Tuple[bool, str]:
    """
    Validate phone number format
    
    Args:
        phone: Phone number to validate
        country_code: Default country code
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    if not phone or not phone.strip():
        return True, ""  # Empty phone is allowed
    
    # Remove spaces and hyphens
    clean_phone = re.sub(r'[\s\-()]', '', phone)
    
    # Check if it's a valid Indian mobile number
    if country_code == "+91":
        # Indian mobile: 10 digits starting with 6-9
        pattern = r'^(\+91)?[6-9]\d{9}$'
        if re.match(pattern, clean_phone):
            return True, ""
    else:
        # Generic validation: 7-15 digits
        if clean_phone.isdigit() and 7 <= len(clean_phone) <= 15:
            return True, ""
    
    return False, f"Invalid phone number format for {country_code}"


def generate_quotation_number(prefix: str = "QTN", date_format: str = "%Y%m%d") -> str:
    """
    Generate next quotation number
    
    Args:
        prefix: Quotation number prefix
        date_format: Date format for quotation number
        
    Returns:
        Generated quotation number
    """
    from datetime import datetime
    
    date_str = datetime.now().strftime(date_format)
    
    # Try to get next sequence number from database
    try:
        from db import get_next_sequence_number
        seq = get_next_sequence_number()
        return f"{prefix}-{date_str}-{seq:03d}"
    except (ImportError, Exception):
        # Fallback to simple increment
        return f"{prefix}-{date_str}-001"


def clean_text(text: str, max_length: int = None) -> str:
    """
    Clean and sanitize text input
    
    Args:
        text: Text to clean
        max_length: Maximum length (None for no limit)
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove extra whitespace
    cleaned = ' '.join(text.split())
    
    # Truncate if needed
    if max_length and len(cleaned) > max_length:
        cleaned = cleaned[:max_length].strip()
    
    return cleaned


# Export all functions
__all__ = [
    'validate_email',
    'sanitize_quotation_number',
    'validate_business_rules',
    'export_to_excel',
    'save_deleted_item',
    'restore_last_deleted_item',
    'format_currency',
    'calculate_totals',
    'validate_phone_number',
    'generate_quotation_number',
    'clean_text'
]
