from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Table, TableStyle, Paragraph
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from dataclasses import dataclass, field
import os
from typing import Any, Dict, List, Optional
from xml.sax.saxutils import escape
import json

# Fallback to Helvetica if font not available
try:
    pdfmetrics.registerFont(TTFont("DejaVuSans", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
    BASE_FONT = "DejaVuSans"
except Exception:
    BASE_FONT = "Helvetica"

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name='TableHeader', fontName=BASE_FONT, fontSize=10, alignment=1, textColor=colors.white, backColor=colors.HexColor('#1976d2'), spaceAfter=4))
styles.add(ParagraphStyle(name='TableCell', fontName=BASE_FONT, fontSize=9, alignment=0, textColor=colors.HexColor('#333333')))
styles.add(ParagraphStyle(name='AmountWords', fontName=BASE_FONT, fontSize=9, alignment=0, textColor=colors.HexColor('#333333'), backColor=colors.HexColor('#f5f9ff'), borderWidth=1, borderColor=colors.HexColor('#d1e3ff'), spaceAfter=6, leftIndent=10))


def fmt_money(x):
    return f"{x:,.2f}"


def fmt_qty(x: float) -> str:
    try:
        val = float(x)
    except Exception:
        return str(x)
    s = f"{val:.3f}".rstrip('0').rstrip('.')
    return s if s else "0"


def _coerce_float(value: Any, default: float = 0.0) -> float:
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        value = value.strip()
        if not value:
            return default
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _safe_str(value: Any, fallback: str = "") -> str:
    if value is None:
        return fallback
    if isinstance(value, str):
        text = value.strip()
        return text if text else fallback
    return str(value)


class PdfValidationError(ValueError):
    """Raised when PDF configuration or payload data is invalid."""


@dataclass
class PdfItem:
    item: str = ""
    description: str = ""
    hsn_sac: str = ""
    rate: float = 0.0
    qty: float = 0.0
    unit: str = ""
    extra: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: Any) -> "PdfItem":
        if not isinstance(data, dict):
            raise PdfValidationError("Each item must be provided as a mapping/dict.")
        known_keys = {"item", "description", "hsn_sac", "rate", "qty", "unit"}
        extras = {k: v for k, v in data.items() if k not in known_keys}
        return cls(
            item=_safe_str(data.get("item", "")),
            description=_safe_str(data.get("description", "")),
            hsn_sac=_safe_str(data.get("hsn_sac", "")),
            rate=_coerce_float(data.get("rate", 0.0)),
            qty=_coerce_float(data.get("qty", 0.0)),
            unit=_safe_str(data.get("unit", "")),
            extra=extras,
        )

    def as_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {
            "item": self.item,
            "description": self.description,
            "hsn_sac": self.hsn_sac,
            "rate": self.rate,
            "qty": self.qty,
            "unit": self.unit,
        }
        data.update(self.extra)
        return data


@dataclass
class PdfConfig:
    company_name: str = "Company Name"
    address: str = ""
    phone: str = ""
    email: str = ""
    logo: str = ""
    quotation_title: str = "QUOTATION"
    signature_label: str = "Authorized Signatory"
    extra: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: Optional[Dict[str, Any]]) -> "PdfConfig":
        if data is None:
            data = {}
        if not isinstance(data, dict):
            raise PdfValidationError("PDF configuration must be a mapping/dict.")
        known_keys = {"company_name", "address", "phone", "email", "logo", "quotation_title", "signature_label"}
        extras = {k: v for k, v in data.items() if k not in known_keys}
        return cls(
            company_name=_safe_str(data.get("company_name", "Company Name"), "Company Name"),
            address=_safe_str(data.get("address", "")),
            phone=_safe_str(data.get("phone", "")),
            email=_safe_str(data.get("email", "")),
            logo=_safe_str(data.get("logo", "")),
            quotation_title=_safe_str(data.get("quotation_title", "QUOTATION"), "QUOTATION"),
            signature_label=_safe_str(data.get("signature_label", "Authorized Signatory"), "Authorized Signatory"),
            extra=extras,
        )

    def as_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {
            "company_name": self.company_name,
            "address": self.address,
            "phone": self.phone,
            "email": self.email,
            "logo": self.logo,
            "quotation_title": self.quotation_title,
            "signature_label": self.signature_label,
        }
        data.update(self.extra)
        return data


