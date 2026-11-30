import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from etl import transform, load


class TestSalesETL(unittest.TestCase):
    def test_transform_accepts_valid_row_and_calculates_revenue(self):
        rows = [{
            "order_id": "1", "order_date": "2026-01-01", "customer_id": "C1",
            "customer_name": "A", "product": "Book", "quantity": "2",
            "unit_price": "10.50", "region": "south"
        }]
        clean, rejected = transform(rows)
        self.assertEqual(rejected, [])
        self.assertEqual(clean[0]["revenue"], 21.0)
        self.assertEqual(clean[0]["region"], "South")

    def test_duplicate_order_is_rejected(self):
        row = {
            "order_id": "1", "order_date": "2026-01-01", "customer_id": "C1",
            "customer_name": "A", "product": "Book", "quantity": "1",
            "unit_price": "10", "region": "south"
        }
        clean, rejected = transform([row, row])
        self.assertEqual(len(clean), 1)
        self.assertEqual(rejected[0]["rejection_reason"], "duplicate_order_id")

    def test_invalid_quantity_is_rejected(self):
        row = {
            "order_id": "1", "order_date": "2026-01-01", "customer_id": "C1",
            "customer_name": "A", "product": "Book", "quantity": "0",
            "unit_price": "10", "region": "south"
        }
        clean, rejected = transform([row])
        self.assertEqual(clean, [])
        self.assertEqual(len(rejected), 1)

    def test_load_writes_rows_to_sqlite(self):
        row = {
            "order_id": "1", "order_date": "2026-01-01", "customer_id": "C1",
            "customer_name": "A", "product": "Book", "quantity": 2,
            "unit_price": 10.0, "region": "South", "revenue": 20.0
        }
        with tempfile.TemporaryDirectory() as directory:
            db = Path(directory) / "test.db"
            load([row], db)
            import sqlite3
            with sqlite3.connect(db) as connection:
                count = connection.execute("SELECT COUNT(*) FROM sales").fetchone()[0]
            self.assertEqual(count, 1)


if __name__ == "__main__":
    unittest.main()
