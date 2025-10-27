"""
Centralized file path configuration for security and maintainability.
All file paths, allowed extensions, and size limits are defined here.
"""
import os
from pathlib import Path

# Base directories
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
GENERATED_DIR = BASE_DIR / "generated"
TEMPLATES_DIR = DATA_DIR / "pdf_templates"
BACKUPS_DIR = DATA_DIR / "backups"
LAYOUTS_DIR = DATA_DIR / "layouts"

# Ensure directories exist
for directory in [DATA_DIR, GENERATED_DIR, TEMPLATES_DIR, BACKUPS_DIR, LAYOUTS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Template files
TEMPLATE_FILE = TEMPLATES_DIR / "pdf_visual_template.json"
FIELD_CONFIG_FILE = TEMPLATES_DIR / "template_field_config.json"
PREVIEW_IMAGE_FILE = TEMPLATES_DIR / "template_preview.png"
LAYOUT_EXPORT_FILE = TEMPLATES_DIR / "exported_layout.json"

# Legacy file (for backward compatibility)
LEGACY_TEMPLATE_FILE = BASE_DIR / "pdf_visual_template.json"

# File upload constraints
ALLOWED_IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".bmp"}
ALLOWED_JSON_EXTENSIONS = {".json"}
MAX_IMAGE_SIZE_MB = 10
MAX_JSON_SIZE_MB = 5
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024
MAX_JSON_SIZE_BYTES = MAX_JSON_SIZE_MB * 1024 * 1024

# Database
DB_FILE = DATA_DIR / "quotations.db"


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal and other security issues.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename safe for file system operations
    """
    # Remove any path components
    filename = os.path.basename(filename)
    
    # Replace dangerous characters
    dangerous_chars = ['..', '/', '\\', ':', '*', '?', '"', '<', '>', '|', '\0']
    for char in dangerous_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    if len(filename) > 255:
        name, ext = os.path.splitext(filename)
        filename = name[:255-len(ext)] + ext
    
    return filename


def validate_file_extension(filename: str, allowed_extensions: set) -> bool:
    """
    Validate file extension against allowed list.
    
    Args:
        filename: File name to validate
        allowed_extensions: Set of allowed extensions (e.g., {'.png', '.jpg'})
        
    Returns:
        True if extension is allowed, False otherwise
    """
    ext = os.path.splitext(filename)[1].lower()
    return ext in allowed_extensions


def validate_file_size(file_size: int, max_size: int) -> bool:
    """
    Validate file size against maximum allowed.
    
    Args:
        file_size: Size in bytes
        max_size: Maximum allowed size in bytes
        
    Returns:
        True if size is acceptable, False otherwise
    """
    return 0 < file_size <= max_size


def get_safe_path(base_dir: Path, filename: str) -> Path:
    """
    Get a safe file path by sanitizing filename and ensuring it's within base directory.
    
    Args:
        base_dir: Base directory path
        filename: Filename to sanitize
        
    Returns:
        Safe Path object
        
    Raises:
        ValueError: If resulting path is outside base directory
    """
    safe_filename = sanitize_filename(filename)
    full_path = (base_dir / safe_filename).resolve()
    
    # Ensure the resolved path is within base_dir
    if not str(full_path).startswith(str(base_dir.resolve())):
        raise ValueError(f"Path traversal detected: {filename}")
    
    return full_path
