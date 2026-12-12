"""MCP server exposing the legacy ERP as read-only tools for AI agents."""
from __future__ import annotations

import os
from dataclasses import asdict
from datetime import date

from mcp.server.mcpserver import MCPServer

from .legacy_erp import ERPBackend, MockERPBackend


def build_server(backend: ERPBackend) -> MCPServer:
    mcp = MCPServer("legacy-erp")

    @mcp.tool()
    def search_customers(query: str, limit: int = 10) -> list[dict]:
        """Search customers by name or email."""
        return [asdict(c) for c in backend.search_customers(query, min(limit, 50))]

    @mcp.tool()
    def get_customer_summary(customer_id: int) -> dict:
        """Customer profile plus invoice totals (open, paid, overdue)."""
        customer = backend.get_customer(customer_id)
        if customer is None:
            raise ValueError(f"Customer {customer_id} not found")
        invoices = backend.list_invoices(customer_id)
        today = date.today().isoformat()
        return {
            **asdict(customer),
            "invoices": len(invoices),
            "total_paid": round(sum(i.amount for i in invoices if i.paid), 2),
            "total_open": round(sum(i.amount for i in invoices if not i.paid), 2),
            "total_overdue": round(sum(i.amount for i in invoices if not i.paid and i.due_on < today), 2),
        }

    @mcp.tool()
    def list_invoices(customer_id: int) -> list[dict]:
        """All invoices of a customer, oldest first."""
        return [i.to_dict() for i in backend.list_invoices(customer_id)]

    @mcp.tool()
    def overdue_invoices(as_of: str | None = None) -> list[dict]:
        """Unpaid invoices past due date. as_of: YYYY-MM-DD (default: today)."""
        ref = date.fromisoformat(as_of) if as_of else date.today()
        return [i.to_dict() for i in backend.overdue_invoices(ref)]

    return mcp


def main() -> None:
    backend = MockERPBackend(os.environ.get("ERP_DB_PATH", ":memory:"))
    build_server(backend).run()  # stdio transport


if __name__ == "__main__":
    main()
