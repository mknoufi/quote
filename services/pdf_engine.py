"""
Advanced PDF Processing Engine
Features: Multi-format support, templates, digital signatures, and optimization
"""

import io
import os
import logging
from typing import Dict, List, Any, Optional, Union, Tuple
from pathlib import Path
from datetime import datetime
from dataclasses import dataclass
from enum import Enum
import asyncio
from concurrent.futures import ThreadPoolExecutor
import base64

# PDF Libraries
from reportlab.lib.pagesizes import A4, letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, mm
from reportlab.lib.colors import Color, HexColor
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Image, KeepTogether, Frame, PageTemplate
)
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

# Image processing
from PIL import Image as PILImage, ImageDraw, ImageFont
import qrcode

# PDF manipulation
import PyPDF2
import fitz  # PyMuPDF

from config.settings import get_settings
from core.cache import cached, get_cache
from services.template_engine import TemplateEngine

logger = logging.getLogger(__name__)


class PDFFormat(str, Enum):
    """PDF format options"""
    A4 = "A4"
    LETTER = "LETTER"
    LEGAL = "LEGAL"
    CUSTOM = "CUSTOM"


class PDFOrientation(str, Enum):
    """PDF orientation options"""
    PORTRAIT = "PORTRAIT"
    LANDSCAPE = "LANDSCAPE"


@dataclass
class PDFDimensions:
    """PDF page dimensions"""
    width: float
    height: float
    unit: str = "mm"

    def to_points(self) -> Tuple[float, float]:
        """Convert to points (ReportLab units)"""
        if self.unit == "mm":
            return (self.width * mm, self.height * mm)
        elif self.unit == "inch":
            return (self.width * inch, self.height * inch)
        else:
            return (self.width, self.height)


@dataclass
class PDFStyle:
    """PDF styling configuration"""
    font_family: str = "Helvetica"
    font_size: int = 12
    line_spacing: float = 1.2
    margin_top: float = 20
    margin_bottom: float = 20
    margin_left: float = 20
    margin_right: float = 20
    color_primary: str = "#2c3e50"
    color_secondary: str = "#7f8c8d"
    color_accent: str = "#3498db"


@dataclass
class QuotationData:
    """Quotation data structure"""
    quotation_number: str
    date: str
    validity: str
    customer_name: str
    customer_address: str
    customer_contact: str
    items: List[Dict[str, Any]]
    subtotal: float
    tax_percentage: float
    tax_amount: float
    discount_percentage: float
    discount_amount: float
    total: float
    amount_in_words: str
    terms_conditions: str
    company_info: Dict[str, str]
    logo_path: Optional[str] = None
    signature_path: Optional[str] = None


