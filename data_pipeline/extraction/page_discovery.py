from urllib.parse import urljoin, urlsplit
from bs4 import BeautifulSoup


def discover_priority_pages(base_url: str, html: str) -> list[str]:
    base_domain = urlsplit(base_url).netloc
    candidates = []
    keywords = ("about", "team", "leadership", "founder", "company", "contact", "careers", "press")
    soup = BeautifulSoup(html, "html.parser")
    for link in soup.find_all("a", href=True):
        href = urljoin(base_url, link["href"])
        text = (link.get_text(" ", strip=True) + " " + link["href"]).lower()
        if urlsplit(href).netloc == base_domain and any(word in text for word in keywords):
            candidates.append(href)
    return list(dict.fromkeys(candidates))[:8]
