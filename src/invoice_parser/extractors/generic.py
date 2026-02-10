from datetime import datetime
from typing import List, Dict

from decimal import Decimal
from pathlib import Path
import yaml
import re

from invoice_parser.extractors.common import InvoiceData
from invoice_parser.extractors.grok import grok_extract
from invoice_parser.extractors.ionos import ionos_extract
from invoice_parser.extractors.meine_rechnung import meine_rechnung_extract
from invoice_parser.extractors.one_and_one import one_and_one_extract
from invoice_parser.extractors.pay_by_phone import pay_by_phone_extract
import dateparser
import pdfplumber
import logging

from invoice_parser.extractors.tesla_connectivity import tesla_connectivity_extract
from invoice_parser.extractors.tesla_sc import tesla_sc_extract
from invoice_parser.log import get_logger

log = get_logger(__name__)

GERMAN_FORMAT = "%d.%m.%Y"
EXTRACTORS = {
    "tesla-sc": tesla_sc_extract,
    "tesla-connectivity": tesla_connectivity_extract,
    "pay-by-phone": pay_by_phone_extract,
    "one-and-one": one_and_one_extract,
    "ionos": ionos_extract,
    "meine-rechnung": meine_rechnung_extract,
    "grok": grok_extract,
}

FieldValue = str | datetime | Decimal | None

_CONFIG_PATH = Path(__file__).parent / "providers.yaml"
with open(_CONFIG_PATH, encoding="utf-8") as f:
    PROVIDERS = yaml.safe_load(f)


def parse_amount(raw: str, locale: str) -> Decimal:
    if not raw:
        return Decimal("0")
    cleaned = re.sub(r"[^\d.,-]", "", raw)          # remove €, spaces, etc.
    if locale == "de":
        cleaned = cleaned.replace(".", "").replace(",", ".")  # German format
    else:
        cleaned = cleaned.replace(",", "")
    try:
        return Decimal(cleaned)
    except Exception:
        log.warning(f"Failed to parse amount from '{raw}' (cleaned: '{cleaned}')")
        return Decimal("0")


def parse_date(raw: str) -> datetime | None:
    parsed = dateparser.parse(raw, languages=["de", "en"])
    if not parsed:
        logging.warning(f"Failed to parse date from '{raw}'")
        return None

    return parsed.replace(hour=0, minute=0, second=0, microsecond=0)


def match_provider(text: str, filename: str, detect_config: dict) -> bool:
    text_lower = text.lower()
    filename_lower = filename.lower()

    filename_keywords = detect_config.get("filename_contains", [])
    text_keywords = detect_config.get("keywords", [])
    return any(substr.lower() in filename_lower for substr in filename_keywords) and any(keyword.lower() in text_lower for keyword in text_keywords)



def navigate_and_extract(lines: List[str], steps: List[dict]) -> FieldValue:
    current = -1

    for step in steps:
        if "search-line" in step:
            value = step["search-line"]
            pattern = re.compile(value, re.IGNORECASE)
            for i in range(current + 1, len(lines)):
                if pattern.search(lines[i]):
                    current = i
                    break
            else:
                return None

        elif "back-search-line" in step:
            value = step["back-search-line"]
            pattern = re.compile(value, re.IGNORECASE)
            for i in range(current - 1, -1, -1):
                if pattern.search(lines[i]):
                    current = i
                    break
            else:
                return None

        elif "go-up" in step:
            value = step["go-up"]
            current = max(current - int(value), 0)

        elif "go-down" in step:
            value = step["go-down"]
            current = min(current + int(value), len(lines) - 1)

        elif "extract" in step:
            value = step["extract"]
            if current < 0 or current >= len(lines):
                return None

            if isinstance(value, dict):
                regex = value["regex"]
                match_idx = value.get("match", 1) - 1  # 0-based
                group_idx = value.get("group", -1)
            else:
                regex = value
                match_idx = 0
                group_idx = -1

            # Find all sequential non-overlapping matches
            pos = 0
            matches = []
            while True:
                result = re.search(regex, lines[current][pos:])
                if not result:
                    break
                matches.append(result)
                pos += result.end()

            if match_idx >= len(matches):
                return None

            selected_match = matches[match_idx]

            if group_idx > 0:
                try:
                    return selected_match.group(group_idx)
                except IndexError:
                    log.warning(f"Group {group_idx} not found")
                    return None
            else:
                # Default: first group if exists, else whole match
                if selected_match.groups():
                    return parse_value(selected_match.group(1), step)
                else:
                    return parse_value(selected_match.group(0), step)
        else:
            log.error(f"Unknown step type: {step}")

    return None


