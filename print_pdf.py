from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm, inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.barcode import qr
from reportlab.graphics import renderPDF
from reportlab.graphics.shapes import Drawing, Line
import os
import random
from datetime import datetime, timedelta
from typing import Optional
from format_utils import format_currency, normalize_currency_symbol

# ========== GLOBAL SETTINGS ==========
PAGE_SIZE = A4
BLEED = 3*mm
MARGIN = 15*mm
SAFE_ZONE = 5*mm

# Color settings - Modern Aesthetic Theme
COLORS = {
    'primary': colors.CMYKColor(80, 50, 0, 0),     # Professional Blue
    'secondary': colors.CMYKColor(30, 15, 0, 15), # Soft Gray Blue
    'dark': colors.CMYKColor(0, 0, 0, 100),       # Pure Black
    'light': colors.CMYKColor(10, 5, 0, 10),      # Light Gray
    'border': colors.CMYKColor(15, 8, 0, 25),     # Subtle Border Gray
    'accent': colors.CMYKColor(60, 30, 0, 0),     # Vibrant Blue Accent
    'premium': colors.CMYKColor(40, 15, 0, 0),    # Deep Blue Premium
    'success': colors.CMYKColor(50, 0, 100, 0),   # Modern Green
    'warning': colors.CMYKColor(0, 35, 100, 0),   # Elegant Orange
    'danger': colors.CMYKColor(0, 80, 100, 0),    # Professional Red
}

# Font setup with Windows-safe Unicode fallback (for ₹ Rupee symbol)
def _first_existing_path(paths):
    for p in paths:
        if p and os.path.exists(p):
            return p
    return None

def _register_unicode_fonts():
    """Try to register a Unicode TTF that supports the Indian Rupee (₹).
    Returns (base_font_name, bold_font_name, unicode_available: bool).
    """
    windir = os.environ.get("WINDIR", "C:/Windows")
    fonts_dir = os.path.join(windir, "Fonts")

    candidates_regular = [
        os.path.join(fonts_dir, "Nirmala.ttf"),            # Nirmala UI (supports ₹)
        os.path.join(fonts_dir, "DejaVuSans.ttf"),          # If installed on Windows
        os.path.join(fonts_dir, "ARIALUNI.TTF"),            # Arial Unicode MS
        os.path.join(fonts_dir, "seguisym.ttf"),            # Segoe UI Symbol
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", # Linux path
        "/usr/share/fonts/dejavu/DejaVuSans.ttf",
        "./assets/fonts/DejaVuSans.ttf",
    ]

    candidates_bold = [
        os.path.join(fonts_dir, "NirmalaB.ttf"),
        os.path.join(fonts_dir, "DejaVuSans-Bold.ttf"),
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf",
        "./assets/fonts/DejaVuSans-Bold.ttf",
    ]

    reg = _first_existing_path(candidates_regular)
    bold = _first_existing_path(candidates_bold)

    if reg:
        try:
            pdfmetrics.registerFont(TTFont("UnicodeBase", reg))
            # If no bold, reuse regular for bold
            if bold and os.path.exists(bold):
                pdfmetrics.registerFont(TTFont("UnicodeBase-Bold", bold))
            else:
                pdfmetrics.registerFont(TTFont("UnicodeBase-Bold", reg))
            return "UnicodeBase", "UnicodeBase-Bold", True
        except Exception:
            pass

    # Fall back to core fonts (no ₹ support)
    return "Helvetica", "Helvetica-Bold", False

BASE_FONT, BOLD_FONT, _UNICODE_OK = _register_unicode_fonts()

# Currency symbol default — if Unicode font isn't available, fall back to 'Rs.' to avoid tofu boxes
DEFAULT_CURRENCY_SYMBOL = "₹" if _UNICODE_OK else "Rs."

# ========== UTILITY FUNCTIONS ==========

def mm_val(v):
    """Convert a numeric millimeter value to points (float mm -> pts)."""
    try:
        return float(v) * mm
    except Exception:
        return 0

POS_ALIASES = {
    # Expected key : tuple of alternative keys coming from visual tool
    'address': ('company_address',),
    'table_area': ('items_table',),
    'client_block': ('client_info_header', 'client_name'),
    # Totals/areas aliases
    'totals_area': ('totals',),
    'discount': ('discount_amount',),
}

def _hex_to_color(val, default=colors.black):
    try:
        if isinstance(val, str) and val:
            return colors.HexColor(val)
    except Exception:
        pass
    return default

def get_style(config, key, defaults=None):
    try:
        styles = (config.get('styles', {}) or {})
        st = styles.get(key)
        if isinstance(st, dict):
            base = dict(defaults or {})
            base.update(st)
            return base
    except Exception:
        pass
    return dict(defaults or {})

def _resolve_position(config, key):
    """Return raw [x_mm,y_mm(,w_mm,h_mm)] from config.positions by key or its aliases."""
    positions = (config.get('positions', {}) or {})
    if key in positions:
        return positions.get(key)
    for alt in POS_ALIASES.get(key, ()):
        if alt in positions:
            return positions.get(alt)
    return None

def get_pos(config, key, default_xy_mm):
    """Get XY position (in points) from config['positions'][key] or a default [x_mm,y_mm]."""
    pos = _resolve_position(config, key)
    if isinstance(pos, (list, tuple)) and len(pos) >= 2:
        return (mm_val(pos[0]), mm_val(pos[1]))
    return (mm_val(default_xy_mm[0]), mm_val(default_xy_mm[1]))

