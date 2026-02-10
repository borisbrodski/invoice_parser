import pytest
from pathlib import Path

from invoice_parser.extractors.generic import extract_full_text

FIXTURES_DIR = Path(__file__).parent.parent / "fixtures"

# Collect all PDFs dynamically
PDF_FILES = [p.name for p in FIXTURES_DIR.glob("*.pdf")]


@pytest.mark.parametrize("pdf_filename", PDF_FILES, ids=lambda x: x)
def test_extract_full_text(pdf_filename: str):
    pdf_path = FIXTURES_DIR / pdf_filename

    text = extract_full_text(pdf_path)

    # Save extracted text next to the PDF for easy review/comparison
    txt_path = FIXTURES_DIR / pdf_filename.replace(".pdf", "_extracted.txt")
    txt_path.write_text(text, encoding="utf-8")
    print(f"\nExtracted text saved to: {txt_path}")

    # Basic sanity checks
    assert isinstance(text, str)
    assert len(text) > 300  # reasonable minimum for real invoices

    # Generic checks that apply to all invoices
    assert any(word in text for word in ["Rechnung", "Invoice", "Facture"])  # multilingual
    assert "Boris Brodski" in text or "Boris Brodsky" in text  # recipient name

    # Provider-specific smoke tests
    lower_text = text.lower()
    if "paybyphone" in pdf_filename.lower():
        assert "paybyphone" in lower_text
        assert "servicegebühr" in lower_text or "servicegebühr" in text
        assert "gesamt" in lower_text
        assert "€" in text
    elif "tesla" in pdf_filename.lower():
        assert "tesla" in lower_text
        assert any(curr in text for curr in ["€", "EUR"])
    # Add more provider branches later (e.g. 181/1&1)
