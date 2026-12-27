"""SQLite repository for the Week 4 inventory lab."""
from contextlib import closing
from pathlib import Path
import sqlite3

DEFAULT_DB = Path(__file__).with_name("inventory.db")
SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def connect(db_path=DEFAULT_DB):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize(db_path=DEFAULT_DB):
    with closing(connect(db_path)) as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))


def create_product(conn, sku, name, stock=0):
    if not sku.strip() or not name.strip():
        raise ValueError("SKU and name are required")
    if type(stock) is not int or stock < 0:
        raise ValueError("stock must be a nonnegative integer")
    with conn:
        cursor = conn.execute(
            "INSERT INTO products (sku, name, stock) VALUES (?, ?, ?)",
            (sku.strip(), name.strip(), stock),
        )
        product_id = cursor.lastrowid
        if stock:
            conn.execute(
                "INSERT INTO stock_movements (product_id, movement_type, quantity) "
                "VALUES (?, 'restock', ?)", (product_id, stock)
            )
    return product_id


def list_products(conn, include_inactive=False):
    sql = "SELECT id, sku, name, stock, active FROM products"
    if not include_inactive:
        sql += " WHERE active = 1"
    return conn.execute(sql + " ORDER BY sku").fetchall()


def update_product(conn, product_id, *, sku=None, name=None):
    changes = [(column, value.strip()) for column, value in (("sku", sku), ("name", name))
               if value is not None]
    if not changes or any(not value for _, value in changes):
        raise ValueError("provide a nonempty SKU or name to update")
    assignments = ", ".join(f"{column} = ?" for column, _ in changes)
    values = [value for _, value in changes] + [product_id]
    with conn:
        cursor = conn.execute(f"UPDATE products SET {assignments} WHERE id = ?", values)
        if cursor.rowcount != 1:
            raise ValueError("unknown product ID")


def delete_product(conn, product_id):
    """Soft delete so movement history and foreign key references remain valid."""
    with conn:
        cursor = conn.execute(
            "UPDATE products SET active = 0 WHERE id = ? AND active = 1", (product_id,)
        )
        if cursor.rowcount != 1:
            raise ValueError("unknown or inactive product ID")


def receive_stock(conn, product_id, quantity):
    _validate_quantity(quantity)
    with conn:
        cursor = conn.execute(
            "UPDATE products SET stock = stock + ? WHERE id = ? AND active = 1",
            (quantity, product_id),
        )
        if cursor.rowcount != 1:
            raise ValueError("unknown or inactive product ID")
        conn.execute(
            "INSERT INTO stock_movements (product_id, movement_type, quantity) "
            "VALUES (?, 'restock', ?)", (product_id, quantity)
        )


def sell(conn, product_id, quantity):
    _validate_quantity(quantity)
    with conn:
        cursor = conn.execute(
            "UPDATE products SET stock = stock - ? "
            "WHERE id = ? AND active = 1 AND stock >= ?",
            (quantity, product_id, quantity),
        )
        if cursor.rowcount != 1:
            raise ValueError("unknown or inactive product ID, or insufficient stock")
        conn.execute(
            "INSERT INTO stock_movements (product_id, movement_type, quantity) "
            "VALUES (?, 'sale', ?)", (product_id, quantity)
        )


def sales_report(conn):
    return conn.execute(
        "SELECT p.id, p.sku, p.name, COALESCE(SUM(m.quantity), 0) AS quantity_sold "
        "FROM products AS p LEFT JOIN stock_movements AS m "
        "ON m.product_id = p.id AND m.movement_type = 'sale' "
        "GROUP BY p.id, p.sku, p.name ORDER BY p.sku"
    ).fetchall()


def query_plan(conn):
    return conn.execute(
        "EXPLAIN QUERY PLAN SELECT * FROM stock_movements WHERE product_id = ?", (1,)
    ).fetchall()


def seed(conn):
    if conn.execute("SELECT 1 FROM products LIMIT 1").fetchone():
        return
    for sku, name, stock in (
        ("PEN-001", "Blue pen", 20), ("NOTE-001", "Notebook", 12),
        ("MUG-001", "Ceramic mug", 8), ("BAG-001", "Canvas bag", 5),
        ("CLIP-001", "Binder clips", 30),
    ):
        create_product(conn, sku, name, stock)


def _validate_quantity(quantity):
    if type(quantity) is not int or quantity <= 0:
        raise ValueError("quantity must be a positive integer")
