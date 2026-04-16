"""Tests for PdfGenerator."""

import pytest

from xfep.models import (
    Boleta,
    Company,
    CreditNote,
    DebitNote,
    DispatchGuide,
    Invoice,
    VoidedDocument,
)
from xfep.pdf import PdfGenerator


class TestPdfGenerator:
    """Tests for PdfGenerator.generate method."""

    @pytest.fixture
    def gen(self) -> PdfGenerator:
        return PdfGenerator()

    def test_invoice_returns_pdf_bytes(
        self, gen: PdfGenerator, invoice: Invoice, company: Company
    ) -> None:
        result = gen.generate(invoice, company)
        assert isinstance(result, bytes)
        assert result[:5] == b"%PDF-"

    def test_boleta_returns_pdf_bytes(
        self, gen: PdfGenerator, boleta: Boleta, company: Company
    ) -> None:
        result = gen.generate(boleta, company)
        assert isinstance(result, bytes)
        assert result[:5] == b"%PDF-"

    def test_credit_note_returns_pdf_bytes(
        self, gen: PdfGenerator, credit_note: CreditNote, company: Company
    ) -> None:
        result = gen.generate(credit_note, company)
        assert isinstance(result, bytes)
        assert result[:5] == b"%PDF-"

    def test_debit_note_returns_pdf_bytes(
        self, gen: PdfGenerator, debit_note: DebitNote, company: Company
    ) -> None:
        result = gen.generate(debit_note, company)
        assert isinstance(result, bytes)
        assert result[:5] == b"%PDF-"

    def test_dispatch_guide_returns_pdf_bytes(
        self, gen: PdfGenerator, dispatch_guide: DispatchGuide, company: Company
    ) -> None:
        result = gen.generate(dispatch_guide, company)
        assert isinstance(result, bytes)
        assert result[:5] == b"%PDF-"

    def test_unsupported_type_raises_value_error(
        self, gen: PdfGenerator, company: Company
    ) -> None:
        with pytest.raises(ValueError, match="Unsupported document type"):
            gen.generate("not a document", company)  # type: ignore[arg-type]

    def test_pdf_is_non_empty(
        self, gen: PdfGenerator, invoice: Invoice, company: Company
    ) -> None:
        result = gen.generate(invoice, company)
        assert len(result) > 100  # PDF should have substantial content

    def test_correlativo_parameter(
        self, gen: PdfGenerator, invoice: Invoice, company: Company
    ) -> None:
        result = gen.generate(invoice, company, correlativo=42)
        assert isinstance(result, bytes)
        assert result[:5] == b"%PDF-"
