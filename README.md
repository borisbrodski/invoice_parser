# Process invoices (PDFs) and extract data

Initialize the project and set up the environment using uv.

```bash
uv sync
uv pip install -e . 
```

Run tests

```bash
uv run pytest
```

Test with all invoices in the `fixtures` folder

```bash
uv run invoice-parser process-dir fixtures/
```

