from langchain_google_genai import ChatGoogleGenerativeAI
import os

# Gemini on the Google AI Studio free tier; override with the GEMINI_MODEL environment variable.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def _get_llm(temperature=0.3):
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY environment variable is not set. "
            "Set it in your environment or .env file."
        )
    return ChatGoogleGenerativeAI(model=GEMINI_MODEL, temperature=temperature, google_api_key=api_key)


def _text(response) -> str:
    """Gemini can return content as a list of blocks; flatten it to plain text."""
    content = response.content
    if isinstance(content, str):
        return content
    return "".join(
        block if isinstance(block, str) else block.get("text", "")
        for block in content or []
    )


def generate_cover_letter(
    resume_text: str,
    job_description: str,
    company: str,
    title: str
) -> str:
    prompt = f"""You are an Australian career coach.

Write a professional Australian-style cover letter.

Candidate Resume:
{resume_text}

Job Title:
{title}

Company:
{company}

Job Description:
{job_description}

Requirements:
- Australian professional style
- 300-500 words
- Mention relevant skills
- Match the job requirements
- Sound natural
- Do not invent experience
- End professionally

Return only the cover letter.
"""
    llm = _get_llm(temperature=0.3)
    # The model occasionally returns empty content; retry, then fail loudly.
    for _ in range(3):
        cover_letter = _text(llm.invoke(prompt))
        if cover_letter.strip():
            break
    else:
        raise RuntimeError("The model returned an empty response. Please try again.")

    try:
        with open("/tmp/generated_cover_letter.txt", "w", encoding="utf-8") as f:
            f.write(cover_letter)
    except Exception:
        pass

    return cover_letter