@dataclass
class PdfPayload:
    qtn_no: str = ""
    qtn_date: str = ""
    customer_name: str = ""
    customer_address: str = ""
    customer_contact: str = ""
    payment_terms: str = ""
    validity: str = ""
    amount_in_words: str = ""
    sub_total: float = 0.0
    tax_pct: float = 0.0
    tax_amount: float = 0.0
    discount_pct: float = 0.0
    discount_amount: float = 0.0
    grand_total: float = 0.0
    items: List[PdfItem] = field(default_factory=list)
    extra: Dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_mapping(cls, data: Optional[Dict[str, Any]]) -> "PdfPayload":
        if data is None:
            data = {}
        if not isinstance(data, dict):
            raise PdfValidationError("PDF payload must be a mapping/dict.")
        raw_items = data.get("items", [])
        if raw_items is None:
            raw_items = []
        if not isinstance(raw_items, list):
            raise PdfValidationError("Payload 'items' must be a list of item dicts.")
        items = [PdfItem.from_mapping(item) for item in raw_items]
        known_keys = {
            "qtn_no",
            "qtn_date",
            "customer_name",
            "customer_address",
            "customer_contact",
            "payment_terms",
            "validity",
            "amount_in_words",
            "sub_total",
            "tax_pct",
            "tax_amount",
            "discount_pct",
            "discount_amount",
            "grand_total",
            "items",
        }
        extras = {k: v for k, v in data.items() if k not in known_keys}
        return cls(
            qtn_no=_safe_str(data.get("qtn_no", "")),
            qtn_date=_safe_str(data.get("qtn_date", "")),
            customer_name=_safe_str(data.get("customer_name", "")),
            customer_address=_safe_str(data.get("customer_address", "")),
            customer_contact=_safe_str(data.get("customer_contact", "")),
            payment_terms=_safe_str(data.get("payment_terms", "")),
            validity=_safe_str(data.get("validity", "")),
            amount_in_words=_safe_str(data.get("amount_in_words", "")),
            sub_total=_coerce_float(data.get("sub_total", 0.0)),
            tax_pct=_coerce_float(data.get("tax_pct", 0.0)),
            tax_amount=_coerce_float(data.get("tax_amount", 0.0)),
            discount_pct=_coerce_float(data.get("discount_pct", 0.0)),
            discount_amount=_coerce_float(data.get("discount_amount", 0.0)),
            grand_total=_coerce_float(data.get("grand_total", 0.0)),
            items=items,
            extra=extras,
        )

    def as_dict(self) -> Dict[str, Any]:
        data: Dict[str, Any] = {
            "qtn_no": self.qtn_no,
            "qtn_date": self.qtn_date,
            "customer_name": self.customer_name,
            "customer_address": self.customer_address,
            "customer_contact": self.customer_contact,
            "payment_terms": self.payment_terms,
            "validity": self.validity,
            "amount_in_words": self.amount_in_words,
            "sub_total": self.sub_total,
            "tax_pct": self.tax_pct,
            "tax_amount": self.tax_amount,
            "discount_pct": self.discount_pct,
            "discount_amount": self.discount_amount,
            "grand_total": self.grand_total,
            "items": [item.as_dict() for item in self.items],
        }
        data.update(self.extra)
        return data


class PdfService:
    def __init__(self, config: PdfConfig, payload: PdfPayload, currency_symbol: str = "₹") -> None:
        self.config = config
        self.payload = payload
        self.currency_symbol = currency_symbol

    def build(self, output_path: str, template: Optional[Dict[str, Any]] = None, template_fields: Optional[List[Dict[str, Any]]] = None) -> None:
        output_dir = os.path.dirname(output_path)
        if output_dir and not os.path.exists(output_dir):
            os.makedirs(output_dir, exist_ok=True)

        cfg_dict = self.config.as_dict()
        payload_dict = self.payload.as_dict()

        if template and template_fields:
            _build_template_pdf(output_path, cfg_dict, payload_dict, self.currency_symbol, template, template_fields)
        else:
            _build_default_pdf(output_path, cfg_dict, payload_dict, self.currency_symbol)

