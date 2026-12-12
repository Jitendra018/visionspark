# Week 2: Inventory CSV and JSON Processor

This standard-library project reads inventory from CSV or a JSON array, validates each record, and writes a deterministic JSON report. It streams CSV rows, retains only accepted records and rejection details, and publishes output through a temporary sibling file followed by an atomic replace.

## Input contract

Each record has `sku`, `name`, `quantity`, and `price` fields. CSV requires those headers. JSON input must be an array of objects with the same fields. Unknown columns or properties are ignored. SKU is trimmed and compared case-sensitively; the first valid record for a SKU is accepted and later duplicates are rejected. Names are trimmed and runs of whitespace are collapsed.

Quantity must be a whole nonnegative integer. Price must be a finite nonnegative decimal; it is not rounded. For exact monetary precision in JSON, encode `price` as a string such as `"12.50"`. The report stores prices and stock values as decimal strings. CSV rejection `row` numbers use `csv.DictReader.line_num`, which is the physical ending line for quoted multiline records; JSON rejection rows are 1-based array positions. Rejections contain only the row, optional SKU, and reason.

An empty CSV file is treated as an empty dataset and produces a zero-value report. A nonempty CSV with missing required headers fails with a clear error.

## Setup and use

Python 3.11+ is sufficient; no third-party dependencies are required.

```powershell
py -3 -m venv .venv
py -3 week02/processor.py week02/fixtures/inventory.csv week02/reports/inventory_report.json
```

The example fixture includes a quoted comma, Unicode name, duplicate SKU, and invalid quantity and price. To read JSON, pass a `.json` array file as the source. Optionally export accepted records back to CSV:

```powershell
py -3 week02/processor.py week02/fixtures/inventory.csv week02/reports/inventory_report.json --csv-output week02/reports/accepted.csv
```

The JSON report includes `accepted_records`, `rejected_rows`, `product_stock_value`, and `total_stock_value`. Accepted records are sorted by SKU for repeatable output. Product values are `quantity × price`; invalid records do not contribute. A JSON input example is provided at `fixtures/inventory.json`.

## Tests and example output

Run from the repository root:

```powershell
py -3 -m unittest discover -s week02/tests -v
```

The tests cover quoted commas, Unicode, empty input, missing headers, duplicates, invalid values, JSON input, and CSV export. Generate the example report with the command above; reports are written under `reports/` and are not required as fixtures.

## Limitations

The processor stores accepted records and rejection details in memory, so memory grows with the number of accepted records and rejected rows. CSV ingestion itself is streamed. Rejection details are not capped. Currency codes, locale-specific number formats, SKU case normalization, database persistence, and power-loss durability are outside this learning exercise.
