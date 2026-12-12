"""Validate inventory records from CSV or JSON and write an atomic JSON report."""

from __future__ import annotations

import argparse
import csv
from decimal import Decimal, InvalidOperation
import json
import os
from pathlib import Path
import tempfile
from typing import Any, Iterable, Mapping

REQUIRED_FIELDS = ("sku", "name", "quantity", "price")
ZERO = Decimal("0.00")


def _clean_text(value: Any, field: str) -> str:
    if value is None or value == "":
        return ""
    if not isinstance(value, str):
        raise ValueError(f"{field} must be text")
    return " ".join(value.split())


def _parse_quantity(value: Any) -> int:
    if isinstance(value, bool):
        raise ValueError("quantity must be a whole nonnegative integer")
    if isinstance(value, int):
        quantity = value
    elif isinstance(value, str):
        try:
            quantity = int(value.strip())
        except ValueError as exc:
            raise ValueError("quantity must be a whole nonnegative integer") from exc
    else:
        raise ValueError("quantity must be a whole nonnegative integer")
    if quantity < 0:
        raise ValueError("quantity must be nonnegative")
    return quantity


def _parse_price(value: Any) -> Decimal:
    if value is None or isinstance(value, bool):
        raise ValueError("price must be a finite nonnegative decimal")
    try:
        price = Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("price must be a finite nonnegative decimal") from exc
    if not price.is_finite() or price < 0:
        raise ValueError("price must be finite and nonnegative")
    return price


def _normalize_record(raw: Mapping[str, Any], row_number: int) -> tuple[dict[str, Any] | None, dict[str, Any] | None]:
    sku = ""
    try:
        sku = _clean_text(raw.get("sku"), "SKU")
        if not sku:
            raise ValueError("SKU is required")
        name = _clean_text(raw.get("name"), "name")
        if not name:
            raise ValueError("name is required")
        quantity = _parse_quantity(raw.get("quantity"))
        price = _parse_price(raw.get("price"))
        return {
            "sku": sku,
            "name": name,
            "quantity": quantity,
            "price": str(price),
            "stock_value": str(price * quantity),
        }, None
    except ValueError as exc:
        rejection = {"row": row_number, "reason": str(exc)}
        if sku:
            rejection["sku"] = sku
        return None, rejection


def _build_report(rows: Iterable[tuple[int, Mapping[str, Any]]]) -> dict[str, Any]:
    accepted: list[dict[str, Any]] = []
    rejected: list[dict[str, Any]] = []
    seen_skus: set[str] = set()

    for row_number, raw in rows:
        record, rejection = _normalize_record(raw, row_number)
        if rejection is not None:
            rejected.append(rejection)
            continue

        assert record is not None
        sku = record["sku"]
        if sku in seen_skus:
            duplicate = {"row": row_number, "sku": sku, "reason": "duplicate SKU; first valid row is kept"}
            rejected.append(duplicate)
            continue
        seen_skus.add(sku)
        accepted.append(record)

    accepted.sort(key=lambda item: (item["sku"].casefold(), item["sku"]))
    product_values = [
        {"sku": item["sku"], "name": item["name"], "stock_value": item["stock_value"]}
        for item in accepted
    ]
    total = sum((Decimal(item["stock_value"]) for item in accepted), ZERO)
    return {
        "accepted_records": accepted,
        "rejected_rows": rejected,
        "product_stock_value": product_values,
        "total_stock_value": str(total),
    }


def aggregate_csv(source: Path) -> dict[str, Any]:
    """Read CSV rows as a stream and return normalized records and rejections."""
    with source.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None:
            return _build_report([])

        headers = {header.strip() for header in reader.fieldnames if header is not None}
        missing = set(REQUIRED_FIELDS) - headers
        if missing:
            raise ValueError(f"missing required CSV header(s): {', '.join(sorted(missing))}")

        def rows() -> Iterable[tuple[int, Mapping[str, Any]]]:
            for row in reader:
                # DictReader line_num is the physical ending line, including quoted newlines.
                normalized_row = {
                    key.strip(): value for key, value in row.items() if key is not None
                }
                yield reader.line_num, normalized_row

        return _build_report(rows())


def aggregate_json(source: Path) -> dict[str, Any]:
    """Read a UTF-8 JSON array of inventory objects and return a normalized report."""
    with source.open("r", encoding="utf-8") as file:
        payload = json.load(file, parse_float=Decimal, parse_int=int)
    if not isinstance(payload, list):
        raise ValueError("JSON input must be an array of inventory objects")
    rows: list[tuple[int, Mapping[str, Any]]] = []
    for index, record in enumerate(payload, start=1):
        if not isinstance(record, dict):
            rows.append((index, {}))
        else:
            rows.append((index, record))
    return _build_report(rows)


def aggregate(source: Path) -> dict[str, Any]:
    """Choose a reader based on the file suffix (.csv or .json)."""
    suffix = source.suffix.casefold()
    if suffix == ".csv":
        return aggregate_csv(source)
    if suffix == ".json":
        return aggregate_json(source)
    raise ValueError("input file must have a .csv or .json extension")


def write_report(report: Mapping[str, Any], target: Path) -> None:
    """Publish UTF-8 JSON atomically using a temporary sibling file."""
    target.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="\n",
            dir=target.parent,
            prefix=f".{target.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)
            json.dump(report, file, ensure_ascii=False, indent=2, sort_keys=True)
            file.write("\n")
        os.replace(temp_path, target)
        temp_path = None
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def export_csv(report_source: Path, target: Path) -> None:
    """Export accepted records from a generated report back to CSV."""
    with report_source.open("r", encoding="utf-8") as file:
        report = json.load(file)
    if not isinstance(report, dict) or not isinstance(report.get("accepted_records"), list):
        raise ValueError("report JSON must contain an accepted_records array")

    target.parent.mkdir(parents=True, exist_ok=True)
    temp_path: Path | None = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=target.parent,
            prefix=f".{target.name}.",
            suffix=".tmp",
            delete=False,
        ) as file:
            temp_path = Path(file.name)
            writer = csv.DictWriter(file, fieldnames=REQUIRED_FIELDS, extrasaction="ignore")
            writer.writeheader()
            for record in report["accepted_records"]:
                writer.writerow({field: record.get(field, "") for field in REQUIRED_FIELDS})
        os.replace(temp_path, target)
        temp_path = None
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate and report inventory from CSV or JSON.")
    parser.add_argument("source", type=Path, help="input .csv or JSON array file")
    parser.add_argument("target", type=Path, help="output JSON report file")
    parser.add_argument("--csv-output", type=Path, help="also export accepted records to this CSV")
    args = parser.parse_args(argv)
    try:
        report = aggregate(args.source)
        write_report(report, args.target)
        if args.csv_output:
            # The report is written first, then reused as the documented export schema.
            export_csv(args.target, args.csv_output)
    except (OSError, json.JSONDecodeError, csv.Error, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