def build_pdf(output_path, cfg, payload, currency_symbol="₹", template: Optional[Dict[str, Any]] = None, template_fields: Optional[List[Dict[str, Any]]] = None):
    if not isinstance(cfg, dict):
        raise PdfValidationError("'cfg' provided to build_pdf must be a dictionary of configuration values.")
    if not isinstance(payload, dict):
        raise PdfValidationError("'payload' provided to build_pdf must be a dictionary of payload values.")

    config_model = PdfConfig.from_mapping(cfg)
    payload_model = PdfPayload.from_mapping(payload)

    service = PdfService(config_model, payload_model, currency_symbol)
    service.build(output_path, template, template_fields)


def _build_template_pdf(output_path, cfg, payload, currency_symbol, template, template_fields):
    c = canvas.Canvas(output_path, pagesize=A4)
    page_width, page_height = A4

    preview_path = template.get("preview_path")
    tpl_width = template.get("page_width") or page_width
    tpl_height = template.get("page_height") or page_height

    if preview_path and os.path.exists(preview_path):
        bg_image = ImageReader(preview_path)
        scale = min(page_width / tpl_width, page_height / tpl_height)
        draw_width = tpl_width * scale
        draw_height = tpl_height * scale
        offset_x = (page_width - draw_width) / 2
        offset_y = (page_height - draw_height) / 2
        c.drawImage(bg_image, offset_x, offset_y, width=draw_width, height=draw_height)
    else:
        draw_width = page_width
        draw_height = page_height
        offset_x = 0
        offset_y = 0

    def field_rect(field):
        left_ratio = field.get("left_ratio") or 0
        top_ratio = field.get("top_ratio") or 0
        width_ratio = field.get("width_ratio") or 0.1
        height_ratio = field.get("height_ratio") or 0.05

        left = offset_x + left_ratio * draw_width
        height_px = height_ratio * draw_height
        top_px = top_ratio * draw_height
        bottom = offset_y + draw_height - (top_px + height_px)
        return left, bottom, width_ratio * draw_width, height_px

    for field in template_fields:
        key = field.get("field_key")
        if not key:
            continue
        left, bottom, width, height = field_rect(field)
        # Special handling for logo artwork
        if key == "company_logo":
            logo_path = cfg.get("logo") or payload.get("company_logo")
            if logo_path and os.path.exists(logo_path):
                try:
                    logo_img = ImageReader(logo_path)
                    img_w, img_h = logo_img.getSize()
                    if img_w and img_h:
                        scale = min(width / img_w, height / img_h)
                        draw_w = img_w * scale
                        draw_h = img_h * scale
                        draw_x = left + (width - draw_w) / 2
                        draw_y = bottom + (height - draw_h) / 2
                        c.drawImage(logo_img, draw_x, draw_y, width=draw_w, height=draw_h, mask='auto')
                except Exception:
                    pass
            continue
        if key == "items_table":
            meta_raw = field.get("meta_json", {}) or {}
            if isinstance(meta_raw, str):
                try:
                    meta = json.loads(meta_raw)
                except Exception:
                    meta = {}
            else:
                meta = meta_raw
            columns = meta.get("columns") or ["sl", "item", "qty", "total"]
            col_width_ratios = meta.get("col_widths") if isinstance(meta, dict) else None
            _draw_items_table(c, payload, columns, left, bottom, width, height, currency_symbol, col_width_ratios)
        else:
            text = _resolve_field_value(key, payload, cfg, currency_symbol)
            if text:
                _draw_text_block(c, text, left, bottom, width, height, field)

    c.showPage()
    c.save()


def _draw_text_block(c, text, left, bottom, width, height, field):
    if not text:
        return
    font_size = float(field.get("font_size", 12))
    align = field.get("align", "left")
    style = ParagraphStyle(
        name="TplField",
        fontName=BASE_FONT,
        fontSize=font_size,
        alignment={"left": 0, "center": 1, "right": 2}.get(align, 0),
        textColor=colors.HexColor("#222222"),
    )
    safe_text = escape(str(text)).replace("\n", "<br/>")
    para = Paragraph(safe_text, style)
    para.wrapOn(c, width, height)
    para.drawOn(c, left, bottom)


