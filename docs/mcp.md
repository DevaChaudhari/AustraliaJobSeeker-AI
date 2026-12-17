# MCP server

The job tools are published as a [Model Context Protocol](https://modelcontextprotocol.io) server, so any MCP client (an AI assistant, an IDE, or another agent) can call them. The server is built with [FastMCP](https://gofastmcp.com) and lives in [`src/australiajobseeker/mcp_server/server.py`](../src/australiajobseeker/mcp_server/server.py).

## Tools

| Tool | Arguments | Returns |
|------|-----------|---------|
| `search_jobs` | `role`, `location` | `jobs`, `count` |
| `scrape_job_description` | `url` | `url`, `description` |
| `scrape_multiple_job_descriptions` | `urls` | `descriptions`, `count` |
| `check_job_visa_eligibility` | `job_description`, `visa_type` | `eligible`, `status`, `label`, `reasons`, `source` |
| `generate_tailored_resume` | `resume_text`, `job_description` | `tailored_resume` |
| `generate_job_cover_letter` | `resume_text`, `job_description`, `company`, `title` | `cover_letter` |

`visa_type` is one of `500`, `485`, `482` or `PR`. The search and scrape tools use Playwright, so run `uv run playwright install chromium` once. The resume and cover letter tools call Gemini and need `GOOGLE_API_KEY`. The visa check is rule based and needs no key.

## Run it

Over stdio, for a local client that starts the server itself:

```bash
uv run python -m australiajobseeker.mcp_server.server
```

Over HTTP, for a remote client:

```bash
MCP_TRANSPORT=http uv run python -m australiajobseeker.mcp_server.server
```

The HTTP endpoint is `http://127.0.0.1:8001/mcp`.

| Variable | Default | Description |
|----------|---------|-------------|
| `MCP_TRANSPORT` | `stdio` | `stdio` or `http` |
| `MCP_HOST` | `127.0.0.1` | Address to bind in HTTP mode |
| `MCP_PORT` | `8001` | Port in HTTP mode |

The server has no sign-in of its own. Keep it on `127.0.0.1`, or put it behind a gateway that checks a token before exposing it.

## Connect a client

A desktop MCP client that uses a JSON config can start the server over stdio:

```json
{
  "mcpServers": {
    "australiajobseeker": {
      "command": "uv",
      "args": ["run", "python", "-m", "australiajobseeker.mcp_server.server"],
      "cwd": "/path/to/AustraliaJobSeeker-AI"
    }
  }
}
```

From Python, with the FastMCP client against the HTTP endpoint:

```python
import asyncio
from fastmcp import Client

async def main():
    async with Client("http://127.0.0.1:8001/mcp") as client:
        print([tool.name for tool in await client.list_tools()])
        result = await client.call_tool(
            "check_job_visa_eligibility",
            {"job_description": "Must be an Australian citizen.", "visa_type": "500"},
        )
        print(result.data["status"], result.data["reasons"])

asyncio.run(main())
```

## Use the tools from a LangChain agent

[`examples/mcp_client.py`](../examples/mcp_client.py) loads the tools with `langchain-mcp-adapters`, binds them to a chat model and lets the model choose which tool to call. It connects over streamable HTTP and sends a bearer token from `MCP_API_KEY`, which is how a hosted copy of the server behind a token check is reached. Point the `url` in that file at your own endpoint.

## Tests

[`tests/test_mcp_server.py`](../tests/test_mcp_server.py) connects a real MCP client to the server in memory, checks the tool list and calls the tools. It runs offline with the rest of the suite:

```bash
uv run pytest tests/test_mcp_server.py
```
