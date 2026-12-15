from langchain_google_genai import ChatGoogleGenerativeAI
import os

# Gemini on the Google AI Studio free tier; override with the GEMINI_MODEL environment variable.
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def _get_llm(temperature=0):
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


def tailor_resume(resume_text: str, job_description: str) -> str:
    prompt = f"""You are an Australian resume expert.

TASK:
Rewrite and improve the resume so it better matches the job description.

RULES:
- Keep information truthful
- Use Australian resume style
- Highlight relevant skills
- Improve wording
- Keep professional formatting

JOB DESCRIPTION:
{job_description}

RESUME:
{resume_text}
"""
    llm = _get_llm(temperature=0)
    # The model occasionally returns empty content; retry, then fail loudly.
    for _ in range(3):
        tailored_resume = _text(llm.invoke(prompt))
        if tailored_resume.strip():
            break
    else:
        raise RuntimeError("The model returned an empty response. Please try again.")

    try:
        with open("/tmp/generated_resume.txt", "w", encoding="utf-8") as f:
            f.write(tailored_resume)
    except Exception:
        pass

    return tailored_resume
