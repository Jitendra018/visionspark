# Student Budget CLI

A small interactive expense tracker built with Python 3.11+ and the standard library. It stores valid entries in memory for one session and reports totals by category, the overall total, and any amount over the spending limit.

## Setup

From this directory, create an isolated environment:

```powershell
py -3 -m venv .venv
.venv\Scripts\python.exe --version
```

No third-party packages are needed. On macOS or Linux, use `python3 -m venv .venv` and `.venv/bin/python` in the commands below. VS Code can use the `.venv` interpreter after selecting it with **Python: Select Interpreter**.

## Usage

```powershell
py -3 budget.py --limit 180
```

Enter an amount, then its category. Repeat for each expense and enter `done` at the amount prompt to print the summary. Invalid amounts and blank categories are skipped without removing earlier valid entries. The limit must be finite and nonnegative; omit it to use a zero limit.

## Example sessions

Three reproducible input/output examples are in [sample_sessions.txt](sample_sessions.txt). The requested food 120, travel 80, limit 180 example totals 200.00 and reports 20.00 over budget.

## Rounding policy

Amounts are parsed with `Decimal` and each accepted expense is rounded to two decimal places using `ROUND_HALF_UP`. Thus `1.005` becomes `1.01`; nonfinite, zero, negative, malformed, and positive values that round to zero are rejected. Category and overall totals are sums of those rounded entries. The limit is also rounded to cents.

## Test evidence

Run the standard-library unit tests with:

```powershell
py -3 -m unittest -v
```

The suite covers empty input, exact and exceeded limits, malformed and nonpositive values, category aggregation, and half-up rounding.

## Limitations

This is a local learning exercise: entries are not saved after the process exits, categories are free-form, and it does not handle currencies, receipts, or concurrent users. It is not accounting software.
