from decimal import Decimal
from pathlib import Path

from invoice_parser.extractors.common import InvoiceData
from invoice_parser.log import get_logger

log = get_logger(__name__)

def pay_by_phone_extract(file_name: Path, values: dict) -> list[InvoiceData]:
    name1 = f"Park {values['from1']} - {values['to1']}"
    date1 = values["date1"]
    brutto1 = values["brutto1"]
    vat_rate1 = values.get("vat_rate1", Decimal(0)) / 100
    vat_amount1 = values.get("vat_amount1", Decimal(0))
    netto1 = values.get("netto1", Decimal(0))

    name2 = f"Park {values['from2']} - {values['to2']}"
    date2 = values["date2"]
    brutto2 = values["brutto2"]
    vat_rate2 = values.get("vat_rate2", Decimal(0)) / 100
    vat_amount2 = values.get("vat_amount2", Decimal(0))
    netto2 = values.get("netto2", Decimal(0))

    return [
        InvoiceData(name1, date1, brutto1, vat_rate1, vat_amount1, netto1, file_name),
        InvoiceData(name2, date2, brutto2, vat_rate2, vat_amount2, netto2, None),
    ]

