from decimal import Decimal
from pathlib import Path

from invoice_parser.extractors.common import InvoiceData
from invoice_parser.log import get_logger

log = get_logger(__name__)

def tesla_connectivity_extract(file_name: Path, values: dict) -> list[InvoiceData]:

    date = values["date"]
    name = f"Premium-Konnektivität - {date.strftime('%Y/%m')}"
    brutto = values["brutto"]
    vat_rate   = values.get("vat_rate", Decimal("0")) / 100
    vat_amount = values.get("vat_amount", Decimal("0"))
    netto      = values.get("netto", Decimal("0"))

    return [InvoiceData(name, date, brutto, vat_rate, vat_amount, netto, file_name)]

