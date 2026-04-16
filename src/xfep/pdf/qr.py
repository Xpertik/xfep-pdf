"""QR code generation for SUNAT electronic documents."""

from __future__ import annotations

import base64
import io
from typing import Any

import segno

from xfep.models import (
    Boleta,
    CreditNote,
    DebitNote,
    DispatchGuide,
    Invoice,
)
from xfep.models.enums import TipoDocIdentidad, TipoDocumento


def _get_tipo_documento(document: Any) -> str:
    """Return SUNAT tipo documento code for the document."""
    if isinstance(document, Invoice):
        return TipoDocumento.FACTURA.value
    if isinstance(document, Boleta):
        return TipoDocumento.BOLETA.value
    if isinstance(document, CreditNote):
        return TipoDocumento.NOTA_CREDITO.value
    if isinstance(document, DebitNote):
        return TipoDocumento.NOTA_DEBITO.value
    if isinstance(document, DispatchGuide):
        return TipoDocumento.GUIA_REMISION.value
    raise ValueError(f"Unsupported document type for QR: {type(document).__name__}")


def build_qr_string(
    document: Any,
    company: Any,
    *,
    correlativo: int,
    total_igv: str = "0.00",
    total_venta: str = "0.00",
) -> str:
    """Build the SUNAT QR code string.

    Format: RUC|TIPO_DOC|SERIE|NUMERO|IGV|TOTAL|FECHA|TIPO_DOC_CLIENTE|NUM_DOC_CLIENTE

    Args:
        document: An xfep-models document instance.
        company: A Company instance (emisor).
        correlativo: Document sequential number.
        total_igv: Total IGV formatted as string (e.g. "18.00").
        total_venta: Total sale amount formatted as string (e.g. "118.00").

    Returns:
        Pipe-separated QR string per SUNAT specification.
    """
    tipo_doc = _get_tipo_documento(document)

    # Get client info — DispatchGuide uses 'destinatario' instead of 'client'
    if isinstance(document, DispatchGuide):
        client = document.destinatario
    else:
        client = document.client

    fecha = document.fecha_emision.strftime("%Y-%m-%d")

    parts = [
        company.ruc,
        tipo_doc,
        document.serie,
        str(correlativo),
        total_igv,
        total_venta,
        fecha,
        client.tipo_documento.value if hasattr(client.tipo_documento, "value") else str(client.tipo_documento),
        client.numero_documento,
    ]
    return "|".join(parts)


def generate_qr_base64(qr_text: str, *, scale: int = 4) -> str:
    """Generate a QR code as a base64-encoded PNG string.

    Args:
        qr_text: The text content for the QR code.
        scale: Scale factor for the QR image (default 4).

    Returns:
        Base64-encoded PNG string suitable for embedding in HTML img src.
    """
    qr = segno.make(qr_text)
    buffer = io.BytesIO()
    qr.save(buffer, kind="png", scale=scale, border=1)
    buffer.seek(0)
    b64 = base64.b64encode(buffer.read()).decode("ascii")
    return b64
