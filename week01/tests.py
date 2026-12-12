"""Unit tests for the student budget CLI."""

import unittest
from decimal import Decimal

from budget import classify_expense, format_report, parse_amount, summarize_expenses


class ParseAmountTests(unittest.TestCase):
    def test_rounds_half_up(self):
        self.assertEqual(parse_amount("1.005"), Decimal("1.01"))

    def test_rejects_invalid_nonfinite_and_nonpositive(self):
        for raw in ("abc", "NaN", "Infinity", "0", "-1", "0.001"):
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                parse_amount(raw)


class BudgetTests(unittest.TestCase):
    def test_classifies_and_normalizes_category(self):
        self.assertEqual(
            classify_expense("12.5", "  school   supplies "),
            ("school supplies", Decimal("12.50")),
        )

    def test_empty_summary(self):
        categories, total, count = summarize_expenses([])
        self.assertEqual((categories, total, count), ({}, Decimal("0.00"), 0))

    def test_category_and_overall_totals(self):
        records = [("food", Decimal("120.00")), ("travel", Decimal("80.00"))]
        categories, total, count = summarize_expenses(records)
        self.assertEqual(categories, {"food": Decimal("120.00"), "travel": Decimal("80.00")})
        self.assertEqual((total, count), (Decimal("200.00"), 2))

    def test_exact_limit_has_no_warning(self):
        report = format_report([("food", Decimal("50.00"))], Decimal("50.00"))
        self.assertNotIn("Warning:", report)

    def test_exceeded_limit_reports_difference(self):
        report = format_report(
            [("food", Decimal("120.00")), ("travel", Decimal("80.00"))],
            Decimal("180.00"),
        )
        self.assertIn("Total: 200.00", report)
        self.assertIn("Warning: over budget by 20.00", report)


if __name__ == "__main__":
    unittest.main()
