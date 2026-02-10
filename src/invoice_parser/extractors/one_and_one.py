from decimal import Decimal
from pathlib import Path

from invoice_parser.extractors.common import InvoiceData
from invoice_parser.log import get_logger

log = get_logger(__name__)

def one_and_one_extract(file_name: Path, values: dict) -> list[InvoiceData]:
    name_mobile = "Handy-Vertrag: 31703311"
    name_dsl = "Internet"
    date = values["date"]
    brutto_mobile = values["bruttoMobile"]
    brutto_dsl = values["bruttoDSL"]
    vat_rate = Decimal("0.19")  # 1&1 berechnet immer 19% MwSt, auch für DSL

    return [
        InvoiceData(name_mobile, date, brutto_mobile, vat_rate, None, None, file_name),
        InvoiceData(name_dsl, date, brutto_dsl, vat_rate, None, None, None),
    ]