def get_area(config, key, default_xywh_mm):
    """Get XYWH area (in points) from config['positions'][key] or default [x_mm,y_mm,w_mm,h_mm]."""
    area = _resolve_position(config, key)
    if isinstance(area, (list, tuple)) and len(area) >= 4:
        return (mm_val(area[0]), mm_val(area[1]), mm_val(area[2]), mm_val(area[3]))
    return (mm_val(default_xywh_mm[0]), mm_val(default_xywh_mm[1]), mm_val(default_xywh_mm[2]), mm_val(default_xywh_mm[3]))

def draw_template_background(c, width, height, config):
    """Draw a page background image if provided in config.
    Supports optional config['background_fit'] in {'stretch','fit','center'}.
    Returns True if drawn.
    """
    bg_path = config.get('background_image') or config.get('template_image') or config.get('template_bg')
    if not bg_path:
        return False
    # Resolve relative path from current working directory if needed
    if not os.path.isabs(bg_path):
        bg_path = os.path.join(os.getcwd(), bg_path)
    if os.path.exists(bg_path):
        try:
            img = ImageReader(bg_path)
            c.saveState()
            fit_mode = (config.get('background_fit') or config.get('background_fit_mode') or 'stretch').lower()
            if fit_mode == 'stretch':
                c.drawImage(img, 0, 0, width=width, height=height, preserveAspectRatio=False, mask='auto')
            else:
                # Compute intrinsic size
                try:
                    iw, ih = img.getSize()
                except Exception:
                    iw, ih = (width, height)
                # Scale to fit page while preserving aspect ratio
                scale_fit = min(width / float(iw), height / float(ih))
                draw_w = iw * scale_fit
                draw_h = ih * scale_fit
                # For 'center', limit scaling to not exceed 100%
                if fit_mode == 'center':
                    scale_center = min(1.0, scale_fit)
                    draw_w = iw * scale_center
                    draw_h = ih * scale_center
                x = (width - draw_w) / 2.0
                y = (height - draw_h) / 2.0
                c.drawImage(img, x, y, width=draw_w, height=draw_h, preserveAspectRatio=True, mask='auto')
            c.restoreState()
            return True
        except Exception as e:
            print(f"Background load failed: {e}")
    return False

def _draw_text_in_rect(c, x, y, w, h, text, align='left', font_name=None, font_size=10, color=colors.black, leading=None):
    """Draw text within a rectangle [x,y,w,h] (points). Supports simple multi-line (split by \n).
    align: 'left' | 'center' | 'right'
    leading: line spacing in points; default = font_size + 2
    """
    font_name = font_name or BASE_FONT
    try:
        c.saveState()
        c.setFont(font_name, font_size)
        c.setFillColor(color)

        lines = (text or "").split("\n")
        pad = 2
        lh = leading if isinstance(leading, (int, float)) else (font_size + 2)
        # Start from top of the rect and go down
        cur_y = y + h - pad - font_size
        for line in lines:
            if cur_y < y + pad:
                break  # no more vertical space
            tw = pdfmetrics.stringWidth(line, font_name, font_size)
            if align == 'right':
                tx = x + w - pad - tw
            elif align == 'center':
                tx = x + (w - tw) / 2.0
            else:
                tx = x + pad
            c.drawString(max(x + pad, tx), cur_y, line)
            cur_y -= lh
    finally:
        try:
            c.restoreState()
        except Exception:
            pass

def merge_with_pdf_template(content_pdf_path: str, template_pdf_path: str, output_path: str) -> bool:
    """Merge content PDF pages onto a PDF template background.
    Returns True on success. Requires pypdf.
    """
    try:
        from pypdf import PdfReader, PdfWriter
    except Exception as e:
        print("pypdf not installed; cannot merge with PDF template.")
        return False

    if not os.path.exists(content_pdf_path) or not os.path.exists(template_pdf_path):
        return False

    try:
        content_reader = PdfReader(content_pdf_path)
        template_reader = PdfReader(template_pdf_path)
        writer = PdfWriter()

        tpl_count = max(1, len(template_reader.pages))

        for i, content_page in enumerate(content_reader.pages):
            # Pick template page (use first if only one; otherwise cycle)
            tpl_page = template_reader.pages[i % tpl_count]
            # Create a copy of template page
            merged_page = tpl_page.copy()
            # Overlay content onto template background
            merged_page.merge_page(content_page)
            writer.add_page(merged_page)

        with open(output_path, "wb") as f_out:
            writer.write(f_out)
        return True
    except Exception as e:
        print(f"PDF merge failed: {e}")
        return False

def add_crop_marks(canvas, width, height):
    """Add crop marks for professional printing"""
    canvas.saveState()
    canvas.setLineWidth(0.25)
    canvas.setStrokeColor(colors.black)

    # Corner marks (3mm long, 0.25pt thick)
    mark_length = 3*mm
    mark_offset = BLEED - 0.5  # Slightly inset from bleed

    # Top-left
    canvas.line(0, height-mark_offset, 0, height-mark_offset-mark_length)
    canvas.line(0, height-mark_offset, mark_length, height-mark_offset)

    # Top-right
    canvas.line(width, height-mark_offset, width, height-mark_offset-mark_length)
    canvas.line(width-mark_length, height-mark_offset, width, height-mark_offset)

    # Bottom-left
    canvas.line(0, mark_offset, 0, mark_offset+mark_length)
    canvas.line(0, mark_offset, mark_length, mark_offset)

    # Bottom-right
    canvas.line(width, mark_offset, width, mark_offset+mark_length)
    canvas.line(width-mark_length, mark_offset, width, mark_offset)

    canvas.restoreState()

