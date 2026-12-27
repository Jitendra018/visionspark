# Week 4: SQLite inventory

A persistent inventory CRUD example using Python 3.11+ and the standard library. The generated SQLite database is local data and is ignored by Git.

## Setup and use

From this directory, optionally create an environment with `python -m venv .venv`. No third-party dependencies are needed.

```console
python cli.py seed
python cli.py list
python cli.py add CABLE-001 "USB cable" 10
python cli.py sell 1 2
python cli.py report
```

Use `--db PATH` to choose a database file. Data persists across program restarts. `update ID --name "New name"` or `update ID --sku NEW-SKU` edits a product. `delete ID` marks a product inactive and keeps its movement history. Find product IDs with `list` before update, delete, or sell.

## Design

`schema.sql` defines products, stock movements, constraints, a foreign key, and an index on `stock_movements.product_id`. Each connection enables foreign keys. SQL values are bound with placeholders; the one dynamic update statement selects column names from a fixed allowlist. A conditional stock decrement and its audit insertion run in one transaction. The sales report uses a `LEFT JOIN` and `COALESCE` to include products with no sales.

## Verification

Run `python -m unittest discover -s tests -v` from this directory. Tests cover sale/audit consistency, insufficient stock rollback, duplicate SKU rejection, persistence after reopening, the zero-sales report, and foreign key enforcement.

Inspect the index plan with:

```console
python -c "from repository import connect, initialize, query_plan; initialize(); c=connect(); print([tuple(r) for r in query_plan(c)]); c.close()"
```

To compare, initialize a temporary database using the same schema with the index statement omitted, then run the equivalent `EXPLAIN QUERY PLAN SELECT * FROM stock_movements WHERE product_id = ?`. Exact plan text can vary by SQLite version.

## Limitations

This is a local learning example without authentication, migration tooling, or support for sustained high write contention. Take a backup before changing schema or deleting a database.