def _draw_items_table(c, payload, columns, left, bottom, width, height, currency_symbol, col_width_ratios: Optional[List[float]] = None):
    items = payload.get("items", [])
    column_map = {opt["key"]: opt["label"] for opt in get_item_columns_static()}

    headers = [column_map.get(col, col.title()) for col in columns]
    data = [headers]
    for idx, item in enumerate(items, start=1):
        row = []
        for col in columns:
            if col == "sl":
                row.append(str(idx))
            elif col == "item":
                row.append(_safe_str(item.get("item", "")))
            elif col == "description":
                row.append(_safe_str(item.get("description", "")))
            elif col == "hsn_sac":
                row.append(_safe_str(item.get("hsn_sac", "")))
            elif col == "rate":
                rate = _coerce_float(item.get('rate', 0))
                row.append(f"{currency_symbol} {fmt_money(rate)}")
            elif col == "qty":
                qty = _coerce_float(item.get("qty", 0))
                row.append(fmt_qty(qty))
            elif col == "unit":
                row.append(_safe_str(item.get("unit", "")))
            elif col == "total":
                rate = _coerce_float(item.get("rate", 0))
                qty = _coerce_float(item.get("qty", 0))
                row.append(f"{currency_symbol} {fmt_money(rate * qty)}")
            else:
                row.append("")
        data.append(row)

    if len(data) == 1:
        data.append(["" for _ in columns])

    # Column widths: use ratios from template meta when provided
    if isinstance(col_width_ratios, list) and col_width_ratios and len(col_width_ratios) == len(columns):
        total = sum(r for r in col_width_ratios if isinstance(r, (int, float))) or len(columns)
        col_widths = [width * (float(r) / float(total)) for r in col_width_ratios]
    else:
        col_widths = [width / max(len(columns), 1)] * len(columns)

    table = Table(data, colWidths=col_widths)
    table_style_cmds = [
        ("FONT", (0, 0), (-1, -1), BASE_FONT, 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1976d2")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#d1e3ff")),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
    ]
    # Right-align numeric-like columns if present
    for idx, key in enumerate(columns):
        if key in ("rate", "qty", "total"):
            table_style_cmds.append(("ALIGN", (idx, 1), (idx, -1), "RIGHT"))
    table.setStyle(TableStyle(table_style_cmds))
    table.wrapOn(c, width, height)
    table.drawOn(c, left, bottom)


def _resolve_field_value(key, payload, cfg, currency_symbol):
    if key == "qtn_no":
        return payload.get("qtn_no")
    if key == "qtn_date":
        return payload.get("qtn_date")
    if key == "customer_name":
        return payload.get("customer_name")
    if key == "customer_address":
        return payload.get("customer_address")
    if key == "customer_contact":
        return payload.get("customer_contact")
    if key == "payment_terms":
        return payload.get("payment_terms")
    if key == "validity":
        return payload.get("validity")
    if key == "amount_in_words":
        return payload.get("amount_in_words")
    if key == "grand_total":
        return f"{currency_symbol} {fmt_money(float(payload.get('grand_total', 0) or 0))}"
    if key == "sub_total":
        return f"{currency_symbol} {fmt_money(float(payload.get('sub_total', 0) or 0))}"
    if key == "tax_amount":
        return f"{currency_symbol} {fmt_money(float(payload.get('tax_amount', 0) or 0))}"
    if key == "discount_amount":
        return f"{currency_symbol} {fmt_money(float(payload.get('discount_amount', 0) or 0))}"
    if key == "company_name":
        return cfg.get("company_name")
    if key == "company_address":
        return cfg.get("address") or cfg.get("company_address")
    if key == "company_contact":
        contacts = []
        if cfg.get("phone"):
            contacts.append(cfg.get("phone"))
        if cfg.get("email"):
            contacts.append(cfg.get("email"))
        return " | ".join(contacts)
    if key == "quotation_title":
        return cfg.get("quotation_title") or "QUOTATION"
    if key == "customer_details":
        parts = [payload.get("customer_name"), payload.get("customer_address"), payload.get("customer_contact")]
        return "\n".join(part for part in parts if part)
    if key == "signature_label":
        return cfg.get("signature_label")
    return payload.get(key) or cfg.get(key, "")


def get_item_columns_static():
    return [
        {"key": "sl", "label": "Sl. No"},
        {"key": "item", "label": "Item"},
        {"key": "description", "label": "Description"},
        {"key": "hsn_sac", "label": "HSN/SAC"},
        {"key": "rate", "label": "Rate"},
        {"key": "qty", "label": "Quantity"},
        {"key": "unit", "label": "Unit"},
        {"key": "total", "label": "Line Total"},
    ]


