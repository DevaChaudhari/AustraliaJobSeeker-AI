import os
import re
from urllib.parse import urlencode

from playwright.async_api import async_playwright

from australiajobseeker.scrapers.browser import CHROMIUM_ARGS

TALENT_BASE_URL = "https://au.talent.com"
DEFAULT_MAX_TALENT_PAGES = 1
DEFAULT_MAX_TALENT_JOBS = 10
DEFAULT_TALENT_PAGE_WAIT_MS = 3000

AUSTRALIA_WIDE_LOCATIONS = {
    "all australia",
    "australia",
    "whole australia",
    "anywhere australia",
    "anywhere in australia",
    "national",
}

def _env_int(name: str, default: int):
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError:
        return default

    return max(value, 0)


def _normalise_location(location: str):
    cleaned = (location or "").strip()
    key = re.sub(r"[^a-z0-9]+", " ", cleaned.lower()).strip()

    # Talent.com guesses a location from the visitor's IP address when none is given,
    # so an Australia-wide search has to ask for "Australia" explicitly.
    if not key or key in AUSTRALIA_WIDE_LOCATIONS:
        return "Australia"

    cleaned = re.sub(r",?\s*australia$", "", cleaned, flags=re.IGNORECASE).strip()
    cleaned = cleaned.replace(",", " ")
    return " ".join(cleaned.split())


def _build_search_url(role: str, location: str, page_number: int = 1):
    params = {
        "k": " ".join((role or "").split()),
        "l": _normalise_location(location),
    }

    if page_number > 1:
        params["p"] = page_number

    return f"{TALENT_BASE_URL}/jobs?{urlencode(params)}"


async def _first_text(article, selector: str):
    element = article.locator(selector).first

    if await element.count() == 0:
        return ""

    return " ".join((await element.inner_text()).split())


async def search_talent(role: str, location: str, max_pages: int = None, max_jobs: int = None):

    if max_pages is None:
        max_pages = _env_int("TALENT_MAX_PAGES", DEFAULT_MAX_TALENT_PAGES)
    if max_jobs is None:
        max_jobs = _env_int("TALENT_MAX_JOBS", DEFAULT_MAX_TALENT_JOBS)

    jobs = []
    seen_urls = set()

    async with async_playwright() as p:

        browser = await p.chromium.launch(
            headless=True,
            args=CHROMIUM_ARGS,
        )

        page = await browser.new_page()

        page_number = 1

        while max_pages == 0 or page_number <= max_pages:
            url = _build_search_url(role, location, page_number)

            await page.goto(
                url,
                timeout=60000,
                wait_until="domcontentloaded"
            )

            await page.wait_for_timeout(
                _env_int("TALENT_PAGE_WAIT_MS", DEFAULT_TALENT_PAGE_WAIT_MS)
            )

            articles = page.locator("article")
            article_count = await articles.count()

            if article_count == 0:
                break

            added_on_page = 0

            for i in range(article_count):

                if max_jobs and len(jobs) >= max_jobs:
                    break

                try:

                    article = articles.nth(i)

                    title = await _first_text(article, "h2")
                    href = await article.locator('a[href*="/view?id="]').first.get_attribute(
                        "href",
                        timeout=2000
                    )

                    if not title or not href:
                        continue

                    job_url = TALENT_BASE_URL + href if href.startswith("/") else href

                    if job_url in seen_urls:
                        continue

                    seen_urls.add(job_url)

                    jobs.append(
                        {
                            "title": title,
                            "company": await _first_text(article, '[class*="JobCard_company"]'),
                            "location": await _first_text(article, '[class*="JobCard_location"]'),
                            "description": await article.inner_text(),
                            "url": job_url
                        }
                    )
                    added_on_page += 1

                except Exception as e:
                    print(e)

            if max_jobs and len(jobs) >= max_jobs:
                break

            if added_on_page == 0:
                break

            page_number += 1

        await browser.close()

    return jobs