def add_print_background(canvas, width, height):
    """Add a clean white background for modern, aesthetic look"""
    canvas.saveState()

    # Clean white background
    canvas.setFillColor(colors.white)
    canvas.rect(0, 0, width, height, fill=1, stroke=0)

    canvas.restoreState()

def draw_header(canvas, width, config):
    """Draw the document header with enhanced company branding"""
    canvas.saveState()

    # Header image at the very top (if available)
    header_img_path = config.get('header_image', '')
    header_img_height = 0
    if header_img_path and os.path.exists(header_img_path):
        try:
            img = ImageReader(header_img_path)
            # Header image spans full width, height proportional to maintain aspect ratio
            img_width = width
            # Calculate height to maintain aspect ratio (max 30mm height)
            max_height = 30*mm
            # For full width, calculate proportional height
            img_height = max_height  # Default to max height, will be adjusted below

            # Draw the header image at the top
            canvas.drawImage(
                img,
                0,
                height - max_height,
                width=img_width,
                height=max_height,
                mask='auto',
                preserveAspectRatio=False  # Stretch to fit full width
            )
            header_img_height = max_height
        except Exception as e:
            print(f"Error loading header image: {e}")
            header_img_height = 0

    # Enhanced header background with gradient effect (below header image)
    header_bg_start = height - header_img_height
    canvas.setFillColor(COLORS['primary'])
    canvas.rect(0, header_bg_start - 50*mm, width, 50*mm, fill=1, stroke=0)

    # Add accent stripe at top
    canvas.setFillColor(COLORS['accent'])
    canvas.rect(0, header_bg_start - 5*mm, width, 5*mm, fill=1, stroke=0)

    # Company name - larger and more prominent
    canvas.setFillColor(colors.white)
    canvas.setFont(BOLD_FONT, 18)
    canvas.drawCentredString(width/2, header_bg_start - 35*mm, config.get('company_name', 'COMPANY NAME'))

    # Tagline or subtitle
    canvas.setFont(BASE_FONT, 10)
    canvas.setFillColor(colors.white)
    canvas.drawCentredString(width/2, header_bg_start - 45*mm, "Your Trusted Electronics Partner")

    # Contact info in corners
    canvas.setFont(BASE_FONT, 8)
    # Left side
    y_pos_left = header_bg_start - 25*mm
    if config.get('phone'):
        canvas.drawString(MARGIN, y_pos_left, f"Phone: {config.get('phone')}")
        y_pos_left -= 4*mm
    if config.get('email'):
        canvas.drawString(MARGIN, y_pos_left, f"Email: {config.get('email')}")

    # Right side
    y_pos_right = header_bg_start - 25*mm
    canvas.drawRightString(width - MARGIN, y_pos_right, f"GST: {config.get('gst_number', 'N/A')}")
    y_pos_right -= 4*mm
    if config.get('website'):
        canvas.drawRightString(width - MARGIN, y_pos_right, f"Website: {config.get('website')}")

    # Add logo if available (smaller, positioned left)
    logo_path = config.get('logo', '')
    if logo_path and os.path.exists(logo_path):
        try:
            img = ImageReader(logo_path)
            img_width = 25*mm
            img_height = 12*mm
            canvas.drawImage(
                img,
                MARGIN,
                header_bg_start - 20*mm,
                width=img_width,
                height=img_height,
                mask='auto',
                preserveAspectRatio=True
            )
        except Exception as e:
            print(f"Error loading logo: {e}")

    canvas.restoreState()

def create_quotation_table(data, currency_symbol):
    """Create a table with quotation items including HSN/SAC codes"""
    # Table headers - Added HSN column
    table_data = [
        ['HSN/SAC', 'Item', 'Description', 'Qty', 'Unit', 'Unit Price', 'Total']
    ]

    # Add items with HSN codes
    for item in data.get('items', []):
        unit_price = item.get('unit_price', item.get('rate', 0))
        total_amt = item.get('total', item.get('amount', 0))
        table_data.append([
            item.get('hsn_code', '9973'),  # Default HSN for services
            item.get('name', ''),
            item.get('description', ''),
            f"{item.get('quantity', 0)}",
            item.get('unit', 'pcs'),
            format_currency(unit_price, currency_symbol),
            format_currency(total_amt, currency_symbol),
        ])

    # Create table with adjusted column widths
    col_widths = [PAGE_SIZE[0]*0.08, PAGE_SIZE[0]*0.22, PAGE_SIZE[0]*0.25,
                  PAGE_SIZE[0]*0.06, PAGE_SIZE[0]*0.08, PAGE_SIZE[0]*0.12, PAGE_SIZE[0]*0.12]
    table = Table(table_data, colWidths=col_widths)
    try:
        table.repeatRows = 1  # Repeat header row on each page
    except Exception:
        pass

    # Apply styles
    table.setStyle(TableStyle([
        # Header - Modern styling
        ('BACKGROUND', (0, 0), (-1, 0), COLORS['accent']),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), BOLD_FONT),
        ('FONTSIZE', (0, 0), (-1, 0), 9),
        ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
        ('TOPPADDING', (0, 0), (-1, 0), 8),

        # Body - Clean styling
        ('FONTNAME', (0, 1), (-1, -1), BASE_FONT),
        ('FONTSIZE', (0, 1), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 1), (-1, -1), 5),
        ('TOPPADDING', (0, 1), (-1, -1), 5),

        # Grid and borders - Subtle
        ('GRID', (0, 0), (-1, -1), 0.25, COLORS['border']),
        ('BOX', (0, 0), (-1, -1), 0.5, COLORS['border']),

        # Alignment - HSN column centered, others left/center as appropriate
        ('ALIGN', (0, 0), (0, -1), 'CENTER'),  # HSN column
        ('ALIGN', (1, 1), (2, -1), 'LEFT'),    # Item and Description
        ('ALIGN', (3, 1), (4, -1), 'CENTER'),  # Qty and Unit
        ('ALIGN', (5, 1), (6, -1), 'RIGHT'),   # Prices and Total
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),

        # Modern zebra striping
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, COLORS['light']]),
    ]))

    return table

