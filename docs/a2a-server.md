# A2A server

The same job tools are also published as an [Agent to Agent (A2A)](https://a2a-protocol.org) server, so another agent can discover what this one can do and send it work. It is built with the A2A Python SDK (`a2a-sdk` 0.3.0) and lives in [`src/australiajobseeker/a2a_server/`](../src/australiajobseeker/a2a_server/).

| File | Purpose |
|------|---------|
| `main.py` | Declares the skills and the Agent Card, and starts the server |
| `agent_executor.py` | Receives a message and runs the requested skill |
| `client.py` | Example client that discovers the agent and calls every skill |

## Run it

```bash
uv run python -m australiajobseeker.a2a_server.main
```

The server listens on port 9999. With Docker Compose, `docker compose up --build` starts it next to the API.

## Agent Card

Other agents discover this one by reading its Agent Card:

```bash
curl http://localhost:9999/.well-known/agent-card.json
```

The card lists six skills:

| Skill id | Params |
|----------|--------|
| `search_jobs` | `role`, `location` |
| `scrape_job_description` | `url` |
| `scrape_multiple_job_descriptions` | `urls` |
| `check_visa_eligibility` | `job_description`, `visa_type` |
| `generate_tailored_resume` | `resume_text`, `job_description` |
| `generate_cover_letter` | `resume_text`, `job_description`, `company`, `title` |

## Message format

Send a text message whose text is a JSON object with an `action` (the skill id) and its `params`:

```json
{"action": "check_visa_eligibility", "params": {"job_description": "Must be an Australian citizen.", "visa_type": "500"}}
```

The reply comes back as one text message from the agent. An `action` that is not in the table returns `Unknown skill`.

## Call it

With curl, over JSON-RPC:

```bash
curl -X POST http://localhost:9999/ \
  -H "Content-Type: application/json" \
  -d '{
    "jsonrpc": "2.0",
    "id": "1",
    "method": "message/send",
    "params": {
      "message": {
        "role": "user",
        "messageId": "m1",
        "parts": [{"kind": "text", "text": "{\"action\":\"check_visa_eligibility\",\"params\":{\"job_description\":\"Must be an Australian citizen.\",\"visa_type\":\"500\"}}"}]
      }
    }
  }'
```

With the example client, which resolves the Agent Card and then calls each skill in turn:

```bash
uv run python -m australiajobseeker.a2a_server.client
```

## Limits

- The Agent Card advertises `http://localhost:9999/`. Change `url` in `main.py` before running the server on another host.
- Tasks are kept in memory and are lost on restart. Cancelling a task is not supported.
- The server has no sign-in. Keep it on a private network.
- The search and scrape skills need Playwright (`uv run playwright install chromium`), and the resume and cover letter skills need `GOOGLE_API_KEY`.

For the MCP version of the same tools, see [mcp.md](mcp.md).
