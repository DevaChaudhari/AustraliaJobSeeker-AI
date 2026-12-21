# Australia Job Seeker AI

AI-powered job search assistant for visa-friendly jobs in Australia. It searches Talent.com, checks each ad against your visa type, ranks jobs against your resume, and generates tailored resumes and cover letters.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![LangChain](https://img.shields.io/badge/LangChain-Integration-green) ![LangGraph](https://img.shields.io/badge/LangGraph-Agents-brightgreen)

## Live demo

**Live app (deployed on AWS):** https://main.d1ffqg8xlvl7zp.amplifyapp.com/

Walkthrough recorded on the live app (December 2026): a visa aware search, ranked results with match scores and eligibility reasons, and a tailored cover letter and resume.



https://github.com/user-attachments/assets/1bb5adbc-32a7-4bf9-9840-7a1d9fd4648b


## Features

- **Visa-aware search**: flags citizen-only, clearance and PR-only roles for visas 500, 485, 482 and PR
- **Job ranking**: scores jobs on visa fit, skill match and role relevance
- **Resume tailoring and cover letters**: generated with Google Gemini
- **Multiple interfaces**: REST API (FastAPI), A2A server and MCP server

## Architecture

![AustraliaJobSeeker AI architecture](docs/architecture.png)

```
POST /search-jobs
      │
      ▼
LangGraph pipeline:  search (Playwright / Talent.com) → enrich (full job ads) → visa check
      │
      ▼
rank_jobs (visa fit + resume skill match) → response
```

## Project structure

```
.
├── src/australiajobseeker/
│   ├── agents/            # Visa, ranking, profile, resume, cover letter agents and the LangGraph pipeline
│   ├── scrapers/          # Playwright scrapers for Talent.com
│   ├── api/               # FastAPI application
│   ├── a2a_server/        # A2A protocol server and client
│   ├── mcp_server/        # FastMCP server
│   ├── resources/         # Bundled sample resume
│   └── observability.py   # LangSmith tracing config
├── tests/                 # Offline pytest suite
├── docs/                  # A2A and MCP guides
├── examples/              # Example MCP client
├── deploy/kubernetes/     # Kubernetes manifests
├── Dockerfile
├── docker-compose.yml
└── pyproject.toml
```

## Getting started

Requires Python 3.10+ and a free [Gemini API key](https://aistudio.google.com/apikey).

```bash
uv sync
uv run playwright install chromium
cp .env.example .env          # then set GOOGLE_API_KEY
uv run uvicorn australiajobseeker.api.main:app --reload
```

The API is at http://localhost:8000 (interactive docs at `/docs`). Without `uv`: `pip install -e .`.

### API

| Endpoint | Description |
|----------|-------------|
| `GET /health` | Health check |
| `POST /search-jobs` | Body: `role`, `location`, `visa_type`, optional `resume_text` |
| `POST /generate-resume` | Body: `job_description`, optional `resume_text` |
| `POST /generate-cover-letter` | Body: `job_description`, `company`, `title`, optional `resume_text` |

### Other servers

```bash
uv run python -m australiajobseeker.a2a_server.main   # A2A server on :9999
uv run python -m australiajobseeker.mcp_server.server # MCP server over stdio (MCP_TRANSPORT=http for HTTP on :8001)
```

See [docs/a2a-server.md](docs/a2a-server.md) and [docs/mcp.md](docs/mcp.md).

## Configuration

Set in `.env` (see [.env.example](.env.example)).

| Variable | Default | Description |
|----------|---------|-------------|
| `GOOGLE_API_KEY` | required | Gemini API key (Google AI Studio free tier) |
| `TALENT_MAX_PAGES` | 1 | Talent.com result pages to scrape |
| `TALENT_MAX_JOBS` | 10 | Jobs to scrape per search |
| `TALENT_PAGE_WAIT_MS` | 3000 | Wait after loading a results page |
| `JOB_DETAIL_WAIT_MS` | 2000 | Wait after loading a job page |
| `MAX_RESPONSE_JOBS` | 10 | Jobs returned by `/search-jobs` |
| `LANGSMITH_TRACING` | false | Enable LangSmith tracing (needs `LANGSMITH_API_KEY`) |
| `LANGSMITH_PROJECT` | | LangSmith project name |
| `PORT` | 8000 | API port in the Docker image |

## Testing

```bash
uv run pytest
```

Tests run offline; no API key or network is needed.

## Deployment

**Docker Compose** (API on :8000, A2A on :9999):

```bash
docker compose up --build
```

**Kubernetes**: see [deploy/kubernetes/README.md](deploy/kubernetes/README.md).

**AWS** (the live app): the API runs on Lambda as a container image behind a Function URL, and the React frontend is served by Amplify Hosting. Both deploy from GitHub Actions on a push to `main`, signing in to AWS through OIDC with no stored keys. See [deploy/aws/README.md](deploy/aws/README.md).

## Tech stack

LangChain and LangGraph, Google Gemini (3.5 Flash-Lite), FastAPI, Playwright, A2A SDK, FastMCP, LangSmith.
