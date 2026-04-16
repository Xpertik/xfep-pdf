"""Tests for QR code generation."""

import base64

from xfep.models import Company, Invoice
from xfep.pdf.qr import build_qr_string, generate_qr_base64


class TestBuildQrString:
    """Tests for build_qr_string function."""

    def test_invoice_qr_format(
        self, invoice: Invoice, company: Company
    ) -> None:
        result = build_qr_string(
            invoice,
            company,
            correlativo=123,
            total_igv="18.00",
            total_venta="118.00",
        )
        parts = result.split("|")
        assert len(parts) == 9
        assert parts[0] == "20123456789"  # RUC
        assert parts[1] == "01"  # Tipo doc (Factura)
        assert parts[2] == "F001"  # Serie
        assert parts[3] == "123"  # Correlativo
        assert parts[4] == "18.00"  # IGV
        assert parts[5] == "118.00"  # Total
        assert parts[6] == "2024-01-15"  # Fecha
        assert parts[7] == "6"  # Tipo doc cliente (RUC)
        assert parts[8] == "20987654321"  # Num doc cliente

    def test_qr_string_pipe_separated(
        self, invoice: Invoice, company: Company
    ) -> None:
        result = build_qr_string(
            invoice, company, correlativo=1, total_igv="0.00", total_venta="0.00"
        )
        assert result.count("|") == 8

    def test_dispatch_guide_qr(
        self, dispatch_guide, company: Company
    ) -> None:
        result = build_qr_string(
            dispatch_guide, company, correlativo=1
        )
        parts = result.split("|")
        assert parts[1] == "09"  # Guía de remisión
        assert parts[7] == "6"  # Tipo doc destinatario (RUC)


class TestGenerateQrBase64:
    """Tests for generate_qr_base64 function."""

    def test_returns_valid_base64(self) -> None:
        result = generate_qr_base64("test|data|here")
        # Should be valid base64
        decoded = base64.b64decode(result)
        # PNG starts with \x89PNG
        assert decoded[:4] == b"\x89PNG"

    def test_different_inputs_produce_different_qr(self) -> None:
        qr1 = generate_qr_base64("input1")
        qr2 = generate_qr_base64("input2")
        assert qr1 != qr2