def parse_value(raw: str, step: Dict) -> FieldValue:
    if "date-format" in step:
        date_format = step["date-format"]
        if date_format == "auto":
            return parse_date(raw)
        try:
            date = datetime.strptime(raw, date_format)
            return date
        except Exception as e:
            log.warning(f"Error parsing date from '{raw}': {e}")
            return raw

    if "number" in step:
        number_locale = step["number"]
        return parse_amount(raw, number_locale)

    return raw.strip()



def extract_fields(pdf_text: str, fields_config: dict) -> Dict[str, FieldValue]:
    lines = [line.strip() for line in pdf_text.splitlines() if line.strip()]

    extracted = {}
    for field_name, steps in fields_config.items():
        if "try" in steps[0]:
            for try_steps in steps:
                value = navigate_and_extract(lines, try_steps["try"])
                if value is not None:
                    break
        else:
            value = navigate_and_extract(lines, steps)
        extracted[field_name] = value

    log.debug(f"Extracted fields: {extracted}")
    return extracted


def extract_full_text(pdf_path: Path) -> str:
    """
    Generic text extraction for any invoice PDF.
    Uses pdfplumber which preserves reading order very well on native text PDFs.
    Returns concatenated text from all pages with page separators.
    """
    old_log_level = logging.getLogger().level
    logging.getLogger().setLevel(logging.INFO)
    try:
        with pdfplumber.open(pdf_path) as pdf:
            pages = []
            for i, page in enumerate(pdf.pages, start=1):
                page_text = page.extract_text(x_tolerance=3, y_tolerance=3) or ""  # better horizontal/vertical alignment
                if page_text.strip():
                    pages.append(f"\n=== Page {i} ===\n{page_text.strip()}\n")
            return "\n".join(pages).strip()
    finally:
        logging.getLogger().setLevel(old_log_level)



def print_invoices(invoices: List[InvoiceData], printer = print):
    for invoice in invoices:
        print_invoice(invoice, printer)


def format_german(amount: Decimal | float | int, decimals: int = 2) -> str:
    """Format as German: thousands dot, comma decimal, always 2 decimals."""
    us_format = f"{Decimal(amount):,.{decimals}f}"
    return us_format.replace(",", "TEMP").replace(".", ",").replace("TEMP", ".")


def print_invoice(invoice: InvoiceData, printer = print):

    columns = [
        invoice.name,
        invoice.date.strftime(GERMAN_FORMAT) if invoice.date else "",
        format_german(invoice.brutto)
    ]
    columns.append(format_german(invoice.vat_rate) if invoice.vat_rate else "0")
    if invoice.vat_rate > 0:
        calculated_vat_amount = invoice.brutto * invoice.vat_rate / (1 + invoice.vat_rate)
        if invoice.vat_amount is not None and abs(calculated_vat_amount - invoice.vat_amount) > Decimal("0.01"):
            log.warning(f"VAT amount mismatch for '{invoice.name}': calculated {calculated_vat_amount:.2f} vs extracted {invoice.vat_amount:.2f}")
        columns.append(format_german(calculated_vat_amount))

        calculated_netto = invoice.brutto - calculated_vat_amount
        if invoice.netto is not None and abs(calculated_netto - invoice.netto) > Decimal("0.01"):
            log.warning(f"Netto amount mismatch for '{invoice.name}': calculated {calculated_netto:.2f} vs extracted {invoice.netto:.2f}")
        columns.append(format_german(calculated_netto))
    else:
        columns.append("0")
        columns.append(format_german(invoice.brutto))

    columns.append(str(invoice.filename) if invoice.filename else "")

    printer("\t".join(columns))



def process_pdf(pdf_path: Path) -> list[InvoiceData]:
    invoices = []
    text = extract_full_text(pdf_path)
    try:
        for provider_name, provider_config in PROVIDERS.items():
            if match_provider(text, pdf_path.name, provider_config.get("detection", {})):
                fields = extract_fields(text, provider_config.get("fields", {}))
                extractor_name = provider_config.get("extractor", "generic")
                log.debug(f"Provider: {provider_name} / Extractor '{extractor_name}'")
                extractor_func = EXTRACTORS.get(extractor_name)
                if extractor_func:
                    new_invoices = extractor_func(pdf_path.absolute(), fields)
                    invoices.extend(new_invoices)
                else:
                    log.warning(f"No extractor function found for '{extractor_name}'")
    except Exception as e:
        log.error(f"Error processing {pdf_path.name}: {e}")
        log.error(f"Extracted text was:\n{text}")
        raise e

    return invoices