def _build_default_pdf(output_path, cfg, payload, currency_symbol="₹"):
    c = canvas.Canvas(output_path, pagesize=A4)
    width, height = A4

    # Modern background
    c.saveState()
    c.setFillColor(colors.HexColor('#f5f9ff'))
    c.rect(0, 0, width, height, fill=1, stroke=0)
    c.restoreState()

    # Header (solid color bar instead of gradient for compatibility)
    header_x = 10*mm
    header_y = height-50*mm
    header_w = width-20*mm
    header_h = 30*mm

    c.saveState()
    c.setFillColor(colors.HexColor('#1976d2'))
    c.rect(header_x, header_y, header_w, header_h, fill=1, stroke=0)
    c.restoreState()

    # Draw logo if available
    text_x = 15*mm  # default text start
    logo_path = cfg.get("logo", "")
    if logo_path and os.path.exists(logo_path):
        try:
            img = ImageReader(logo_path)
            img_w, img_h = img.getSize()
            # Target height for logo inside header
            target_h = 18*mm
            scale = target_h / float(img_h)
            draw_w = img_w * scale
            draw_h = target_h
            draw_x = header_x + 5*mm
            draw_y = header_y + (header_h - draw_h) / 2
            c.drawImage(img, draw_x, draw_y, width=draw_w, height=draw_h, mask='auto')
            text_x = draw_x + draw_w + 6*mm
        except Exception:
            # Fallback to default text position if logo fails
            text_x = 15*mm

    # Company name with better typography
    c.setFont(BASE_FONT, 16)
    c.setFillColor(colors.white)
    c.drawString(text_x, height - 36*mm, cfg.get("company_name", "Company Name"))

    # Contact info with icons
    if cfg.get('phone'):
        c.setFont(BASE_FONT, 9)
        c.drawRightString(width-15*mm, height - 36*mm, f"\u260E {cfg.get('phone', '')}")
    if cfg.get('email'):
        c.setFont(BASE_FONT, 9)
        c.drawRightString(width-15*mm, height - 42*mm, f"\u2709 {cfg.get('email', '')}")

    # Quotation title with better styling
    c.setFont(BASE_FONT, 22)
    c.setFillColor(colors.HexColor('#1976d2'))
    c.drawCentredString(width/2, height-70*mm, cfg.get('quotation_title', 'QUOTATION'))

    # Define column widths early
    item_col_widths = [12*mm, 40*mm, 40*mm, 20*mm, 18*mm, 18*mm, 18*mm, 24*mm]

    # Customer & meta (two-column table)
    cust_meta_data = [
        ["Customer:", payload.get('customer_name', ''), "Payment:", payload.get('payment_terms', '')],
        ["Address:", payload.get('customer_address', ''), "Contact:", payload.get('customer_contact', '')],
    ]
    cust_meta_table = Table(cust_meta_data, colWidths=[22*mm, 65*mm, 22*mm, 55*mm])
    cust_meta_table.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), BASE_FONT, 10),
        ("ALIGN", (0, 0), (-1, -1), "LEFT"),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor('#f9f9f9')),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("LINEBELOW", (0, 0), (-1, -1), 0.25, colors.HexColor('#cccccc')),
    ]))
    cust_meta_table.wrapOn(c, width-30*mm, 30*mm)
    cust_meta_table.drawOn(c, 15*mm, height-120*mm)

    # Items Table with HSN/SAC and Description columns
    data = [
        [Paragraph("Sl No", styles['TableHeader']), Paragraph("Item", styles['TableHeader']), Paragraph("Description", styles['TableHeader']), Paragraph("HSN/SAC", styles['TableHeader']), Paragraph("Rate", styles['TableHeader']), Paragraph("Qty", styles['TableHeader']), Paragraph("Unit", styles['TableHeader']), Paragraph("Total", styles['TableHeader'])]
    ]
    for i, it in enumerate(payload.get("items", []), start=1):
        rate = _coerce_float(it.get("rate", 0))
        qty = _coerce_float(it.get("qty", 0))
        unit = _safe_str(it.get("unit", "Nos"))
        total = rate * qty
        data.append([
            Paragraph(str(i), styles['TableCell']),
            Paragraph(_safe_str(it.get("item", "")), styles['TableCell']),
            Paragraph(_safe_str(it.get("description", "")), styles['TableCell']),
            Paragraph(_safe_str(it.get("hsn_sac", "")), styles['TableCell']),
            Paragraph(f"{currency_symbol} {fmt_money(rate)}", styles['TableCell']),
            Paragraph(fmt_qty(qty), styles['TableCell']),
            Paragraph(unit, styles['TableCell']),
            Paragraph(f"{currency_symbol} {fmt_money(total)}", styles['TableCell'])
        ])
    table = Table(data, colWidths=item_col_widths)
    table.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), BASE_FONT, 9),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor('#1976d2')),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor('#d1e3ff')),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.HexColor('#ffffff'), colors.HexColor('#f5f9ff')]),
        ("ALIGN", (4, 0), (7, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    table.wrapOn(c, width-30*mm, 30*mm)
    table.drawOn(c, 15*mm, height-200*mm)

    # Totals Table
    sub_total = _coerce_float(payload.get("sub_total", 0.0))
    tax_pct = _coerce_float(payload.get("tax_pct", 0.0))
    tax_amount = _coerce_float(payload.get("tax_amount", 0.0))
    discount_pct = _coerce_float(payload.get("discount_pct", 0.0))
    discount_amount = _coerce_float(payload.get("discount_amount", 0.0))
    grand_total = _coerce_float(payload.get("grand_total", 0.0))

    totals = [
        ["", "", "", "", Paragraph("Sub Total", styles['TableHeader']), Paragraph(f"{currency_symbol} {fmt_money(sub_total)}", styles['TableCell'])],
        ["", "", "", "", Paragraph(f"Tax ({tax_pct:.2f}%)", styles['TableHeader']), Paragraph(f"{currency_symbol} {fmt_money(tax_amount)}", styles['TableCell'])],
        ["", "", "", "", Paragraph(f"Discount ({discount_pct:.2f}%)", styles['TableHeader']), Paragraph(f"{currency_symbol} {fmt_money(discount_amount)}", styles['TableCell'])],
        ["", "", "", "", Paragraph("Grand Total", styles['TableHeader']), Paragraph(f"{currency_symbol} {fmt_money(grand_total)}", styles['TableCell'])],
    ]
    # 6 columns: map first four to the item table's first 4 widths, then split remaining into two cells
    totals_col_widths = [12*mm, 40*mm, 40*mm, 20*mm, (18*mm + 18*mm), (18*mm + 24*mm)]
    totals_tbl = Table(totals, colWidths=totals_col_widths)
    totals_tbl.setStyle(TableStyle([
        ("FONT", (0, 0), (-1, -1), BASE_FONT, 9),
        ("BACKGROUND", (4, 0), (5, 2), colors.HexColor('#ffffff')),
        ("BACKGROUND", (4, 3), (5, 3), colors.HexColor('#ffe082')),
        ("GRID", (4, 0), (-1, -1), 0.5, colors.HexColor('#d1e3ff')),
        ("ALIGN", (5, 0), (5, -1), "RIGHT"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    totals_tbl.wrapOn(c, width-30*mm, 30*mm)
    totals_tbl.drawOn(c, 15*mm, height-280*mm)

    # Amount in words (highlighted)
    amount_words_para = Paragraph(f"Amount in words: {payload.get('amount_in_words', '')}", styles['AmountWords'])
    amount_words_para.wrapOn(c, width-30*mm, 20*mm)
    amount_words_para.drawOn(c, 15*mm, height-320*mm)

    # Signature section
    c.setFont(BASE_FONT, 9)
    c.drawRightString(width-15*mm, height-350*mm, "For")
    c.setFont(BASE_FONT, 11)
    c.drawRightString(width-15*mm, height-360*mm, cfg.get("company_name", "Lavanya Emart"))
    c.setFont(BASE_FONT, 9)
    c.drawRightString(width-15*mm, height-370*mm, cfg.get("signature_label", "Authorized Signatory"))
    c.line(width-80*mm, height-375*mm, width-15*mm, height-375*mm)

    # Modern footer
    c.setFillColor(colors.HexColor('#1976d2'))
    c.setStrokeColor(colors.HexColor('#1976d2'))
    c.setLineWidth(0.5)
    c.line(10*mm, 20*mm, width-10*mm, 20*mm)
    c.setFont(BASE_FONT, 8)
    c.setFillColor(colors.HexColor('#666666'))
    c.drawCentredString(width/2, 12*mm, "Thank you for your business!")

    c.showPage()
    c.save()