def _num(d, *keys, default=0.0):
    for k in keys:
        if k in d:
            try:
                return float(d.get(k, default))
            except Exception:
                pass
    return float(default)

def create_totals_table(data, currency_symbol):
    """Create a table for the totals section with proper calculations and formatting."""
    # Subtotal (compute from items if not provided)
    subtotal = _num(data, 'subtotal', 'sub_total')
    if subtotal == 0 and data.get('items'):
        try:
            subtotal = sum(
                _num(it, 'total', default=_num(it, 'quantity') * _num(it, 'unit_price'))
                for it in data.get('items', [])
            )
        except Exception:
            pass

    # Taxes
    tax_pct = _num(data, 'tax_rate', 'tax_pct', 'tax_percent')
    tax_amount = _num(data, 'tax_amount', 'tax')
    if tax_amount == 0 and tax_pct and subtotal:
        tax_amount = subtotal * tax_pct / 100.0

    # Discount (absolute or percentage)
    discount_pct = _num(data, 'discount_rate', 'discount_pct', 'discount_percent')
    discount_amount = _num(data, 'discount_amount', 'discount')
    if discount_amount == 0 and discount_pct and subtotal:
        discount_amount = subtotal * discount_pct / 100.0

    # Grand total
    grand_total = _num(data, 'grand_total', 'total_amount', 'total')
    if grand_total == 0:
        grand_total = subtotal + tax_amount - discount_amount

    def fmt_money(v: float) -> str:
        return format_currency(v, currency_symbol)

    # Adaptive dotted leader labels using font metrics for better alignment
    def leader(label: str, col_width_pts: float, font_name: str, font_size: int) -> str:
        base = f"{label} "
        try:
            label_w = pdfmetrics.stringWidth(base, font_name, font_size)
            dot_w = pdfmetrics.stringWidth(".", font_name, font_size) or 1.0
            remaining = max(0.0, col_width_pts - label_w - 2.0)
            dots = int(remaining // dot_w)
            return base + ("." * max(0, dots))
        except Exception:
            # Fallback to fixed padding
            return base + ("." * 12)

    left_col = PAGE_SIZE[0]*0.22
    right_col = PAGE_SIZE[0]*0.22
    font_name = BASE_FONT
    font_size = 10

    table_data = [
        [leader('Subtotal:', left_col, font_name, font_size), fmt_money(subtotal)],
        [leader(f"Tax ({tax_pct:.1f}%):", left_col, font_name, font_size) if tax_pct else leader('Tax:', left_col, font_name, font_size), fmt_money(tax_amount)],
        [leader(f"Discount ({discount_pct:.1f}%):", left_col, font_name, font_size) if discount_pct else leader('Discount:', left_col, font_name, font_size), fmt_money(-abs(discount_amount)) if discount_amount else fmt_money(0)],
        [leader('Grand Total:', left_col, font_name, font_size), fmt_money(grand_total)],
    ]

    table = Table(table_data, colWidths=[left_col, right_col])
    table.setStyle(TableStyle([
        ('FONTNAME', (0, 0), (-1, -1), BASE_FONT),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
        ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 6),
        ('LINEABOVE', (0, 0), (-1, 0), 1, COLORS['border']),
        ('LINEABOVE', (0, -1), (-1, -1), 1, COLORS['border']),
        ('LINEABOVE', (0, -2), (-1, -2), 1, COLORS['border']),
        ('FONTNAME', (0, -1), (-1, -1), BOLD_FONT),
        ('FONTSIZE', (0, -1), (-1, -1), 11),
        ('TEXTCOLOR', (0, -1), (-1, -1), COLORS['primary']),
    ]))

    return table

# ========== MAIN FUNCTION ==========

