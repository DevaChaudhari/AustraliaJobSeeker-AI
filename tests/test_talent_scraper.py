from australiajobseeker.scrapers.talent_scraper import _build_search_url, _normalise_location


def test_search_url_has_role_and_location():
    assert _build_search_url("Data  Analyst", "Adelaide") == "https://au.talent.com/jobs?k=Data+Analyst&l=Adelaide"


def test_search_url_adds_later_pages():
    assert _build_search_url("AI Engineer", "Sydney", 2).endswith("k=AI+Engineer&l=Sydney&p=2")


def test_australia_wide_searches_ask_for_australia():
    # Talent.com falls back to the visitor's own region when no location is sent
    for location in ("All Australia", "australia", "", "National"):
        assert _normalise_location(location) == "Australia"


def test_location_drops_country_suffix_and_commas():
    assert _normalise_location("Melbourne, VIC, Australia") == "Melbourne VIC"
