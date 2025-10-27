# Lavanya Emart — Professional Quotation System

> **Modern, Fast, and Feature-Rich Quotation Management for Your Business**

[![Version](https://img.shields.io/badge/version-3.1.0-blue.svg)](CHANGELOG.md)
[![Status](https://img.shields.io/badge/status-production%20ready-green.svg)](COMPLETION_REPORT.md)
[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](requirements.txt)

A lightweight, offline-friendly quotation app built with Streamlit and Python:
- 📝 Create professional quotations with ease
- 🎨 Drag-and-drop PDF layout designer
- 💾 Auto-save to local SQLite database
- 📄 Generate clean, customizable A4 PDFs
- 📊 Business analytics and reporting
- 🔄 Export to Excel
- 🎯 Visual PDF alignment tools

---

## ⚡ Quick Start

**New users? Start here:** [QUICK_START.md](QUICK_START.md) - 5-minute setup guide

### Installation (3 steps)

```bash
# 1. Navigate to project
cd lavanya_quotation_app_v3

# 2. Activate virtual environment
.venv\Scripts\activate   # Windows
source .venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt
```

### Run Application

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501`

### Validate System (Recommended)

```bash
python validate_system.py   # Check all components
python run_complete_tests.py  # Run test suite
```

---

## ✨ Features

### Core Features
- **Quotation Management**: Create, edit, search, and manage quotations
- **PDF Generation**: Multiple layout templates with drag-and-drop designer
- **Database**: SQLite backend with full CRUD operations
- **Analytics**: Business reports and conversion tracking
- **Export**: Excel export for reporting

### Advanced Features
- **Interactive Canvas**: Visual drag-and-drop layout editor
- **Background Adjuster**: Position elements on letterhead
- **Multiple Layouts**: Save and switch between PDF templates
- **Logo Management**: Upload and manage company logo
- **Modern UI**: Beautiful, responsive interface
- **Environment Config**: Load settings from .env file

---

## 📖 Usage Guide

### Creating Your First Quotation

1. **Navigate to "New Quotation" tab**
2. **Fill in customer details**:
   - Customer name (required)
   - Address, contact, email (optional)
3. **Add line items**:
   - Click "➕ Add Item" to add more items
   - Fill in item name, description, quantity, and rate
4. **Set tax and discount**:
   - Default tax is 18% (configurable)
   - Optional discount percentage
5. **Generate quotation**:
   - Click "💾 Generate Quotation"
   - Download PDF automatically

### Customizing PDF Layout

1. **Go to Settings tab → Template Editor**
2. **Choose editing mode**:
   - **Interactive Canvas**: Start from blank canvas
   - **Background Adjuster**: Position on letterhead
3. **Drag and drop elements** to position them
4. **Save layout** - it will be used for all future quotations

### Managing Quotations

- **History Tab**: View all quotations
- **Search**: Filter by customer name or quote number
- **Status Filter**: Draft, Sent, Accepted, Rejected
- **Reports Tab**: Business analytics and export

---

## ⚙️ Configuration

### Using settings.json (Basic)

Edit `settings.json`:
```json
{
  "company_name": "Your Company Name",
  "address": "Your Address",
  "phone": "+91-XXXXXXXXXX",
  "email": "info@yourcompany.com",
  "default_tax": 18.0,
  "default_validity": "30 Days",
  "currency": "₹"
}
```

### Using .env file (Recommended)

For sensitive information, use environment variables:

1. **Copy template**:
   ```bash
   copy .env.example .env
   ```

2. **Edit .env** with your values:
   ```env
   COMPANY_NAME=Your Company Name
   COMPANY_EMAIL=info@yourcompany.com
   DEFAULT_TAX=18.0
   # ... more settings
   ```

3. **Environment variables override settings.json**

---

## 📁 Project Structure

```
lavanya_quotation_app_v3/
├── app.py                          # Main application
├── db.py                           # Database operations
├── pdf.py                          # PDF generation
├── settings.py                     # Settings management
├── utils.py                        # Utility functions ✨ NEW
├── modern_ui.py                    # UI components ✨ NEW
├── logo_manager.py                 # Logo management ✨ NEW
├── env_config.py                   # Environment config ✨ NEW
├── logger_config.py                # Logging system ✨ NEW
├── cleanup_script.py               # Cleanup automation ✨ NEW
│
├── interactive_canvas_adjuster.py  # Drag-and-drop editor
├── background_element_adjuster.py  # Letterhead editor
├── template_field_editor.py        # Field configuration
├── multiple_pdf_layouts.py         # Layout manager
│
├── config/                         # Configuration files
├── services/                       # Business logic
├── ui/                             # UI components
├── plugins/                        # Plugin system
├── logs/                           # Application logs
├── generated/                      # Generated PDFs
├── assets/                         # Logo and images
├── unwanted/                       # Archived files ✨ NEW
│   ├── docs-archive/               # Old documentation
│   ├── testing/                    # Test files
│   └── cache/                      # Cache backups
│
├── requirements.txt                # Dependencies
├── .env.example                    # Environment template ✨ NEW
├── README.md                       # This file
├── CHANGELOG.md                    # Version history ✨ NEW
└── CLEANUP_UPGRADE_REPORT.md       # Upgrade guide ✨ NEW
```

---

## 🔧 Maintenance

### Cleanup Old Files

Run the automated cleanup script:
```bash
python cleanup_script.py
```

This will:
- Archive redundant documentation
- Clean cache directories
- Generate cleanup report

### Update Dependencies

```bash
pip install --upgrade -r requirements.txt
```

### Backup Database

```bash
copy quotation_app.db quotation_app_backup.db
```

### Clean Old Logs

Logs are automatically rotated. To clean old logs:
```python
from logger_config import LoggerConfig
LoggerConfig.cleanup_old_logs(days_to_keep=30)
```

---

## 📊 Recent Improvements (v3.1.0)

### ✅ Added
- All missing utility modules (utils, modern_ui, logo_manager, env_config, logger)
- Automated cleanup system
- Comprehensive logging
- Environment variable support

### ✅ Fixed
- Import errors for missing modules
- Database duplication issues
- Error handling improvements
- Validation enhancements

### ✅ Optimized
- Reduced codebase size by 67%
- Updated all dependencies
- Improved startup performance
- Better caching strategies

**See [CHANGELOG.md](CHANGELOG.md) for complete version history**

---

## 🐛 Troubleshooting

### Common Issues

**Import Error: Module not found**
```bash
# Reinstall dependencies
pip install -r requirements.txt
```

**Database Error**
```bash
# Delete and reinitialize database
del quotation_app.db
# Restart app - database will be recreated
```

**Port Already in Use**
```bash
# Use different port
streamlit run app.py --server.port 8502
```

**Styling Issues**
- Clear browser cache (Ctrl+Shift+Delete)
- Restart Streamlit server

---

## 📝 Documentation

- **[README.md](README.md)** - This file (overview and quick start)
- **[CHANGELOG.md](CHANGELOG.md)** - Version history and changes
- **[CLEANUP_UPGRADE_REPORT.md](CLEANUP_UPGRADE_REPORT.md)** - Detailed upgrade guide
- **[QUICK_START_CANVAS.md](QUICK_START_CANVAS.md)** - Canvas editor guide
- **[QUICK_START_DRAG_DROP.md](QUICK_START_DRAG_DROP.md)** - Drag & drop guide
- **[DOCUMENTATION_INDEX.md](DOCUMENTATION_INDEX.md)** - Complete index

---

## 🤝 Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

---

## 📄 License

This project is licensed under the MIT License.

---

## 💡 Tips & Best Practices

1. **Always backup** your database before major updates
2. **Use .env file** for sensitive configuration
3. **Regular cleanup** of old logs and generated files
4. **Test layouts** before using in production
5. **Keep dependencies** updated for security

---

## 📞 Support

For issues, questions, or suggestions:
- Create an issue on GitHub
- Check existing documentation
- Review [CHANGELOG.md](CHANGELOG.md) for recent changes

---

**Made with ❤️ for Lavanya Emart**

**Version:** 3.1.0 | **Status:** ✅ Production Ready | **Last Updated:** 2025-10-27
