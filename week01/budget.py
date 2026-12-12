"""Interactive student budget tracker using exact decimal arithmetic."""

from __future__ import annotations

import argparse
from collections.abc import Iterable
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP

CENT = Decimal("0.01")
ZERO = Decimal("0.00")


def parse_amount(raw: str) -> Decimal:
    """Parse and round a finite positive amount to cents."""
    try:
        amount = Decimal(raw.strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError("enter a valid number") from exc
    if not amount.is_finite():
        raise ValueError("amount must be finite")
    if amount <= 0:
        raise ValueError("amount must be greater than zero")
    try:
        rounded = amount.quantize(CENT, rounding=ROUND_HALF_UP)
    except InvalidOperation as exc:
        raise ValueError("amount is too large to process") from exc
    if rounded <= ZERO:
        raise ValueError("amount rounds to zero")
    return rounded


def parse_category(raw: str) -> str:
    """Normalize a category and reject blank labels."""
    category = " ".join(raw.strip().split())
    if not category:
        raise ValueError("category cannot be blank")
    return category


def classify_expense(raw_amount: str, raw_category: str) -> tuple[str, Decimal]:
    """Validate one input record and return (category, amount)."""
    return parse_category(raw_category), parse_amount(raw_amount)


def summarize_expenses(
    expenses: Iterable[tuple[str, Decimal]],
) -> tuple[dict[str, Decimal], Decimal, int]:
    """Return category totals, overall total, and valid entry count."""
    categories: dict[str, Decimal] = {}
    count = 0
    for category, amount in expenses:
        categories[category] = categories.get(category, ZERO) + amount
        count += 1
    total = sum(categories.values(), ZERO)
    return categories, total, count


def format_report(
    expenses: Iterable[tuple[str, Decimal]], limit: Decimal
) -> str:
    """Build a report; warn only when total spending exceeds the limit."""
    categories, total, count = summarize_expenses(expenses)
    lines = ["Budget summary", f"Entries: {count}", "Category totals:"]
    if categories:
        ordered = sorted(categories.items(), key=lambda item: item[0].casefold())
        lines.extend(f"  {category}: {amount:.2f}" for category, amount in ordered)
    else:
        lines.append("  (none)")
    lines.extend((f"Total: {total:.2f}", f"Limit: {limit:.2f}"))
    if total > limit:
        lines.append(f"Warning: over budget by {total - limit:.2f}")
    return "\n".join(lines)


def run_session(limit: Decimal, input_fn=input, output_fn=print) -> int:
    """Read expense entries until done; invalid entries do not affect totals."""
    expenses: list[tuple[str, Decimal]] = []
    output_fn("Enter an amount and category. Type 'done' as the amount to finish.")
    while True:
        raw_amount = input_fn("Amount (or done): ").strip()
        if raw_amount.casefold() == "done":
            break
        raw_category = input_fn("Category: ")
        try:
            expenses.append(classify_expense(raw_amount, raw_category))
        except ValueError as exc:
            output_fn(f"Invalid entry: {exc}. This entry was skipped.")
    output_fn(format_report(expenses, limit))
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Track expenses against a spending limit.")
    parser.add_argument("--limit", default="0", help="spending limit (default: 0)")
    args = parser.parse_args(argv)
    try:
        limit = parse_amount(args.limit) if args.limit != "0" else ZERO
    except ValueError as exc:
        parser.error(f"invalid --limit: {exc}")
    return run_session(limit)


if __name__ == "__main__":
    raise SystemExit(main())
