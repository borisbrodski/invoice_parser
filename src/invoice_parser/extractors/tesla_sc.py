from decimal import Decimal
from pathlib import Path

from invoice_parser.extractors.common import InvoiceData
from invoice_parser.log import get_logger

log = get_logger(__name__)

def tesla_sc_extract(file_name: Path, values: dict) -> list[InvoiceData]:

    name = f"Supercharger ({values['charge_amount']:.1f} kWh/{values['price']:.2f})"
    date = values["date"]
    brutto = values["brutto"]
    log.debug(f"Is Germany: {values.get('is_germany')}")
    if values.get("is_germany"):
        vat_rate = Decimal("0.19")
        vat_amount = brutto * vat_rate / (1 + vat_rate)
        netto      = brutto - vat_amount
    else:
        vat_rate   = Decimal("0")
        vat_amount = None
        netto      = None

    return [InvoiceData(name, date, brutto, vat_rate, vat_amount, netto, file_name)]

