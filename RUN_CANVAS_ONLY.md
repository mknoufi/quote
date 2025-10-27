# ?? RUN CANVAS ONLY - QUICK GUIDE

**File:** `test_canvas_only.py`  
**Status:** ? Ready to use

---

## ?? **HOW TO RUN**

### Method 1: Command Line
```sh
streamlit run test_canvas_only.py
```

### Method 2: PowerShell (Windows)
```powershell
cd "D:\test app\lavanya_quotation_app_v3"
streamlit run test_canvas_only.py
```

---

## ?? **ACCESS**

**Local URL:** http://localhost:8501  
**Network URL:** http://192.168.1.41:8501

Open either URL in your browser to see the canvas!

---

## ?? **WHAT YOU'LL SEE**

The standalone canvas adjuster with:
- ? Element visibility controls
- ? Element styling (font, size, color)
- ? Drag & drop canvas
- ? Background image upload
- ? Drawing tools
- ? Save/Reset buttons
- ? PDF preview option

---

## ?? **TESTING CHECKLIST**

- [ ] **Canvas loads** - White canvas appears
- [ ] **Elements visible** - Element boxes shown
- [ ] **Drag works** - Can move elements in transform mode
- [ ] **Undo/Redo** - Buttons appear after dragging
- [ ] **Save layout** - No errors when saving
- [ ] **Background upload** - Can upload image
- [ ] **No errors** - Check terminal for errors

---

## ?? **TROUBLESHOOTING**

### Canvas doesn't show?
```
1. Check terminal for errors
2. Refresh browser (F5)
3. Check Streamlit version: python -c "import streamlit; print(streamlit.__version__)"
   Should be: 1.32.0
```

### Elements won't drag?
```
1. Make sure drawing mode is "transform"
2. Check if elements are locked
3. Try clicking directly on element boxes
```

### Comparison error returns?
```
1. Check interactive_canvas_adjuster.py line ~605
2. Ensure fix is applied (float conversion)
3. Restart Streamlit
```

---

## ?? **CURRENT STATUS**

```
File:              test_canvas_only.py
Status:            ? Created
Dependencies:      ? All installed
Streamlit:         1.32.0 ?
Canvas:            0.9.3 ?
Comparison Fix:    ? Applied
Ready to Run:      ? YES
```

---

## ?? **STOP THE SERVER**

Press **Ctrl+C** in the terminal where it's running

---

## ?? **FILES INVOLVED**

- `test_canvas_only.py` - Standalone test script
- `interactive_canvas_adjuster.py` - Canvas adjuster (fixed)
- `drag_drop_enhancer.py` - Drag & drop features (optional)
- `canvas_diagnostic.py` - Diagnostics (optional)

---

## ? **VERIFICATION**

After running, check:

1. **Terminal output:**
   - Should say "You can now view your Streamlit app"
   - No error messages
   - No comparison errors

2. **Browser:**
   - Canvas interface loads
   - Elements are visible
   - Can interact with controls

3. **Functionality:**
   - Drag elements in transform mode
   - Toggle element visibility
   - Change element styles
   - Upload background image

---

## ?? **QUICK COMMANDS**

```sh
# Run canvas
streamlit run test_canvas_only.py

# Stop server
Ctrl+C

# Check if running
curl http://localhost:8501/_stcore/health

# View logs
# Check terminal output
```

---

## ?? **SUCCESS CRITERIA**

? Server starts without errors  
? Canvas loads in browser  
? No comparison errors  
? Elements are draggable  
? All controls work  
? Can save layout

---

**Your canvas is running! Open http://localhost:8501 to test it!** ??
