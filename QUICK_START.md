# ?? Quick Start Guide

**Lavanya Quotation App v3.1.0**

---

## ? 5-Minute Setup

### Step 1: Verify System (30 seconds)

```bash
# Navigate to project directory
cd "D:\test app\lavanya_quotation_app_v3"

# Run system validation
python validate_system.py
```

**Expected:** All checks should pass ?

---

### Step 2: Run Cleanup (Optional - 1 minute)

**Remove redundant virtual environments to save ~750MB:**

```bash
python remove_redundant_venvs.py
```

**Consolidate databases (if you have quotes.db):**

```bash
python consolidate_databases.py
```

---

### Step 3: Install/Update Dependencies (2 minutes)

```bash
# Activate virtual environment
.venv\Scripts\activate

# Install/update all packages
pip install --upgrade -r requirements.txt
```

---

### Step 4: Run Complete Tests (1 minute)

```bash
python run_complete_tests.py
```

**Expected:** All tests should pass ?

---

### Step 5: Start Application (30 seconds)

```bash
streamlit run app.py
```

**Application will open at:** `http://localhost:8501`

---

## ? Post-Setup Checklist

- [ ] System validation passed
- [ ] Dependencies installed
- [ ] Tests passed
- [ ] Application running
- [ ] Can create a quotation
- [ ] Can generate PDF

---

## ?? Quick Tasks

### Create Your First Quotation

1. Open app at `http://localhost:8501`
2. Go to **"New Quotation"** tab
3. Fill in customer details
4. Add line items
5. Click **"Generate Quotation"**
6. Download PDF

### Customize PDF Layout

1. Go to **"Settings"** tab
2. Click **"Template Editor"**
3. Choose **"Interactive Canvas"** or **"Background Adjuster"**
4. Drag and drop elements
5. Click **"Save Layout"**

### Upload Company Logo

1. Go to **"Settings"** tab
2. Scroll to **"Company Logo"** section
3. Click **"Choose a logo file"**
4. Upload PNG/JPG (max 5MB)
5. Click **"Save Logo"**

---

## ?? Important Files

| File | Purpose |
|------|---------|
| `app.py` | Main application |
| `settings.json` | App configuration |
| `.env` | Environment variables (create from .env.example) |
| `quotation_app.db` | Database |
| `generated/` | Generated PDFs |
| `logs/` | Application logs |

---

## ?? Common Commands

```bash
# Start application
streamlit run app.py

# Run validation
python validate_system.py

# Run tests
python run_complete_tests.py

# Clean up files
python cleanup_script.py

# View logs
cat logs/quotation_app_*.log

# Backup database
copy quotation_app.db quotation_app_backup.db
```

---

## ?? Troubleshooting

### Import Error: Module not found

```bash
pip install -r requirements.txt
```

### Port Already in Use

```bash
streamlit run app.py --server.port 8502
```

### Database Error

```bash
# Backup current database
copy quotation_app.db quotation_app_backup.db

# Delete and recreate
del quotation_app.db
streamlit run app.py
```

### Logs Show Errors

```bash
# Check error log
cat logs/quotation_app_error.log

# Or on Windows
type logs\quotation_app_error.log
```

---

## ?? Documentation

- **README.md** - Complete documentation
- **CHANGELOG.md** - Version history
- **COMPLETION_REPORT.md** - Detailed upgrade report
- **QUICK_START_CANVAS.md** - Canvas editor guide
- **QUICK_START_DRAG_DROP.md** - Drag & drop guide

---

## ?? Pro Tips

1. **Use .env for sensitive data** - Copy `.env.example` to `.env`
2. **Backup database regularly** - Use `copy` command
3. **Check logs for errors** - In `logs/` directory
4. **Clean old logs monthly** - Automatic rotation at 10MB
5. **Update dependencies quarterly** - `pip install --upgrade -r requirements.txt`

---

## ? New in v3.1.0

- ? All missing utility modules created
- ? Comprehensive logging system
- ? Environment variable support
- ? Automated cleanup tools
- ? Complete test suite
- ? Updated dependencies
- ? Streamlined documentation

---

## ?? Learning Path

### Beginner (Week 1)
1. Create quotations
2. Generate PDFs
3. View history
4. Search quotations

### Intermediate (Week 2-3)
1. Customize PDF layouts
2. Upload company logo
3. Configure settings
4. Use keyboard shortcuts

### Advanced (Month 1+)
1. Environment configuration
2. Custom templates
3. Multiple PDF layouts
4. Database management
5. Plugin system

---

## ?? Need Help?

1. Check **README.md** for detailed documentation
2. Review **CHANGELOG.md** for recent changes
3. Check `logs/` directory for error messages
4. Run `python validate_system.py` for diagnostics

---

**Ready to Go! ??**

Your system is now clean, optimized, and production-ready!

**Version:** 3.1.0
**Last Updated:** 2025-10-27
**Status:** ? Production Ready
