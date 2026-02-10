import typer
from pathlib import Path

from invoice_parser.extractors.generic import print_invoices, process_pdf
from invoice_parser.log import get_logger

log = get_logger(__name__)

app = typer.Typer(
    name="invoice-parser",
    help="Extract key fields from PDF invoices (total, VAT, date, etc.)",
    add_completion=False,
)

@app.command()
def process(
    pdf_paths: list[Path] = typer.Argument(
        ..., 
        help="One or more PDF files or folders (folders will process all *.pdf inside)",
        exists=True,
        readable=True,
    ),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Enable verbose logging"
    ),
):
    """Process a single PDF."""
    if verbose:
        import logging
        logging.getLogger().setLevel(logging.DEBUG)

    if not pdf_paths:
        typer.echo(f"No PDF files provided. Please provide at least one PDF file or folder.")
        raise typer.Exit(code=1)

    invoices = []
    for pdf_path in pdf_paths:
        log.debug(f"Processing {pdf_path.name}...")
        invoices.extend(process_pdf(pdf_path))

    log.info(f"Generated {len(invoices)} invoices from {len(pdf_paths)} PDF files.")

    typer.echo()
    print_invoices(invoices, typer.echo)
    typer.echo()


@app.command()
def process_dir(
    pdf_dir_path: Path = typer.Argument(help="Path to the dir with PDFs"),
    verbose: bool = typer.Option(
        False, "--verbose", "-v", help="Enable verbose logging"
    ),
):
    """Parse all PDFs in a folder."""
    pdfs = list(pdf_dir_path.glob("*.pdf"))
    pdfs.sort()
    process(pdfs, verbose=verbose)



if __name__ == "__main__":
    app()