class AdvancedPDFGenerator:
    """Advanced PDF generator with modern features"""

    def __init__(self):
        self.settings = get_settings()
        self.cache = get_cache()
        self.template_engine = TemplateEngine()
        self._register_fonts()
        self._setup_styles()

    def _register_fonts(self):
        """Register custom fonts"""
        try:
            # Register common fonts
            font_paths = [
                "assets/fonts/DejaVuSans.ttf",
                "assets/fonts/DejaVuSans-Bold.ttf",
                "assets/fonts/DejaVuSerif.ttf"
            ]

            for font_path in font_paths:
                if os.path.exists(font_path):
                    font_name = Path(font_path).stem
                    pdfmetrics.registerFont(TTFont(font_name, font_path))
                    logger.info(f"Registered font: {font_name}")
        except Exception as e:
            logger.warning(f"Could not register custom fonts: {e}")

    def _setup_styles(self):
        """Setup PDF styles"""
        self.styles = getSampleStyleSheet()

        # Custom styles
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=HexColor('#2c3e50')
        ))

        self.styles.add(ParagraphStyle(
            name='CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            textColor=HexColor('#34495e')
        ))

        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['Normal'],
            fontSize=11,
            spaceAfter=6,
            textColor=HexColor('#2c3e50')
        ))

    @cached(ttl=3600, key_prefix="pdf_template")
    def generate_quotation_pdf(self, data: QuotationData,
                              template_name: str = "modern",
                              include_signature: bool = False,
                              include_qr_code: bool = False) -> bytes:
        """Generate quotation PDF with advanced features"""
        try:
            buffer = io.BytesIO()

            # Create PDF document
            doc = SimpleDocTemplate(
                buffer,
                pagesize=A4,
                rightMargin=20*mm,
                leftMargin=20*mm,
                topMargin=20*mm,
                bottomMargin=20*mm
            )

            # Build content
            content = self._build_quotation_content(
                data, template_name, include_signature, include_qr_code
            )

            # Generate PDF
            doc.build(content)

            pdf_bytes = buffer.getvalue()
            buffer.close()

            # Optimize PDF if enabled
            if self.settings.pdf.optimize_images:
                pdf_bytes = self._optimize_pdf(pdf_bytes)

            return pdf_bytes

        except Exception as e:
            logger.error(f"PDF generation failed: {e}")
            raise

    def _build_quotation_content(self, data: QuotationData,
                                template_name: str,
                                include_signature: bool,
                                include_qr_code: bool) -> List[Any]:
        """Build quotation content elements"""
        content = []

        # Header with logo
        if data.logo_path and os.path.exists(data.logo_path):
            logo = Image(data.logo_path, width=2*inch, height=1*inch)
            content.append(logo)
            content.append(Spacer(1, 20))

        # Company information
        content.extend(self._build_company_header(data.company_info))

        # Quotation title and details
        content.append(Paragraph("QUOTATION", self.styles['CustomTitle']))
        content.append(Spacer(1, 20))

        # Quotation details table
        content.extend(self._build_quotation_details(data))
        content.append(Spacer(1, 20))

        # Customer information
        content.extend(self._build_customer_info(data))
        content.append(Spacer(1, 20))

        # Items table
        content.extend(self._build_items_table(data.items))
        content.append(Spacer(1, 20))

        # Totals
        content.extend(self._build_totals_section(data))
        content.append(Spacer(1, 20))

        # Terms and conditions
        if data.terms_conditions:
            content.extend(self._build_terms_section(data.terms_conditions))
            content.append(Spacer(1, 20))

        # QR Code
        if include_qr_code:
            content.extend(self._build_qr_code(data))

        # Signature
        if include_signature and data.signature_path:
            content.extend(self._build_signature_section(data.signature_path))

        return content

    def _build_company_header(self, company_info: Dict[str, str]) -> List[Any]:
        """Build company header section"""
        content = []

        # Company name
        if company_info.get('name'):
            content.append(Paragraph(
                f"<b>{company_info['name']}</b>",
                self.styles['CustomHeading']
            ))

        # Company details
        details = []
        if company_info.get('address'):
            details.append(company_info['address'])
        if company_info.get('phone'):
            details.append(f"Phone: {company_info['phone']}")
        if company_info.get('email'):
            details.append(f"Email: {company_info['email']}")
        if company_info.get('website'):
            details.append(f"Website: {company_info['website']}")

        for detail in details:
            content.append(Paragraph(detail, self.styles['CustomBody']))

        content.append(Spacer(1, 20))
        return content

    def _build_quotation_details(self, data: QuotationData) -> List[Any]:
        """Build quotation details section"""
        content = []

        details_data = [
            ['Quotation No:', data.quotation_number],
            ['Date:', data.date],
            ['Valid Until:', data.validity]
        ]

        details_table = Table(details_data, colWidths=[2*inch, 3*inch])
        details_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))

        content.append(details_table)
        return content

    def _build_customer_info(self, data: QuotationData) -> List[Any]:
        """Build customer information section"""
        content = []

        content.append(Paragraph("Bill To:", self.styles['CustomHeading']))
        content.append(Paragraph(data.customer_name, self.styles['CustomBody']))

        if data.customer_address:
            content.append(Paragraph(data.customer_address, self.styles['CustomBody']))

        if data.customer_contact:
            content.append(Paragraph(f"Contact: {data.customer_contact}", self.styles['CustomBody']))

        return content

    def _build_items_table(self, items: List[Dict[str, Any]]) -> List[Any]:
        """Build items table"""
        content = []

        content.append(Paragraph("Items:", self.styles['CustomHeading']))

        # Table headers
        headers = ['S.No', 'Description', 'Qty', 'Rate', 'Amount']

        # Table data
        table_data = [headers]
        for i, item in enumerate(items, 1):
            row = [
                str(i),
                item.get('description', ''),
                str(item.get('quantity', 0)),
                f"₹{item.get('rate', 0):.2f}",
                f"₹{item.get('amount', 0):.2f}"
            ]
            table_data.append(row)

        # Create table
        items_table = Table(table_data, colWidths=[0.5*inch, 3*inch, 0.8*inch, 1*inch, 1*inch])
        items_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        content.append(items_table)
        return content

    def _build_totals_section(self, data: QuotationData) -> List[Any]:
        """Build totals section"""
        content = []

        totals_data = [
            ['Subtotal:', f"₹{data.subtotal:.2f}"],
            ['Tax ({data.tax_percentage}%):', f"₹{data.tax_amount:.2f}"],
            ['Discount ({data.discount_percentage}%):', f"₹{data.discount_amount:.2f}"],
            ['Total:', f"₹{data.total:.2f}"]
        ]

        totals_table = Table(totals_data, colWidths=[2*inch, 1.5*inch])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 11),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))

        content.append(totals_table)

        # Amount in words
        if data.amount_in_words:
            content.append(Spacer(1, 10))
            content.append(Paragraph(
                f"<b>Amount in words:</b> {data.amount_in_words}",
                self.styles['CustomBody']
            ))

        return content

    def _build_terms_section(self, terms: str) -> List[Any]:
        """Build terms and conditions section"""
        content = []

        content.append(Paragraph("Terms & Conditions:", self.styles['CustomHeading']))
        content.append(Paragraph(terms, self.styles['CustomBody']))

        return content

    def _build_qr_code(self, data: QuotationData) -> List[Any]:
        """Build QR code section"""
        content = []

        try:
            # Create QR code
            qr_data = {
                'quotation_number': data.quotation_number,
                'date': data.date,
                'total': data.total,
                'customer': data.customer_name
            }

            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(json.dumps(qr_data))
            qr.make(fit=True)

            qr_img = qr.make_image(fill_color="black", back_color="white")

            # Save QR code to buffer
            qr_buffer = io.BytesIO()
            qr_img.save(qr_buffer, format='PNG')
            qr_buffer.seek(0)

            # Add to PDF
            qr_image = Image(qr_buffer, width=1*inch, height=1*inch)
            content.append(qr_image)
            content.append(Paragraph("Scan for digital copy", self.styles['CustomBody']))

        except Exception as e:
            logger.warning(f"QR code generation failed: {e}")

        return content

    def _build_signature_section(self, signature_path: str) -> List[Any]:
        """Build signature section"""
        content = []

        try:
            if os.path.exists(signature_path):
                signature_img = Image(signature_path, width=2*inch, height=1*inch)
                content.append(signature_img)
                content.append(Paragraph("Digital Signature", self.styles['CustomBody']))
        except Exception as e:
            logger.warning(f"Signature image loading failed: {e}")

        return content

    def _optimize_pdf(self, pdf_bytes: bytes) -> bytes:
        """Optimize PDF for smaller file size"""
        try:
            # This is a placeholder for PDF optimization
            # In production, you might use tools like Ghostscript or PDFtk
            return pdf_bytes
        except Exception as e:
            logger.warning(f"PDF optimization failed: {e}")
            return pdf_bytes

    async def generate_pdf_async(self, data: QuotationData, **kwargs) -> bytes:
        """Async PDF generation"""
        loop = asyncio.get_event_loop()
        with ThreadPoolExecutor() as executor:
            return await loop.run_in_executor(
                executor, self.generate_quotation_pdf, data, **kwargs
            )

    def merge_pdfs(self, pdf_files: List[bytes]) -> bytes:
        """Merge multiple PDFs into one"""
        try:
            merger = PyPDF2.PdfMerger()

            for pdf_bytes in pdf_files:
                pdf_buffer = io.BytesIO(pdf_bytes)
                merger.append(pdf_buffer)

            output_buffer = io.BytesIO()
            merger.write(output_buffer)
            merger.close()

            return output_buffer.getvalue()

        except Exception as e:
            logger.error(f"PDF merge failed: {e}")
            raise

    def extract_text_from_pdf(self, pdf_bytes: bytes) -> str:
        """Extract text from PDF"""
        try:
            pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")
            text = ""

            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]
                text += page.get_text()

            pdf_document.close()
            return text

        except Exception as e:
            logger.error(f"Text extraction failed: {e}")
            return ""

    def add_digital_signature(self, pdf_bytes: bytes, signature_data: str) -> bytes:
        """Add digital signature to PDF"""
        try:
            # This is a placeholder for digital signature implementation
            # In production, you would use proper digital signature libraries
            logger.info("Digital signature feature not yet implemented")
            return pdf_bytes

        except Exception as e:
            logger.error(f"Digital signature failed: {e}")
            raise

    def watermark_pdf(self, pdf_bytes: bytes, watermark_text: str) -> bytes:
        """Add watermark to PDF"""
        try:
            pdf_document = fitz.open(stream=pdf_bytes, filetype="pdf")

            for page_num in range(pdf_document.page_count):
                page = pdf_document[page_num]

                # Add watermark
                watermark = page.new_shape()
                watermark.draw_rect(page.rect)
                watermark.finish(fill=fitz.pdfcolor["lightgray"], color=fitz.pdfcolor["lightgray"])
                page.draw_shape(watermark)

                # Add watermark text
                text_rect = fitz.Rect(0, 0, page.rect.width, page.rect.height)
                page.insert_text(
                    text_rect.get_center(),
                    watermark_text,
                    fontsize=50,
                    color=fitz.pdfcolor["lightgray"],
                    rotate=45
                )

            output_buffer = io.BytesIO()
            pdf_document.save(output_buffer)
            pdf_document.close()

            return output_buffer.getvalue()

        except Exception as e:
            logger.error(f"Watermarking failed: {e}")
            raise


# Global PDF generator instance
_pdf_generator: Optional[AdvancedPDFGenerator] = None


def get_pdf_generator() -> AdvancedPDFGenerator:
    """Get PDF generator instance (singleton)"""
    global _pdf_generator
    if _pdf_generator is None:
        _pdf_generator = AdvancedPDFGenerator()
    return _pdf_generator
