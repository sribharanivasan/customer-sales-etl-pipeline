"""CSV-to-SQLite customer sales ETL pipeline (Python standard library)."""
from __future__ import annotations

import csv
import logging
import sqlite3
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = ROOT / "data" / "raw" / "sales.csv"
OUTPUT_DIR = ROOT / "output"
DATABASE = OUTPUT_DIR / "sales.db"
REJECTED_FILE = OUTPUT_DIR / "rejected_rows.csv"

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
logger = logging.getLogger(__name__)


def extract(path: Path = INPUT_FILE) -> list[dict[str, str]]:
    """Read raw order rows from CSV."""
    with path.open("r", newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def transform(rows: list[dict[str, str]]) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """Normalize fields, validate business rules, and remove duplicate order IDs."""
    clean: list[dict[str, Any]] = []
    rejected: list[dict[str, str]] = []
    seen: set[str] = set()
    required = ("order_id", "order_date", "customer_id", "product", "quantity", "unit_price", "region")

    for row in rows:
        reason = ""
        if any(not (row.get(field) or "").strip() for field in required):
            reason = "missing_required_value"
        elif row["order_id"] in seen:
            reason = "duplicate_order_id"
        else:
            try:
                quantity = int(row["quantity"])
                unit_price = round(float(row["unit_price"]), 2)
                if quantity <= 0 or unit_price < 0:
                    reason = "quantity_must_be_positive_and_price_non_negative"
            except ValueError:
                reason = "invalid_numeric_value"

        if reason:
            rejected.append({**row, "rejection_reason": reason})
            continue

        seen.add(row["order_id"])
        clean.append({
            "order_id": row["order_id"].strip(),
            "order_date": row["order_date"].strip(),
            "customer_id": row["customer_id"].strip(),
            "customer_name": (row.get("customer_name") or "").strip(),
            "product": row["product"].strip(),
            "quantity": quantity,
            "unit_price": unit_price,
            "region": row["region"].strip().title(),
            "revenue": round(quantity * unit_price, 2),
        })
    return clean, rejected


def load(rows: list[dict[str, Any]], database: Path = DATABASE) -> None:
    """Replace the target table in a single transaction."""
    database.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(database) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS sales (
                order_id TEXT PRIMARY KEY, order_date TEXT NOT NULL,
                customer_id TEXT NOT NULL, customer_name TEXT,
                product TEXT NOT NULL, quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL, region TEXT NOT NULL, revenue REAL NOT NULL
            )
        """)
        connection.execute("DELETE FROM sales")
        connection.executemany("""
            INSERT INTO sales VALUES (
                :order_id, :order_date, :customer_id, :customer_name,
                :product, :quantity, :unit_price, :region, :revenue
            )
        """, rows)


def save_rejected(rows: list[dict[str, str]], path: Path = REJECTED_FILE) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = list(rows[0].keys()) if rows else ["order_id", "rejection_reason"]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run_pipeline() -> dict[str, int]:
    raw = extract()
    clean, rejected = transform(raw)
    load(clean)
    save_rejected(rejected)
    summary = {"extracted": len(raw), "loaded": len(clean), "rejected": len(rejected)}
    logger.info("ETL completed: %s", summary)
    return summary


if __name__ == "__main__":
    run_pipeline()
