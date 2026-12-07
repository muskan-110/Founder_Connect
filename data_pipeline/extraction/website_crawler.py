import time
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup

from ..config import get_pipeline_settings
from ..processing.data_cleaner import normalize_website


class WebsiteCrawler:
    def __init__(self) -> None:
        settings = get_pipeline_settings()
        self.timeout = settings.request_timeout_seconds
        self.max_pages = settings.max_pages_per_domain
        self.delay = settings.request_rate_limit_seconds
        self.headers = {"User-Agent": "FounderConnectResearchBot/1.0 (public evidence research)"}

    def crawl(self, website: str) -> list[dict]:
        pages = []
        seen = set()
        queue = [normalize_website(website)]
        while queue and len(pages) < self.max_pages:
            url = queue.pop(0)
            if url in seen:
                continue
            seen.add(url)
            try:
                response = requests.get(url, headers=self.headers, timeout=self.timeout)
                response.raise_for_status()
                if "text/html" not in response.headers.get("content-type", "text/html").lower():
                    continue
                soup = BeautifulSoup(response.text, "html.parser")
                text = " ".join(soup.stripped_strings)
                pages.append({"url": url, "text": text[:50000]})
                for anchor in soup.find_all("a", href=True):
                    href = urljoin(url, anchor["href"])
                    if urlsplit(href).netloc == urlsplit(url).netloc and any(
                        word in (anchor.get_text(" ", strip=True).lower() + " " + href.lower())
                        for word in ("about", "team", "leadership", "founder", "contact", "company")
                    ):
                        queue.append(href)
            except requests.RequestException:
                continue
            time.sleep(self.delay)
        return pages
