import pytest

from invoice_parser.extractors.generic import navigate_and_extract

def test_user_example():
    lines = [
        "Invoice Header",
        "Some details",
        "Total",
        "Amount: 100 €",
        "Tax: 19 €",
        "Footer",
    ]

    steps = [
        {"search-line": "[Aa]mount:"},
        {"back-search-line": "Total"},
        {"go-down": 1},
        {"extract": "([0-9]+)\\s*€"},
    ]

    assert navigate_and_extract(lines, steps) == "100"

def test_paybyphone_overview_total_match():
    lines = [
        "Genutzte Services",
        "Netto MwSt. Gesamt",
        "PayByPhone Servicegebühr 0,76 € 0,14 € 0,90 €",
        "Stadt Hamburg PayByPhone Parken 6,00 € 0,00 € 6,00 €",
        "Gesamtbetrag 0,14 € 6,76 € 6,90 €",
        "Other text",
    ]

    steps = [
        {"search-line": "Gesamtbetrag"},
        {"extract": {
            "regex": "([\\d.,]+)\\s*€",
            "match": 2,
        }},
    ]

    assert navigate_and_extract(lines, steps) == "6,76"


def test_paybyphone_overview_total_group():
    lines = [
        "Genutzte Services",
        "Netto MwSt. Gesamt",
        "PayByPhone Servicegebühr 0,76 € 0,14 € 0,90 €",
        "Stadt Hamburg PayByPhone Parken 6,00 € 0,00 € 6,00 €",
        "Gesamtbetrag 6,76 € 0,14 € 6,90 €",
        "Other text",
    ]

    steps = [
        {"search-line": "Gesamtbetrag"},
        {"extract": {
            "regex": "([\\d.,]+)\\s*€\\s*([\\d.,]+)\\s*€\\s*([\\d.,]+)\\s*€",
            "group": 2,
        }},
    ]

    assert navigate_and_extract(lines, steps) == "0,14"


# Detailed page style (single Gesamt)
def test_paybyphone_detailed_gesamt():
    lines = [
        "Service PayByPhone Servicegebühr",
        "Gesamt 0,90 €",
    ]

    steps = [
        {"search-line": "Gesamt"},
        {"extract": "([\\d.,]+)\\s*€"},
    ]

    assert navigate_and_extract(lines, steps) == "0,90"

# Tesla style
def test_tesla_total():
    lines = [
        "Teilsumme 27.86",
        "Gesamtsumme Steuern 5.29",
        "Gesamtbetrag (EUR) 33.15",
    ]

    steps = [
        {"search-line": "Gesamtbetrag"},
        {"extract": "([\\d.,]+)"},
    ]

    assert navigate_and_extract(lines, steps) == "33.15"

# Failure cases
def test_search_fails_mid_chain():
    lines = ["No Amount here", "Total", "Something 50 €"]

    steps = [
        {"search-line": "[Aa]mount:"},  # never finds
        {"back-search-line": "Total"},
        {"extract": ".*([0-9]+)"},
    ]

    assert navigate_and_extract(lines, steps) is None

def test_back_search_fails():
    lines = ["Amount: 100 €"]

    steps = [
        {"search-line": "[Aa]mount:"},
        {"back-search-line": "Total"},  # no Total before
        {"extract": ".*([0-9]+)"},
    ]

    assert navigate_and_extract(lines, steps) is None

def test_go_down_to_end():
    lines = ["Line 1", "Amount: 100 €"]

    steps = [
        {"go-down": 10},
        {"extract": "([0-9]+)"},
    ]

    assert navigate_and_extract(lines, steps) == '100'

