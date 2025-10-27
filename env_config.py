"""
Environment Configuration Manager
Loads settings from .env file and merges with settings.json
"""
import os
from typing import Dict, Any, Optional
from pathlib import Path


def load_env_config() -> Dict[str, Any]:
    """
    Load configuration from environment variables
    
    Returns:
        Dictionary with configuration from environment
    """
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        # python-dotenv not installed, use os.environ directly
        pass
    
    config = {
        # Company Information
        "company_name": os.getenv("COMPANY_NAME", ""),
        "company_address": os.getenv("COMPANY_ADDRESS", ""),
        "phone": os.getenv("COMPANY_PHONE", ""),
        "email": os.getenv("COMPANY_EMAIL", ""),
        "website": os.getenv("COMPANY_WEBSITE", ""),
        "gst_no": os.getenv("COMPANY_GST", ""),
        
        # Default Settings
        "default_validity": os.getenv("DEFAULT_VALIDITY", ""),
        "default_payment_terms": os.getenv("DEFAULT_PAYMENT_TERMS", ""),
        "currency": os.getenv("CURRENCY", ""),
        
        # Database
        "database_path": os.getenv("DATABASE_PATH", ""),
    }
    
    # Handle numeric values
    try:
        default_tax = os.getenv("DEFAULT_TAX")
        if default_tax:
            config["default_tax"] = float(default_tax)
    except (ValueError, TypeError):
        pass
    
    # Remove empty values
    config = {k: v for k, v in config.items() if v}
    
    return config


def merge_with_settings(env_config: Dict[str, Any], settings: Dict[str, Any]) -> Dict[str, Any]:
    """
    Merge environment config with settings.json
    Environment variables take precedence
    
    Args:
        env_config: Configuration from environment variables
        settings: Configuration from settings.json
        
    Returns:
        Merged configuration dictionary
    """
    merged = settings.copy()
    
    # Override with environment values (only if they exist and are not empty)
    for key, value in env_config.items():
        if value:  # Only override if env value is not empty
            merged[key] = value
    
    return merged


def create_env_example_file(output_path: str = ".env.example") -> bool:
    """
    Create .env.example file with template
    
    Args:
        output_path: Path where to create the file
        
    Returns:
        True if created successfully, False otherwise
    """
    template = """# Lavanya Emart - Environment Configuration
# Copy this file to .env and fill in your values
# DO NOT commit .env file to version control!

# =====================================
# Company Information
# =====================================
COMPANY_NAME=Your Company Name
COMPANY_ADDRESS=Your Company Address
COMPANY_PHONE=+91-XXXXXXXXXX
COMPANY_EMAIL=info@yourcompany.com
COMPANY_WEBSITE=www.yourcompany.com
COMPANY_GST=GSTIN123456789

# =====================================
# Default Settings
# =====================================
DEFAULT_TAX=18.0
DEFAULT_VALIDITY=30 Days
DEFAULT_PAYMENT_TERMS=100% Advance
CURRENCY=?

# =====================================
# Database
# =====================================
DATABASE_PATH=quotation_app.db

# =====================================
# Optional: Email Configuration (SendGrid)
# =====================================
# SENDGRID_API_KEY=your_sendgrid_api_key
# SENDGRID_FROM_EMAIL=noreply@yourcompany.com
# SENDGRID_FROM_NAME=Your Company Name

# =====================================
# Optional: Cloud Storage (AWS S3)
# =====================================
# AWS_ACCESS_KEY_ID=your_access_key
# AWS_SECRET_ACCESS_KEY=your_secret_key
# AWS_BUCKET_NAME=your_bucket_name
# AWS_REGION=ap-south-1

# =====================================
# Optional: Development Settings
# =====================================
# DEBUG=False
# LOG_LEVEL=INFO
# MAX_UPLOAD_SIZE_MB=10

# =====================================
# Optional: Security Settings
# =====================================
# SECRET_KEY=your-secret-key-here
# SESSION_TIMEOUT_MINUTES=30
# MAX_LOGIN_ATTEMPTS=5

# =====================================
# Optional: Feature Flags
# =====================================
# ENABLE_EMAIL=False
# ENABLE_CLOUD_STORAGE=False
# ENABLE_ANALYTICS=False
"""
    
    try:
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(template)
        return True
    except Exception:
        return False


def get_env_value(key: str, default: Any = None, value_type: type = str) -> Any:
    """
    Get environment variable with type conversion
    
    Args:
        key: Environment variable key
        default: Default value if not found
        value_type: Type to convert to (str, int, float, bool)
        
    Returns:
        Environment variable value or default
    """
    value = os.getenv(key)
    
    if value is None:
        return default
    
    try:
        if value_type == bool:
            return value.lower() in ('true', '1', 'yes', 'on')
        elif value_type == int:
            return int(value)
        elif value_type == float:
            return float(value)
        else:
            return str(value)
    except (ValueError, TypeError):
        return default


def validate_env_config(config: Dict[str, Any]) -> tuple[bool, list[str]]:
    """
    Validate environment configuration
    
    Args:
        config: Configuration dictionary to validate
        
    Returns:
        Tuple of (is_valid, list_of_errors)
    """
    errors = []
    
    # Check required fields (if provided, they should be valid)
    if config.get('email'):
        if '@' not in config['email']:
            errors.append("Invalid email format in COMPANY_EMAIL")
    
    if config.get('default_tax'):
        try:
            tax = float(config['default_tax'])
            if tax < 0 or tax > 100:
                errors.append("DEFAULT_TAX must be between 0 and 100")
        except (ValueError, TypeError):
            errors.append("DEFAULT_TAX must be a number")
    
    if config.get('database_path'):
        db_path = Path(config['database_path'])
        if db_path.exists() and not db_path.is_file():
            errors.append("DATABASE_PATH must be a file, not a directory")
    
    return len(errors) == 0, errors


def get_config_summary(config: Dict[str, Any]) -> str:
    """
    Get human-readable summary of configuration
    
    Args:
        config: Configuration dictionary
        
    Returns:
        Formatted summary string
    """
    summary_lines = []
    
    if config.get('company_name'):
        summary_lines.append(f"Company: {config['company_name']}")
    
    if config.get('email'):
        summary_lines.append(f"Email: {config['email']}")
    
    if config.get('default_tax'):
        summary_lines.append(f"Default Tax: {config['default_tax']}%")
    
    if config.get('currency'):
        summary_lines.append(f"Currency: {config['currency']}")
    
    if config.get('database_path'):
        summary_lines.append(f"Database: {config['database_path']}")
    
    return "\n".join(summary_lines) if summary_lines else "No configuration loaded from environment"


# Export all functions
__all__ = [
    'load_env_config',
    'merge_with_settings',
    'create_env_example_file',
    'get_env_value',
    'validate_env_config',
    'get_config_summary'
]
