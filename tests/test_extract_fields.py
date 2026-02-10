import pytest

from datetime import datetime
from decimal import Decimal
import yaml

from invoice_parser.extractors.generic import extract_fields

def test_extract_fields():
    yaml_config_text = """
        Tesla:
            detection:
                filename_contains: ["Tesla"]
                keywords: ["XP7YGCEKXXXXXXXXX"] # Vehicle Identification Number
            fields:
                date:
                    - search-line: "Rechnungsdatum"
                    - extract: "\\\\d{4}/\\\\d{2}/\\\\d{2}|\\\\d{2}\\\\.\\\\d{2}\\\\.\\\\d{4}"
                      date-format: "%Y/%m/%d"
                brutto:
                    - search-line: "Gesamtbetrag"
                    - extract: "([\\\\d.,]+)"
                      number: "en"
                price:
                    - search-line: "Stromgebühr"
                    - extract: "([\\\\d.,]+) / kWh"
                      number: "en"
                charge_amount:
                    - try:
                        - search-line: "NOT FOUND"
                        - extract: "/ kWh ([\\\\d.,]+)"
                          number: "en"
                    - try:
                        - search-line: "Stromgebühr"
                        - extract: "/ kWh ([\\\\d.,]+) kWh"
                          number: "en"
                is_germany:
                    - search-line: "Tesla Germany"
    """

    yaml_config = yaml.safe_load(yaml_config_text)

    pdf_text = """
        === Page 1 ===
        Rechnung
        Tesla France S.a. r.l.
        103 Route de Mantes Rechnungsnummer 4031P00XXXXXXXX
        78240 Chambourcy , FR Rechnungsdatum 2025/08/17
        Verkauft an Ladestation
        me@yahoo.com S/N: GF22XXXXXXXXXX - 2 / 250 kW DC
        Fahrzeugidentifikationsnummer: XP7YGCEKXXXXXXXXX
        Preis/Einheit Gesamt mtl.
        Event-Datum Beschreibung Anzahl Steuern (%)
        (EUR) (EUR)
        2025/08/17 Stromgebühr 0.225060 / kWh 47.8420 kWh 20 10.76
        Teilsumme 10.76
        Gesamtsumme Steuern 2.15
        Gesamtbetrag (EUR) 12.91
        Code Steuerpflichtiger Gesamtbetrag (EUR) Steuern (%) Steuerbetrag (EUR) Beschreibung
        FRSR 10.76 20.00 2.15 Örtlicher MwSt. Standardsatz
    """

    assert extract_fields(pdf_text, yaml_config["Tesla"]["fields"]) == {
        "date": datetime(2025, 8, 17),
        "brutto": Decimal("12.91"),
        "price": Decimal("0.225060"),
        "charge_amount": Decimal("47.8420"),
        "is_germany": None,
    }


