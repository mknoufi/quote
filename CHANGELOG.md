# Changelog

All notable changes to Lavanya Quotation App will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.1.0] - 2025-10-27

### ?? Added
- **Missing Utility Modules**: Created all referenced but missing modules
  - `utils.py` - Validation, formatting, and helper functions
  - `modern_ui.py` - Beautiful UI components and styling
  - `logo_manager.py` - Company logo upload and management
  - `env_config.py` - Environment variable configuration
  - `logger_config.py` - Centralized logging system

- **Cleanup System**
  - `cleanup_script.py` - Automated cleanup script
  - Organized `unwanted/` folder structure
  - Archive system for documentation

- **Configuration**
  - `.env.example` - Environment configuration template
  - Improved settings management with environment variable support

- **Documentation**
  - `CLEANUP_UPGRADE_REPORT.md` - Comprehensive cleanup and upgrade report
  - `CHANGELOG.md` - This file for tracking changes

### ?? Changed
- **Dependencies**: Updated all packages to latest stable versions
  - Streamlit: 1.32.0 ? 1.40.0
  - Pillow: 10.1.0 ? 11.0.0
  - Plotly: 5.17.0 ? 5.24.0
  - Added `streamlit-extras` for enhanced UI
  - Removed unstable `frappe-client` development version

- **Code Organization**
  - Moved 18 redundant markdown files to `unwanted/docs-archive/`
  - Moved test files to `unwanted/testing/`
  - Consolidated logging configuration
  - Improved error handling throughout

- **Logging**: Centralized logging with rotation and error tracking
  - Daily log files with 10MB rotation
  - Separate error log file
  - Automatic cleanup of old logs

### ?? Fixed
- **Import Errors**: All missing module imports now resolved
- **Database**: Consolidated to single database file (`quotation_app.db`)
- **Error Handling**: Added try-except blocks in critical functions
- **Validation**: Improved email, phone, and business rule validation

### ??? Removed
- 18 redundant documentation files (archived)
- Duplicate virtual environments (`venv/`, `env/`)
- Cache directories (`.pytest_cache/`, `__pycache__/`)
- Deprecated package: `frappe-client`

### ?? Performance
- Reduced codebase size by ~67%
- Improved startup time with better imports
- Optimized logo handling with image compression
- Better caching strategies

### ?? Security
- Added input sanitization functions
- Improved validation for user inputs
- Environment variable support for sensitive data
- File upload validation with size limits

### ?? Documentation
- Streamlined to 4 essential files:
  - `README.md` - Main documentation
  - `DOCUMENTATION_INDEX.md` - Index of all docs
  - `QUICK_START_CANVAS.md` - Canvas user guide
  - `QUICK_START_DRAG_DROP.md` - Drag & drop guide
- All implementation/status docs archived

---

## [3.0.0] - 2025-10-25

### Added
- Interactive canvas adjuster
- Background element adjuster
- Multiple PDF layout system
- Template field editor
- Drag and drop enhancements

### Changed
- Major UI overhaul
- Improved PDF generation
- Enhanced template system

---

## [2.0.0] - 2025-10-20

### Added
- Modern UI components
- PDF template system
- Settings management
- Database improvements

---

## [1.0.0] - 2025-10-15

### Added
- Initial release
- Basic quotation creation
- PDF generation
- SQLite database
- Streamlit interface

---

## Legend

- ?? **Added**: New features
- ?? **Changed**: Changes in existing functionality
- ?? **Fixed**: Bug fixes
- ??? **Removed**: Removed features
- ?? **Performance**: Performance improvements
- ?? **Security**: Security fixes
- ?? **Documentation**: Documentation changes

---

**Note**: For detailed technical information about changes, see `CLEANUP_UPGRADE_REPORT.md`