def generate_quotation_pdf(output_path, config, data, currency_symbol=None):
    """Generate a print-ready quotation PDF with multi-page support.
    Optional features:
    - Full-page background image via config: background_image/template_image/template_bg
    - Position-based layout via config.use_template_positions and config.positions
    """
    global width, height

    # Resolve currency symbol at runtime (prefer config override when provided)
    if not currency_symbol:
        cfg_sym = (config or {}).get('currency') if isinstance(config, dict) else None
        cfg_sym = normalize_currency_symbol(cfg_sym) if cfg_sym is not None else None
        currency_symbol = cfg_sym or DEFAULT_CURRENCY_SYMBOL

    # Create canvas
    c = canvas.Canvas(
        output_path,
        pagesize=PAGE_SIZE,
        initialFontName=BASE_FONT,
        initialFontSize=10,
        pageCompression=1
    )

    width, height = PAGE_SIZE

    # Set document information
    c.setTitle(f"Quotation {data.get('quote_number', '')}")
    c.setAuthor(config.get('company_name', ''))
    c.setSubject(f"Quotation for {data.get('client_name', '')}")

    # Background preference: PDF template has highest priority, then image
    background_pdf = config.get('background_pdf') or config.get('template_pdf')
    used_bg = False
    if not background_pdf:
        used_bg = draw_template_background(c, width, height, config)
    if not used_bg:
        add_print_background(c, width, height)

    # Use positions when a background is in use and positions are provided/enabled
    use_template_positions = bool(config.get('use_template_positions', False))

    # Header: only paint the built-in header if not using a template background/positions
    if not used_bg and not background_pdf and not use_template_positions:
        draw_header(c, width, config)

    # Calculate space available for items table
    header_height = 65*mm  # Enhanced header height
    # Add header image height if present
    header_img_path = config.get('header_image', '')
    if header_img_path and os.path.exists(header_img_path):
        header_height += 30*mm  # Header image height
    footer_height = 60*mm  # Space for terms, signature, etc.
    available_height = height - header_height - footer_height

    # Start position for quotation details
    y_pos = height - header_height

    # Add quotation info
    c.saveState()
    if use_template_positions:
        # Company name
        cx, cy = get_pos(config, 'company_name', [MARGIN/mm + 100, (height - 35*mm)/mm])
        name_style = get_style(config, 'company_name', {'font_size': 14, 'font_color': COLORS['dark']})
        c.setFont(BOLD_FONT, int(name_style.get('font_size', 14)))
        c.setFillColor(_hex_to_color(name_style.get('font_color'), COLORS['dark']))
        c.drawString(cx, cy, config.get('company_name', ''))

        # Address (supports multi-line via \n)
        ax, ay = get_pos(config, 'address', [MARGIN/mm + 100, (height - 45*mm)/mm])
        addr_style = get_style(config, 'address', {'font_size': 9, 'font_color': COLORS['dark']})
        c.setFont(BASE_FONT, int(addr_style.get('font_size', 9)))
        c.setFillColor(_hex_to_color(addr_style.get('font_color'), COLORS['dark']))
        for i, line in enumerate((config.get('address', '') or '').split('\n')[:4]):
            c.drawString(ax, ay - i*10, line)

        # Quotation metadata
        qx, qy = get_pos(config, 'quote_number', [MARGIN/mm + 10, (height - 70*mm)/mm])
        c.setFont(BOLD_FONT, 10)
        c.drawString(qx, qy, f"Quotation #: {data.get('quote_number', '')}")
        dx, dy = get_pos(config, 'quote_date', [MARGIN/mm + 10, (height - 80*mm)/mm])
        c.drawString(dx, dy, f"Date: {data.get('date', '')}")
        vx, vy = get_pos(config, 'valid_until', [MARGIN/mm + 10, (height - 90*mm)/mm])
        c.drawString(vx, vy, f"Valid Until: {data.get('valid_until', '')}")

        # Client block
        clx, cly = get_pos(config, 'client_block', [(width/2)/mm + 20, (height - 70*mm)/mm])
        c.drawString(clx, cly, f"Client: {data.get('client_name', '')}")
        c.drawString(clx, cly - 12, f"Contact: {data.get('client_contact', '')}")
        c.drawString(clx, cly - 24, f"Email: {data.get('client_email', '')}")
    else:
        # Existing premium title layout
        y_pos = height - 65*mm
        c.setFont(BOLD_FONT, 22)
        c.setFillColor(COLORS['primary'])
        c.drawCentredString(width/2, y_pos, "QUOTATION")
        c.setLineWidth(3)
        c.setStrokeColor(COLORS['accent'])
        line_width = 50*mm
        c.line(width/2 - line_width/2, y_pos - 4*mm, width/2 + line_width/2, y_pos - 4*mm)
        c.setLineWidth(1)
        c.setStrokeColor(COLORS['premium'])
        c.line(width/2 - line_width/2, y_pos - 6*mm, width/2 + line_width/2, y_pos - 6*mm)
        quote_num = data.get('quote_number', '')
        c.setFillColor(COLORS['accent'])
        c.setStrokeColor(COLORS['primary'])
        c.setLineWidth(1)
        badge_width = 45*mm
        badge_height = 8*mm
        badge_x = width/2 - badge_width/2
        badge_y = y_pos - 15*mm
        c.rect(badge_x, badge_y, badge_width, badge_height, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.setFont(BOLD_FONT, 12)
        c.drawCentredString(width/2, badge_y + 2*mm, quote_num)
        y_pos -= 35*mm
        c.setFillColor(COLORS['dark'])
        c.setFont(BOLD_FONT, 10)
        c.drawString(MARGIN, y_pos, f"Date: {data.get('date', '')}")
        c.drawString(MARGIN, y_pos - 5*mm, f"Valid Until: {data.get('valid_until', '')}")
        client_x = width/2 + 20*mm
        c.drawString(client_x, y_pos, f"Client: {data.get('client_name', '')}")
        c.drawString(client_x, y_pos - 5*mm, f"Contact: {data.get('client_contact', '')}")
        c.drawString(client_x, y_pos - 10*mm, f"Email: {data.get('client_email', '')}")
    c.restoreState()

    # Multi-page items table handling
    items = data.get('items', [])
    current_page = 1
    total_pages = 1

    # Calculate if we need multiple pages
    table_height_per_item = 12*mm  # Approximate height per item
    max_items_per_page = int(available_height / table_height_per_item) - 2  # Leave space for header/footer

    if len(items) > max_items_per_page:
        total_pages = (len(items) + max_items_per_page - 1) // max_items_per_page

    # Determine first-page table area if using template positions
    table_area = None
    if use_template_positions:
        table_area = get_area(config, 'table_area', [MARGIN/mm, 50, (width - 2*MARGIN)/mm, 120])

    # Process items in pages
    for page_num in range(total_pages):
        if page_num > 0:
            # Add new page
            c.showPage()
            # Re-draw background each page (for image background only).
            if not background_pdf:
                if not draw_template_background(c, width, height, config):
                    add_print_background(c, width, height)
            if not use_template_positions and not background_pdf:
                draw_header(c, width, config)

            # Page header for continuation pages
            c.setFont(BOLD_FONT, 14)
            c.setFillColor(COLORS['primary'])
            c.drawCentredString(width/2, height - 30*mm, f"QUOTATION - Page {page_num + 1}")
            c.setFont(BASE_FONT, 10)
            c.drawCentredString(width/2, height - 40*mm, f"Continuation of {quote_num}")

        # Get items for this page
        start_idx = page_num * max_items_per_page
        end_idx = min((page_num + 1) * max_items_per_page, len(items))
        page_items = items[start_idx:end_idx]

        # Create page data for table
        page_data = data.copy()
        page_data['items'] = page_items

        # Build items table
        table = create_quotation_table(page_data, currency_symbol)
        table.wrapOn(c, width - 2*MARGIN, height)

        if page_num == 0 and table_area is not None:
            # Draw inside configured area: [x,y,w,h] (mm converted to pts)
            area_x, area_y, area_w, area_h = table_area
            draw_y = area_y + area_h - table._height
            draw_y = max(draw_y, area_y)  # ensure not below area
            table.drawOn(c, area_x, draw_y)
            # Define a virtual table_y_pos representing the top edge for downstream layout (totals/next blocks)
            table_y_pos = draw_y + table._height
        else:
            # Default placement
            table_y_pos = height - 120*mm if page_num == 0 else height - 70*mm
            table.drawOn(c, MARGIN, table_y_pos - table._height)

        # Add page number
        c.setFont(BASE_FONT, 8)
        c.setFillColor(COLORS['secondary'])
        c.drawRightString(width - MARGIN, 10*mm, f"Page {page_num + 1} of {total_pages}")

        # If this is the last page, add totals and terms
        if page_num == total_pages - 1:
            # Decide if we should use absolute positioned elements for WYSIWYG totals/footer
            did_positioned_totals = False
            if use_template_positions:
                # Compute monetary values similar to create_totals_table
                def _num(d, *keys, default=0.0):
                    for k in keys:
                        if k in d:
                            try:
                                return float(d.get(k, default))
                            except Exception:
                                pass
                    return float(default)

                subtotal_v = _num(data, 'subtotal', 'sub_total')
                if subtotal_v == 0 and data.get('items'):
                    try:
                        subtotal_v = sum(
                            _num(it, 'total', default=_num(it, 'quantity') * _num(it, 'unit_price'))
                            for it in data.get('items', [])
                        )
                    except Exception:
                        pass
                tax_pct = _num(data, 'tax_rate', 'tax_pct', 'tax_percent')
                tax_amount_v = _num(data, 'tax_amount', 'tax')
                if tax_amount_v == 0 and tax_pct and subtotal_v:
                    tax_amount_v = subtotal_v * tax_pct / 100.0
                discount_pct = _num(data, 'discount_rate', 'discount_pct', 'discount_percent')
                discount_amount_v = _num(data, 'discount_amount', 'discount')
                if discount_amount_v == 0 and discount_pct and subtotal_v:
                    discount_amount_v = subtotal_v * discount_pct / 100.0
                grand_total_v = _num(data, 'grand_total', 'total_amount', 'total')
                if grand_total_v == 0:
                    grand_total_v = subtotal_v + tax_amount_v - discount_amount_v

                def fmt_money(v: float) -> str:
                    return format_currency(v, currency_symbol)

                # First, if a totals_area is provided, use the styled table inside it
                raw_totals_area = _resolve_position(config, 'totals_area')
                if isinstance(raw_totals_area, (list, tuple)) and len(raw_totals_area) >= 4:
                    tx = mm_val(raw_totals_area[0]); ty = mm_val(raw_totals_area[1]); tw = mm_val(raw_totals_area[2]); th = mm_val(raw_totals_area[3])
                    totals_table = create_totals_table(data, currency_symbol)
                    totals_table.wrapOn(c, tw, th)
                    draw_y = ty + th - totals_table._height
                    draw_y = max(draw_y, ty)
                    totals_table.drawOn(c, tx, draw_y)
                    did_positioned_totals = True
                else:
                    # Otherwise, draw individual totals lines if positions are present
                    def _draw_total_line(key, label, value, pct=None):
                        raw = _resolve_position(config, key)
                        if isinstance(raw, (list, tuple)) and len(raw) >= 4:
                            rx = mm_val(raw[0]); ry = mm_val(raw[1]); rw = mm_val(raw[2]); rh = mm_val(raw[3])
                            if key == 'discount':
                                # display negative discount amount
                                display = fmt_money(-abs(value)) if value else fmt_money(0)
                            else:
                                display = fmt_money(value)
                            lbl = f"{label}"
                            if pct:
                                try:
                                    lbl = f"{label} ({pct:.1f}%):"
                                except Exception:
                                    lbl = f"{label}:"
                            else:
                                lbl = f"{label}:"
                            text = f"{lbl} {display}"
                            stl = get_style(config, key, {'align': 'right', 'font_size': 10, 'font_color': COLORS['dark']})
                            _draw_text_in_rect(
                                c, rx, ry, rw, rh, text,
                                align=str(stl.get('align', 'right')).lower(),
                                font_name=BASE_FONT,
                                font_size=int(stl.get('font_size', 10)),
                                color=_hex_to_color(stl.get('font_color'), COLORS['dark'])
                            )
                            return True
                        return False

                    any_totals = False
                    any_totals |= _draw_total_line('subtotal', 'Subtotal', subtotal_v)
                    any_totals |= _draw_total_line('tax_amount', 'Tax', tax_amount_v, pct=tax_pct if tax_pct else None)
                    any_totals |= _draw_total_line('discount', 'Discount', discount_amount_v, pct=discount_pct if discount_pct else None)
                    any_totals |= _draw_total_line('total_amount', 'Total', grand_total_v)
                    did_positioned_totals = any_totals

                # Amount in words
                raw_aiw = _resolve_position(config, 'amount_in_words')
                if isinstance(raw_aiw, (list, tuple)) and len(raw_aiw) >= 4:
                    ax = mm_val(raw_aiw[0]); ay = mm_val(raw_aiw[1]); aw = mm_val(raw_aiw[2]); ah = mm_val(raw_aiw[3])
                    aiw_text = data.get('amount_in_words', '')
                    stl = get_style(config, 'amount_in_words', {'align': 'left', 'font_size': 9, 'font_color': COLORS['dark']})
                    _draw_text_in_rect(c, ax, ay, aw, ah, aiw_text,
                        align=str(stl.get('align', 'left')).lower(),
                        font_name=BASE_FONT,
                        font_size=int(stl.get('font_size', 9)),
                        color=_hex_to_color(stl.get('font_color'), COLORS['dark']))

                # Terms & Conditions
                raw_terms = _resolve_position(config, 'terms_conditions')
                if isinstance(raw_terms, (list, tuple)) and len(raw_terms) >= 4:
                    tx = mm_val(raw_terms[0]); ty = mm_val(raw_terms[1]); tw = mm_val(raw_terms[2]); th = mm_val(raw_terms[3])
                    terms_text = data.get('terms_conditions', '')
                    stl = get_style(config, 'terms_conditions', {'align': 'left', 'font_size': 9, 'font_color': COLORS['dark']})
                    _draw_text_in_rect(c, tx, ty, tw, th, terms_text,
                        align=str(stl.get('align', 'left')).lower(),
                        font_name=BASE_FONT,
                        font_size=int(stl.get('font_size', 9)),
                        color=_hex_to_color(stl.get('font_color'), COLORS['dark']))

                # Bank Details
                raw_bank = _resolve_position(config, 'bank_details')
                if isinstance(raw_bank, (list, tuple)) and len(raw_bank) >= 4:
                    bx = mm_val(raw_bank[0]); by = mm_val(raw_bank[1]); bw = mm_val(raw_bank[2]); bh = mm_val(raw_bank[3])
                    bank_text = data.get('bank_details')
                    if not bank_text:
                        # Fallback to config-based lines
                        bank_info = [
                            f"Bank Name: {config.get('bank_name', 'State Bank of India')}",
                            f"Account Name: {config.get('account_name', 'Lavanya Emart')}",
                            f"Account Number: {config.get('account_number', '123456789012')}",
                            f"IFSC Code: {config.get('ifsc_code', 'SBIN0001234')}",
                            f"Branch: {config.get('bank_branch', 'Balussery Branch')}"
                        ]
                        bank_text = "\n".join(bank_info)
                    stl = get_style(config, 'bank_details', {'align': 'left', 'font_size': 9, 'font_color': COLORS['dark']})
                    _draw_text_in_rect(c, bx, by, bw, bh, bank_text,
                        align=str(stl.get('align', 'left')).lower(),
                        font_name=BASE_FONT,
                        font_size=int(stl.get('font_size', 9)),
                        color=_hex_to_color(stl.get('font_color'), COLORS['dark']))

                # Authorized Signature box
                raw_sign = _resolve_position(config, 'authorized_signature')
                if isinstance(raw_sign, (list, tuple)) and len(raw_sign) >= 4:
                    sx = mm_val(raw_sign[0]); sy = mm_val(raw_sign[1]); sw = mm_val(raw_sign[2]); sh = mm_val(raw_sign[3])
                    c.saveState()
                    c.setLineWidth(1)
                    c.setStrokeColor(COLORS['border'])
                    c.rect(sx, sy, sw, sh, fill=0, stroke=1)
                    stl = get_style(config, 'authorized_signature', {'align': 'center', 'font_size': 9, 'font_color': COLORS['dark']})
                    _draw_text_in_rect(c, sx, sy, sw, sh, "Authorized Signature",
                        align=str(stl.get('align', 'center')).lower(),
                        font_name=BASE_FONT,
                        font_size=int(stl.get('font_size', 9)),
                        color=_hex_to_color(stl.get('font_color'), COLORS['dark']))
                    c.restoreState()

            # If we did not draw positioned totals, fall back to the existing auto layout (original behavior)
            if not use_template_positions or not did_positioned_totals:
                # Add totals below table (default behavior)
                totals_y_pos = table_y_pos - table._height - 15*mm
                totals_table = create_totals_table(data, currency_symbol)
                totals_table.wrapOn(c, width - 2*MARGIN, height)
                totals_table.drawOn(c, width - MARGIN - totals_table._width, totals_y_pos - totals_table._height)

                # Add bank details and terms (default behavior)
                bank_y_pos = 80*mm  # Position for bank details
                c.setFont(BOLD_FONT, 10)
                c.drawString(MARGIN, bank_y_pos, "Bank Details for Payment:")
                c.setFont(BASE_FONT, 9)

                bank_info = [
                    f"Bank Name: {config.get('bank_name', 'State Bank of India')}",
                    f"Account Name: {config.get('account_name', 'Lavanya Emart')}",
                    f"Account Number: {config.get('account_number', '123456789012')}",
                    f"IFSC Code: {config.get('ifsc_code', 'SBIN0001234')}",
                    f"Branch: {config.get('bank_branch', 'Balussery Branch')}"
                ]

                for i, detail in enumerate(bank_info):
                    c.drawString(MARGIN + 5*mm, bank_y_pos - (i+1)*4*mm, detail)

                terms_y_pos = bank_y_pos - (len(bank_info) + 3)*4*mm
                c.setFont(BOLD_FONT, 10)
                c.drawString(MARGIN, terms_y_pos, "Terms & Conditions:")
                c.setFont(BASE_FONT, 9)

                terms = [
                    "Payment: 50% advance required, balance before delivery",
                    "GST will be charged as applicable",
                    "Warranty: 1 year on all products",
                    "Free delivery within Mumbai city limits",
                    "Installation and setup included for electronic items",
                    "Technical support available: support@lavanyaemart.com"
                ]

                for i, term in enumerate(terms):
                    c.drawString(MARGIN + 5*mm, terms_y_pos - (i+1)*4*mm, f"• {term}")

                # Add footer information
                c.setFont(BASE_FONT, 7)
                footer_y = 20*mm
                c.drawString(MARGIN, footer_y, "Thank you for your business! | Lavanya Emart - Your Trusted Electronics Partner")
                c.drawString(MARGIN, footer_y - 4*mm, "Website: www.lavanyaemart.com | Follow us on social media for latest offers")

            # Add QR code for digital verification
            try:
                from reportlab.graphics.barcode import qr
                from reportlab.graphics import renderPDF

                # Create QR code with quotation details
                qr_data = f"Quotation:{data.get('quote_number', '')}|Amount:{data.get('total', 0)}|Date:{data.get('date', '')}"
                qr_code = qr.QrCodeWidget(qr_data)
                qr_bounds = qr_code.getBounds()

                # Position QR code in top-right corner of page
                qr_width = 25*mm
                qr_height = 25*mm
                qr_x = width - MARGIN - qr_width
                qr_y = height - 35*mm

                # Create drawing and add QR code
                from reportlab.graphics.shapes import Drawing
                qr_drawing = Drawing(qr_width, qr_height)
                qr_drawing.add(qr_code)
                qr_drawing.width = qr_width
                qr_drawing.height = qr_height
                qr_drawing.scale(0.8, 0.8)  # Scale to fit

                renderPDF.draw(qr_drawing, c, qr_x, qr_y)

                # Add QR code label
                c.setFont(BASE_FONT, 6)
                c.drawCentredString(qr_x + qr_width/2, qr_y - 8*mm, "Scan for")
                c.drawCentredString(qr_x + qr_width/2, qr_y - 12*mm, "Verification")

            except ImportError:
                # QR code not available, skip silently
                pass

            # Add company stamp area with improved styling
            c.setLineWidth(1)
            c.rect(width - MARGIN - 60, 25*mm, 60, 35, fill=0)
            c.setFont(BASE_FONT, 8)
            c.drawCentredString(width - MARGIN - 30, 38*mm, "OFFICIAL")
            c.drawCentredString(width - MARGIN - 30, 32*mm, "STAMP")

            # Add page number with better styling
            c.setFont(BASE_FONT, 8)
            c.drawRightString(width - MARGIN, 15*mm, "Page 1 of 1 | Generated by Lavanya Emart Quotation System")

    # Add crop marks for professional printing (only on last page)
    add_crop_marks(c, width, height)

    # If using PDF background, first save content to a temporary PDF, then merge
    if background_pdf:
        # Close current canvas to write content-only PDF
        temp_content_path = output_path + ".content.pdf"
        c.save()
        try:
            os.replace(output_path, temp_content_path)
        except Exception:
            # If replace fails, write was likely to temp name already
            pass

        # Resolve template pdf path
        tpl_path = background_pdf
        if not os.path.isabs(tpl_path):
            tpl_path = os.path.join(os.getcwd(), tpl_path)

        if merge_with_pdf_template(temp_content_path, tpl_path, output_path):
            try:
                os.remove(temp_content_path)
            except Exception:
                pass
            return output_path
        else:
            print("Falling back to content-only PDF (PDF template merge failed).")
            # Keep temp content as final
            try:
                os.replace(temp_content_path, output_path)
            except Exception:
                pass
            return output_path
    else:
        c.save()
        return output_path

# Example usage
if __name__ == "__main__":
    # Example configuration
    config = {
        'company_name': 'Lavanya Emart',
        'logo': 'path/to/logo.png',  # Replace with actual path
        'phone': '+91 98765 43210',
        'email': 'sales@lavanyaemart.com',
        'address': '123 Business Street, Mumbai, India',
        'gst_number': '22AAAAA0000A1Z5'
    }

    # Example data
    data = {
        'quote_number': 'QT-2024-001',
        'date': datetime.now().strftime('%d-%b-%Y'),
        'valid_until': (datetime.now() + timedelta(days=30)).strftime('%d-%b-%Y'),
        'client_name': 'ABC Corporation',
        'client_contact': 'John Doe',
        'client_email': 'john.doe@abccorp.com',
        'items': [
            {
                'name': 'Product A',
                'description': 'High-quality product with warranty',
                'quantity': 2,
                'unit': 'pcs',
                'unit_price': 1500.00,
                'total': 3000.00
            },
            {
                'name': 'Service B',
                'description': 'Professional service package',
                'quantity': 1,
                'unit': 'pkg',
                'unit_price': 5000.00,
                'total': 5000.00
            }
        ],
        'subtotal': 8000.00,
        'tax_rate': 18,
        'discount': 500.00,
        'total': 8940.00
    }

    # Generate the PDF
    output_path = "quotation.pdf"
    generate_quotation_pdf(output_path, config, data)
    print(f"PDF generated: {output_path}")
