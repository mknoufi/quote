# 🎨 All Elements View - Feature Documentation

## New Feature: View & Style All PDF Elements

The Interactive Canvas now has a complete "All Elements View" mode that shows ALL PDF elements with their names, allowing you to toggle visibility and customize every aspect.

---

## ✨ Key Features

### 1. **👁️ Element Visibility Controls**

**Quick Toggle Tab:**
- All 24 PDF elements organized by category:
  - **Company Info:** Name, Address, Contact, Email, GST, Logo
  - **Quotation Info:** Title, Number, Date, Validity, Payment Terms
  - **Customer Info:** Name, Address, Contact, Email
  - **Items & Pricing:** Header, Table, Subtotal, Tax, Discount, Grand Total
  - **Additional:** Terms, Notes, Signature, Footer

- **Simple Checkboxes:** Enable/disable any element
- **Category Grouping:** Expandable sections for easy navigation

### 2. **✏️ Detailed Element Styling**

For each element, customize:

**Font & Style:**
- Helvetica (Regular, Bold, Italic, Bold-Italic)
- Times Roman (Regular, Bold, Italic, Bold-Italic)
- Courier (Regular, Bold, Oblique, Bold-Oblique)

**Size:**
- 8pt to 24pt slider
- Live preview of selected size

**Color:**
- Full color picker for text color
- Hex color codes supported
- Default colors by element type

**Live Preview:**
- See exactly how text will look
- Font family, weight, style, size, and color preview

### 3. **🖼️ Canvas with Element Labels**

**All Visible Elements Displayed:**
- Each element shows its NAME on the canvas
- Font size and style shown below name
- Bounding boxes indicate element areas
- Color-coded by element type

**Real-time Statistics:**
- Count of visible vs total elements
- Current drawing mode
- Background status

### 4. **🎯 Drag & Position Elements**

**Transform Mode (Default):**
- Click and drag any element box
- Resize element areas
- Positions automatically saved

**Element Positioning:**
- Drag element labels to desired location
- Visual feedback with boxes
- Coordinates auto-calculated for PDF

### 5. **💾 Save & Reset Options**

**Save All Elements:**
- Saves positions of all visible elements
- Stores font, size, color settings
- Creates auto-backup
- Generates PDF-ready template

**Show All Elements:**
- One-click to make all elements visible
- Useful after hiding elements for focus

**Reset Positions:**
- Return all elements to default positions
- Keeps styling intact

**Reset Styles:**
- Return fonts, sizes, colors to defaults
- Keeps positions intact

---

## 📖 How to Use

### Step 1: Toggle Visibility
1. Go to **"📋 Quick Toggle"** tab
2. Expand element categories
3. Check/uncheck elements to show/hide

### Step 2: Customize Styles
1. Switch to **"✏️ Detailed Styling"** tab
2. Select element from dropdown
3. Choose font (with Bold/Italic variants)
4. Adjust size (8-24pt)
5. Pick color with color picker
6. See live preview

### Step 3: View All Elements
- Canvas now shows all visible elements with names
- Each element displays:
  - Element label (e.g., "Company Name")
  - Font info (e.g., "Helvetica-Bold 16pt")
  - Bounding box in element's color

### Step 4: Position Elements
1. Switch to **Transform mode** in drawing tools
2. Click and drag element boxes
3. Resize as needed
4. Positions auto-save

### Step 5: Upload Background (Optional)
- Upload letterhead/template
- Elements overlay on background
- Validated uploads (10MB max)

### Step 6: Save Layout
- Click **"💾 Save All Elements"**
- All visible elements saved with:
  - Positions (x, y coordinates)
  - Fonts (family, style, size)
  - Colors (hex codes)
  - Visibility status

---

## 🎨 Element Defaults

Each element has smart defaults:

| Element | Font | Size | Color | Position |
|---------|------|------|-------|----------|
| Company Name | Helvetica-Bold | 16pt | Black | Top-left |
| Quotation Title | Helvetica-Bold | 18pt | Black | Top-center |
| Quotation Number | Helvetica-Bold | 12pt | Red | Left |
| Customer Name | Helvetica-Bold | 12pt | Black | Mid-left |
| Items Table | Helvetica | 10pt | Black | Mid |
| Grand Total | Helvetica-Bold | 14pt | Black | Bottom-right |
| Terms & Conditions | Helvetica | 9pt | Gray | Bottom |
| Footer | Helvetica | 8pt | Light Gray | Bottom-center |

---

## 🚀 Advanced Features

### Smart Color Coding
- **Blue (#0000FF):** Text fields
- **Red (#CC0000):** Important numbers, totals
- **Green (#4CAF50):** Logo areas
- **Gray (#666666):** Secondary info, T&C
- **Black (#000000):** Primary text

### Font Recommendations
- **Headers:** Helvetica-Bold or Times-Bold
- **Body Text:** Helvetica or Times-Roman
- **Numbers:** Courier (monospace for alignment)
- **Emphasis:** Use Italic/Oblique variants

### Layout Tips
1. **Group related elements** (e.g., all company info together)
2. **Use consistent fonts** within categories
3. **Size hierarchy:** Larger for headers, smaller for details
4. **Color sparingly:** Too many colors reduce readability
5. **White space:** Don't overcrowd elements

---

## 💡 Use Cases

### Professional Invoice
- Show: Company info, quotation details, items, totals
- Hide: Watermark, extra notes
- Style: Helvetica throughout, bold for headers

### Proforma Quote
- Show: All elements including terms
- Hide: Signature (not needed for quotes)
- Style: Times Roman for formal look

### Simple Estimate
- Show: Basic info, items, totals
- Hide: GST, detailed terms
- Style: Larger fonts for easy reading

### Custom Letterhead
- Upload letterhead as background
- Hide: Company name, address (in letterhead)
- Position: Only quotation-specific elements
- Style: Match letterhead fonts

---

## 🔧 Technical Details

### Element State Storage
- All settings stored in session state
- Persists during app session
- Saved to JSON on "Save All Elements"

### Coordinate System
- Canvas: 800x1131 pixels (A4 aspect ratio)
- PDF: 595x842 points (A4 size)
- Auto-conversion: Ratios calculated automatically

### Font Mapping
- Canvas display: PIL ImageFont (default)
- PDF output: ReportLab fonts
- Supported: Standard PDF fonts only

---

## ✅ Benefits

1. **Visual Design:** See exactly where elements will appear
2. **Complete Control:** Every element customizable
3. **Flexibility:** Show/hide elements per template
4. **Consistency:** Saved layouts ensure uniform output
5. **Efficiency:** No manual coordinate editing
6. **Professional:** Font and color control for branding

---

**The All Elements View transforms PDF template design from code-based to visual, making it accessible to non-technical users while providing power users with complete control.**
