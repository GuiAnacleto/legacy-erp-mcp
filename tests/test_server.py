import asyncio
import json

from erp_mcp.legacy_erp import MockERPBackend
from erp_mcp.server import build_server


def call(server, tool, **args):
    result = asyncio.run(server.call_tool(tool, args))
    assert not result.is_error
    sc = result.structured_content
    data = sc.get("result", sc) if sc else json.loads(result.content[0].text)
    return data if isinstance(data, list) else [data]


def test_tools_are_registered():
    server = build_server(MockERPBackend())
    names = {t.name for t in asyncio.run(server.list_tools())}
    assert names == {"search_customers", "get_customer_summary", "list_invoices", "overdue_invoices"}


def test_search_customers():
    out = call(build_server(MockERPBackend()), "search_customers", query="acme")
    assert out[0]["name"] == "Acme Ltda"


def test_overdue_as_of():
    out = call(build_server(MockERPBackend()), "overdue_invoices", as_of="2026-12-15")
    assert {i["id"] for i in out} == {102, 103}


def test_summary():
    out = call(build_server(MockERPBackend()), "get_customer_summary", customer_id=1)[0]
    assert out["total_paid"] == 1500.0 and out["total_open"] == 1750.0
