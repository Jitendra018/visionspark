import csv
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from week02.processor import aggregate, aggregate_csv, aggregate_json, export_csv, write_report


class InventoryProcessorTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)

    def tearDown(self):
        self.temp_dir.cleanup()

    def write_csv(self, name, text):
        path = self.root / name
        path.write_text(text, encoding="utf-8", newline="")
        return path

    def test_quoted_comma_unicode_and_stock_value(self):
        source = self.write_csv(
            "quoted.csv",
            'sku,name,quantity,price\nX1,"Cup, large",2,1.25\nX2,Café cup,3,2.00\n',
        )
        report = aggregate_csv(source)
        self.assertEqual(report["accepted_records"][0]["name"], "Cup, large")
        self.assertEqual(report["accepted_records"][1]["name"], "Café cup")
        self.assertEqual(report["total_stock_value"], "8.50")

    def test_missing_header_raises_clear_error(self):
        source = self.write_csv("missing.csv", "sku,name\nA1,Widget\n")
        with self.assertRaisesRegex(ValueError, "missing required CSV header"):
            aggregate_csv(source)

    def test_empty_file_returns_empty_report(self):
        source = self.write_csv("empty.csv", "")
        report = aggregate_csv(source)
        self.assertEqual(report["accepted_records"], [])
        self.assertEqual(report["rejected_rows"], [])
        self.assertEqual(report["total_stock_value"], "0.00")

    def test_duplicate_sku_rejects_later_row(self):
        source = self.write_csv(
            "duplicate.csv",
            "sku,name,quantity,price\nA1,First,2,3.00\nA1,Second,4,5.00\n",
        )
        report = aggregate_csv(source)
        self.assertEqual([r["name"] for r in report["accepted_records"]], ["First"])
        self.assertEqual(report["rejected_rows"][0]["row"], 3)
        self.assertIn("duplicate SKU", report["rejected_rows"][0]["reason"])

    def test_invalid_values_are_rejected_with_row_and_reason(self):
        source = self.write_csv(
            "invalid.csv",
            "sku,name,quantity,price\nA1,Negative,-1,1\nA2,Bad price,2,Infinity\n",
        )
        report = aggregate_csv(source)
        self.assertEqual([r["row"] for r in report["rejected_rows"]], [2, 3])
        self.assertEqual(len(report["accepted_records"]), 0)

    def test_json_input_uses_same_validation_pipeline(self):
        source = self.root / "input.json"
        source.write_text(
            json.dumps([
                {"sku": "S1", "name": "  Café   mug ", "quantity": 2, "price": "3.10"},
                {"sku": "S1", "name": "Duplicate", "quantity": 1, "price": "3.10"},
            ], ensure_ascii=False),
            encoding="utf-8",
        )
        report = aggregate_json(source)
        self.assertEqual(report["accepted_records"][0]["name"], "Café mug")
        self.assertEqual(report["rejected_rows"][0]["row"], 2)
        self.assertEqual(report["total_stock_value"], "6.20")

    def test_report_write_and_csv_round_trip_values(self):
        source = self.write_csv("source.csv", 'sku,name,quantity,price\nR1,"Pen, red",3,0.40\n')
        report = aggregate(source)
        report_path = self.root / "reports" / "report.json"
        csv_path = self.root / "reports" / "roundtrip.csv"
        write_report(report, report_path)
        export_csv(report_path, csv_path)
        with csv_path.open(encoding="utf-8", newline="") as file:
            row = next(csv.DictReader(file))
        self.assertEqual(row, {"sku": "R1", "name": "Pen, red", "quantity": "3", "price": "0.40"})
        self.assertFalse(list(report_path.parent.glob("*.tmp")))


if __name__ == "__main__":
    unittest.main()
