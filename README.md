# legacy-erp-mcp

Many companies run on ERPs with no public API. This project shows how to make such a system usable by AI agents (Claude, ChatGPT, custom agents) through the **Model Context Protocol (MCP)**, without touching the ERP itself.

```
AI agent ──MCP──▶ legacy-erp-mcp ──▶ ERPBackend (adapter) ──▶ legacy ERP
                    (tools)            DB / screens / internal endpoints
```

- **Read-only tools**: `search_customers`, `get_customer_summary`, `list_invoices`, `overdue_invoices`
- **Adapter pattern**: the MCP layer depends on an `ERPBackend` protocol, so you can swap the demo's SQLite mock for the real system
- **Safe by default**: read-only, result limits, no credentials in the repo
- **Tested** with an in-memory mock ERP

## Run

```bash
pip install -e .
legacy-erp-mcp            # stdio transport
```

### Claude Desktop

```json
{
  "mcpServers": {
    "legacy-erp": { "command": "legacy-erp-mcp", "env": { "ERP_DB_PATH": "/path/to/erp.db" } }
  }
}
```

Then ask: *"Which customers have overdue invoices, and how much do they owe?"*

## Connecting a real ERP

Implement `ERPBackend` (see `erp_mcp/legacy_erp.py`) against your system and pass it to `build_server()`. Keep credentials outside the repository (env vars or a secrets manager such as AWS Secrets Manager).

## Tests

```bash
pip install pytest && pytest
```

## License

MIT
