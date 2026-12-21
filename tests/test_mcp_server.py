import asyncio

from fastmcp import Client

from australiajobseeker.mcp_server import server

EXPECTED_TOOLS = {
    "search_jobs",
    "scrape_job_description",
    "scrape_multiple_job_descriptions",
    "check_job_visa_eligibility",
    "generate_tailored_resume",
    "generate_job_cover_letter",
}


def _call(tool: str, arguments: dict) -> dict:
    """Call a tool through a real MCP client connected in memory to the server."""

    async def run():
        async with Client(server.mcp) as client:
            result = await client.call_tool(tool, arguments)
            return result.data

    return asyncio.run(run())


def test_server_lists_all_tools():
    async def run():
        async with Client(server.mcp) as client:
            return {tool.name for tool in await client.list_tools()}

    assert asyncio.run(run()) == EXPECTED_TOOLS


def test_visa_tool_returns_eligibility_result():
    result = _call(
        "check_job_visa_eligibility",
        {
            "job_description": "Applicants must be Australian citizens with a security clearance.",
            "visa_type": "500",
        },
    )
    assert result["status"] == "restricted"
    assert result["eligible"] is False


def test_resume_tool_returns_agent_output(monkeypatch):
    monkeypatch.setattr(server, "tailor_resume", lambda resume_text, job_description: "tailored resume")
    result = _call(
        "generate_tailored_resume",
        {"resume_text": "my resume", "job_description": "a job"},
    )
    assert result == {"tailored_resume": "tailored resume"}


def test_cover_letter_tool_returns_agent_output(monkeypatch):
    monkeypatch.setattr(
        server,
        "generate_cover_letter",
        lambda resume_text, job_description, company, title: f"letter for {title} at {company}",
    )
    result = _call(
        "generate_job_cover_letter",
        {
            "resume_text": "my resume",
            "job_description": "a job",
            "company": "Acme",
            "title": "Developer",
        },
    )
    assert result == {"cover_letter": "letter for Developer at Acme"}


def test_search_tool_returns_jobs_and_count(monkeypatch):
    async def fake_search(role, location):
        return [{"title": role, "location": location}]

    monkeypatch.setattr(server, "search_talent", fake_search)
    result = _call("search_jobs", {"role": "Data Engineer", "location": "Adelaide"})
    assert result == {"jobs": [{"title": "Data Engineer", "location": "Adelaide"}], "count": 1}
