"""xfep-pdf — PDF representation generator for Peruvian electronic invoicing.

Public API::

    from xfep.pdf import PdfGenerator

    gen = PdfGenerator()
    pdf_bytes = gen.generate(invoice, company)
"""

from .generator import PdfGenerator
from .qr import build_qr_string, generate_qr_base64

__all__ = ["PdfGenerator", "build_qr_string", "generate_qr_base64"]
