"""PdfGenerator — renders xfep-models documents to PDF bytes."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from jinja2 import Environment, FileSystemLoader

from xfep.models import (
    Boleta,
    CreditNote,
    DebitNote,
    DispatchGuide,
    Invoice,
)
from xfep.models.enums import TipoDocumento

from .amounts import compute_line_amounts, compute_totals
from .qr import build_qr_string, generate_qr_base64

# Template file mapping by model type
_TEMPLATE_MAP: dict[type, str] = {
    Invoice: "invoice.html",
    Boleta: "invoice.html",
    CreditNote: "credit_note.html",
    DebitNote: "debit_note.html",
    DispatchGuide: "dispatch.html",
}

# Document type labels for display
_DOC_LABELS: dict[type, str] = {
    Invoice: "FACTURA ELECTRÓNICA",
    Boleta: "BOLETA DE VENTA ELECTRÓNICA",
    CreditNote: "NOTA DE CRÉDITO ELECTRÓNICA",
    DebitNote: "NOTA DE DÉBITO ELECTRÓNICA",
    DispatchGuide: "GUÍA DE REMISIÓN ELECTRÓNICA",
}


def _html_to_pdf(html: str) -> bytes:
    """Convert HTML string to PDF bytes.

    Tries weasyprint first; falls back to reportlab if unavailable.
    """
    try:
        from weasyprint import HTML  # type: ignore[import-untyped]

        return HTML(string=html).write_pdf()
    except ImportError:
        pass

    # Fallback: reportlab
    try:
        from reportlab.lib.pagesizes import A4  # type: ignore[import-untyped]
        from reportlab.platypus import SimpleDocTemplate, Paragraph  # type: ignore[import-untyped]
        from reportlab.lib.styles import getSampleStyleSheet  # type: ignore[import-untyped]
        import io

        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        # Minimal fallback: render HTML as plain text paragraphs
        # Strip HTML tags for basic rendering
        import re

        text = re.sub(r"<[^>]+>", " ", html)
        text = re.sub(r"\s+", " ", text).strip()
        story = [Paragraph(text[:4000], styles["Normal"])]
        doc.build(story)
        return buffer.getvalue()
    except ImportError:
        raise RuntimeError(
            "Neither weasyprint nor reportlab is installed. "
            "Install one: pip install 'xfep-pdf[weasyprint]' or pip install 'xfep-pdf[reportlab]'"
        )


class PdfGenerator:
    """Renders xfep-models document instances to PDF bytes.

    Usage::

        from xfep.pdf import PdfGenerator
        from xfep.models import Invoice, Company

        gen = PdfGenerator()
        pdf_bytes = gen.generate(invoice, company)
    """

    def __init__(self) -> None:
        templates_dir = Path(__file__).parent / "templates"
        self._env = Environment(
            loader=FileSystemLoader(str(templates_dir)),
            autoescape=True,
            keep_trailing_newline=False,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self._env.filters["fmt_amount"] = lambda v: f"{v:,.2f}"
        self._env.filters["fmt_date"] = lambda d: d.strftime("%d/%m/%Y")

    def generate(
        self,
        document: Invoice | Boleta | CreditNote | DebitNote | DispatchGuide,
        company: Any,
        *,
        correlativo: int = 1,
        logo: bytes | None = None,
    ) -> bytes:
        """Render document to PDF bytes.

        Args:
            document: An xfep-models document instance.
            company: A Company instance (emisor).
            correlativo: Sequential number within the serie (default 1).
            logo: Optional company logo as PNG/JPEG bytes.

        Returns:
            PDF file bytes.

        Raises:
            ValueError: If the document type is not supported.
        """
        doc_type = type(document)
        template_name = _TEMPLATE_MAP.get(doc_type)
        if template_name is None:
            raise ValueError(f"Unsupported document type: {doc_type.__name__}")

        template = self._env.get_template(template_name)
        context = self._build_context(document, company, correlativo, logo)
        html = template.render(**context)

        return _html_to_pdf(html)

    def _build_context(
        self,
        document: Any,
        company: Any,
        correlativo: int,
        logo: bytes | None,
    ) -> dict[str, Any]:
        """Build Jinja2 template context from document + company."""
        import base64

        doc_type = type(document)
        ctx: dict[str, Any] = {
            "doc": document,
            "company": company,
            "correlativo": correlativo,
            "doc_label": _DOC_LABELS.get(doc_type, "DOCUMENTO"),
            "doc_number": f"{document.serie}-{correlativo:08d}",
        }

        # Logo as base64
        if logo:
            ctx["logo_b64"] = base64.b64encode(logo).decode("ascii")
        else:
            ctx["logo_b64"] = None

        # CPE documents (Invoice, Boleta, CreditNote, DebitNote)
        if isinstance(document, (Invoice, Boleta, CreditNote, DebitNote)):
            ctx["tipo_documento"] = (
                TipoDocumento.FACTURA.value
                if isinstance(document, Invoice)
                else TipoDocumento.BOLETA.value
                if isinstance(document, Boleta)
                else TipoDocumento.NOTA_CREDITO.value
                if isinstance(document, CreditNote)
                else TipoDocumento.NOTA_DEBITO.value
            )

            line_amounts = compute_line_amounts(document.detalles)
            totals = compute_totals(document.detalles, line_amounts)
            ctx["line_amounts"] = line_amounts
            ctx["totals"] = totals

            # QR code
            qr_string = build_qr_string(
                document,
                company,
                correlativo=correlativo,
                total_igv=f"{totals['total_igv']:.2f}",
                total_venta=f"{totals['total_venta']:.2f}",
            )
            ctx["qr_b64"] = generate_qr_base64(qr_string)
            ctx["qr_string"] = qr_string

            # Note-specific fields
            if isinstance(document, (CreditNote, DebitNote)):
                ctx["doc_afectado"] = f"{document.num_doc_afectado}"
                ctx["motivo"] = document.des_motivo

        elif isinstance(document, DispatchGuide):
            qr_string = build_qr_string(
                document, company, correlativo=correlativo
            )
            ctx["qr_b64"] = generate_qr_base64(qr_string)
            ctx["qr_string"] = qr_string

        return ctx
