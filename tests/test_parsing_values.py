import pytest

from datetime import datetime
from decimal import Decimal

from invoice_parser.extractors.generic import (
    parse_amount,
    match_provider,
    parse_date,
)

def test_parse_amount():
    assert parse_amount("1.234,56 €", "de") == Decimal("1234.56")
    assert parse_amount("1,234.56 €", "en") == Decimal("1234.56")
    assert parse_amount("100,50", "de") == Decimal("100.50")
    assert parse_amount("100.50", "en") == Decimal("100.50")
    assert parse_amount("0", "de") == Decimal("0")
    assert parse_amount("", "de") == Decimal("0")


def test_parse_date():
    assert parse_date("15.08.2023") == datetime(2023, 8, 15)
    assert parse_date("August 15, 2023") == datetime(2023, 8, 15)
    assert parse_date("Januar 15, 2023") == datetime(2023, 1, 15)
    assert parse_date("invalid date") is None


def test_detect_provider():
    config_detection = {
        "filename_contains": ["testprovider"],
        "keywords": ["Foo", "Bar"],
    }

    assert match_provider("This is a Foo invoice", "invoice_testprovider.pdf", config_detection) == True
    assert match_provider("This is a Bar invoice", "invoice_testprovider.pdf", config_detection) == True
    assert match_provider("This is a Other invoice", "invoice_testprovider.pdf", config_detection) == False
    assert match_provider("This is a Foo invoice", "invoice_other.pdf", config_detection) == False





