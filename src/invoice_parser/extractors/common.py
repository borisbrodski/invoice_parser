import requests

from datetime import date

from datetime import datetime
from decimal import Decimal
from pathlib import Path


class InvoiceData:
    def __init__(self, name: str, date: datetime, brutto: Decimal, vat_rate: Decimal, vat_amount: Decimal | None, netto: Decimal | None, filename: Path | None):
        self.name = name
        self.date = date
        self.brutto = brutto
        self.vat_rate = vat_rate
        self.vat_amount = vat_amount
        self.netto = netto
        self.filename = filename


def usd_to_eur_rate(
    invoice_date: date,
    *,
    fallback_to_latest: bool = True,
) -> Decimal:
    """
    Get USD / EUR rate using historical exchange rate for the given invoice date.
    
    Uses frankfurter.app (free, no API key, reliable ECB-based rates).
    If exact date has no rate (weekend/holiday), frankfurter returns the latest available.
    """

    date_str = invoice_date.isoformat()
    url = f"https://api.frankfurter.app/{date_str}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()

        if "rates" not in data or "EUR" not in data["rates"]:
            raise ValueError("EUR rate not found in response")

        rate = Decimal(str(data["rates"]["EUR"]))
        return rate

    except requests.RequestException as e:
        if fallback_to_latest:
            # Fallback: use latest available rate
            latest_url = "https://api.frankfurter.app/latest?from=USD&to=EUR"
            try:
                latest_resp = requests.get(latest_url, timeout=10)
                latest_resp.raise_for_status()
                latest_data = latest_resp.json()
                rate = Decimal(str(latest_data["rates"]["EUR"]))
                return rate
            except Exception:
                raise RuntimeError(f"Failed to fetch latest rate after error: {e}")
        else:
            raise RuntimeError(f"Failed to fetch exchange rate for {date_str}: {e}")
