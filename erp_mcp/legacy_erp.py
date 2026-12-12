"""Adapter for a legacy ERP that has no public API.

The demo uses a mock ERP backed by SQLite. In a real deployment, replace
`MockERPBackend` with a backend that talks to the ERP's database, screens or
internal HTTP endpoints. The MCP layer depends only on the `ERPBackend` protocol.
"""
from __future__ import annotations

import sqlite3
from dataclasses import asdict, dataclass
from datetime import date
from typing import Protocol


@dataclass(frozen=True)
class Customer:
    id: int
    name: str
    email: str
    city: str


@dataclass(frozen=True)
class Invoice:
    id: int
    customer_id: int
    issued_on: str
    due_on: str
    amount: float
    paid: bool

    def to_dict(self) -> dict:
        return asdict(self)


class ERPBackend(Protocol):
    def search_customers(self, query: str, limit: int) -> list[Customer]: ...
    def get_customer(self, customer_id: int) -> Customer | None: ...
    def list_invoices(self, customer_id: int) -> list[Invoice]: ...
    def overdue_invoices(self, today: date) -> list[Invoice]: ...


SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, city TEXT);
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY, customer_id INTEGER REFERENCES customers(id),
    issued_on TEXT, due_on TEXT, amount REAL, paid INTEGER
);
"""

SEED_CUSTOMERS = [
    (1, "Acme Ltda", "finance@acme.example", "São Paulo"),
    (2, "Beta Comércio", "contato@beta.example", "Campinas"),
    (3, "Gamma Serviços", "adm@gamma.example", "Curitiba"),
]
SEED_INVOICES = [
    (101, 1, "2026-10-01", "2026-10-31", 1500.0, 1),
    (102, 1, "2026-11-01", "2026-11-30", 1750.0, 0),
    (103, 2, "2026-11-10", "2026-12-10", 980.5, 0),
    (104, 3, "2026-12-01", "2026-12-31", 4200.0, 0),
]


class MockERPBackend:
    def __init__(self, path: str = ":memory:", seed: bool = True):
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.conn.executescript(SCHEMA)
        if seed and not self.conn.execute("SELECT 1 FROM customers").fetchone():
            self.conn.executemany("INSERT INTO customers VALUES (?,?,?,?)", SEED_CUSTOMERS)
            self.conn.executemany("INSERT INTO invoices VALUES (?,?,?,?,?,?)", SEED_INVOICES)
            self.conn.commit()

    def search_customers(self, query: str, limit: int = 10) -> list[Customer]:
        rows = self.conn.execute(
            "SELECT id, name, email, city FROM customers WHERE name LIKE ? OR email LIKE ? LIMIT ?",
            (f"%{query}%", f"%{query}%", limit),
        ).fetchall()
        return [Customer(*r) for r in rows]

    def get_customer(self, customer_id: int) -> Customer | None:
        row = self.conn.execute(
            "SELECT id, name, email, city FROM customers WHERE id = ?", (customer_id,)
        ).fetchone()
        return Customer(*row) if row else None

    def list_invoices(self, customer_id: int) -> list[Invoice]:
        rows = self.conn.execute(
            "SELECT * FROM invoices WHERE customer_id = ? ORDER BY issued_on", (customer_id,)
        ).fetchall()
        return [Invoice(*r[:5], paid=bool(r[5])) for r in rows]

    def overdue_invoices(self, today: date) -> list[Invoice]:
        rows = self.conn.execute(
            "SELECT * FROM invoices WHERE paid = 0 AND due_on < ? ORDER BY due_on", (today.isoformat(),)
        ).fetchall()
        return [Invoice(*r[:5], paid=bool(r[5])) for r in rows]
