import sqlite3
import tempfile
import unittest
from pathlib import Path
from repository import connect, create_product, initialize, list_products, sales_report, sell


class InventoryRepositoryTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temp_dir.name) / "inventory.db"
        initialize(self.db_path)
        self.conn = connect(self.db_path)

    def tearDown(self):
        self.conn.close()
        self.temp_dir.cleanup()

    def test_sale_updates_stock_and_records_movement(self):
        product_id = create_product(self.conn, "PEN", "Pen", 10)
        sell(self.conn, product_id, 3)
        stock = self.conn.execute("SELECT stock FROM products WHERE id = ?", (product_id,)).fetchone()[0]
        sale = self.conn.execute(
            "SELECT quantity FROM stock_movements WHERE product_id = ? AND movement_type = 'sale'",
            (product_id,),
        ).fetchone()[0]
        self.assertEqual((stock, sale), (7, 3))

    def test_insufficient_sale_leaves_both_tables_unchanged(self):
        product_id = create_product(self.conn, "PEN", "Pen", 2)
        before = self.conn.execute(
            "SELECT COUNT(*) FROM stock_movements WHERE product_id = ?", (product_id,)
        ).fetchone()[0]
        with self.assertRaises(ValueError):
            sell(self.conn, product_id, 3)
        stock = self.conn.execute("SELECT stock FROM products WHERE id = ?", (product_id,)).fetchone()[0]
        after = self.conn.execute(
            "SELECT COUNT(*) FROM stock_movements WHERE product_id = ?", (product_id,)
        ).fetchone()[0]
        self.assertEqual((stock, before, after), (2, 1, 1))

    def test_duplicate_sku_fails(self):
        create_product(self.conn, "PEN", "Pen", 1)
        with self.assertRaises(sqlite3.IntegrityError):
            create_product(self.conn, "PEN", "Other pen", 1)

    def test_reopen_persists_and_report_includes_zero_sales(self):
        pen = create_product(self.conn, "PEN", "Pen", 5)
        create_product(self.conn, "BOOK", "Book", 3)
        sell(self.conn, pen, 2)
        self.conn.close(); self.conn = connect(self.db_path)
        self.assertEqual(len(list_products(self.conn)), 2)
        report = {row["sku"]: row["quantity_sold"] for row in sales_report(self.conn)}
        self.assertEqual(report, {"BOOK": 0, "PEN": 2})

    def test_foreign_keys_enabled_per_connection(self):
        self.assertEqual(self.conn.execute("PRAGMA foreign_keys").fetchone()[0], 1)


if __name__ == "__main__":
    unittest.main()
