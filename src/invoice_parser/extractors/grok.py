from decimal import Decimal
from pathlib import Path

from invoice_parser.extractors.common import InvoiceData, usd_to_eur_rate
from invoice_parser.log import get_logger

log = get_logger(__name__)

def grok_extract(file_name: Path, values: dict) -> list[InvoiceData]:
    date = values["date"]
    name = f"SuperGrok {date.strftime('%Y/%m')}"
    brutto_dollar = values["brutto_dollar"]
    rate = usd_to_eur_rate(date)
    brutto = (brutto_dollar * rate)
    vat_rate = Decimal("0")

    return [InvoiceData(name, date, brutto, vat_rate, None, None, file_name)]

