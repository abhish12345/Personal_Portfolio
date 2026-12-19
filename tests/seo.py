"""Run with python tests/seo.py after installing Playwright and Chromium."""
import json
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.abhishekpandey.xyz"
urls = [node.text for node in ET.parse(ROOT / "sitemap.xml").iterfind(".//{*}loc")]
expected = {BASE + "/"} | {
    BASE + "/projects/" + page.stem for page in (ROOT / "projects").glob("*.html")
}
assert sorted(urls) == sorted(expected)
missing = []


def serve(route):
    url = urlsplit(route.request.url)
    path = ROOT / (url.path.lstrip("/") or "index.html")
    if not path.suffix:
        path = path.with_suffix(".html")
    if url.hostname != urlsplit(BASE).hostname or not path.is_file():
        missing.append(route.request.url)
        route.abort()
    else:
        route.fulfill(path=path)


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    for width, js in [(320, True), (375, False), (1440, True)]:
        page = browser.new_page(viewport={"width": width, "height": 850},
                                java_script_enabled=js, reduced_motion="reduce")
        page.route("**/*", serve)
        titles, descriptions = set(), set()
        for url in urls:
            page.goto(url)
            assert page.locator("h1").count() == 1, url
            assert page.locator('link[rel="canonical"]').get_attribute("href") == url
            assert page.locator('meta[property="og:url"]').get_attribute("content") == url
            assert not page.locator('meta[name="robots"][content*="noindex"]').count()
            schema = json.loads(page.locator('script[type="application/ld+json"]').text_content())
            assert schema.get("url", schema.get("mainEntityOfPage")) == url
            titles.add(page.title())
            descriptions.add(page.locator('meta[name="description"]').get_attribute("content"))
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), url
            links = set(page.locator('a[href^="/projects/"]').evaluate_all("a=>a.map(x=>x.href)"))
            assert links == expected - {BASE + "/", url}, url
        assert len(titles) == len(descriptions) == len(expected)
        page.close()
        print(width, js, len(urls), "pages passed")
    browser.close()
assert not missing, missing
