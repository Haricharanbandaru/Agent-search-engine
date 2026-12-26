
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from app.services.safe_fetch import safe_fetch


def open_page(url: str, query: str = ""):
    if not url:
        raise ValueError("URL is required")

    page = safe_fetch(url)
    soup = BeautifulSoup(page["html"], "html.parser")

    for element in soup([
        "script", "style", "nav", "footer",
        "header", "noscript", "svg"
    ]):
        element.decompose()

    title = soup.title.get_text(strip=True) if soup.title else ""

    headings = [
        h.get_text(" ", strip=True)
        for h in soup.find_all(["h1", "h2", "h3"])
    ]

    paragraphs = [
        p.get_text(" ", strip=True)
        for p in soup.find_all("p")
        if p.get_text(strip=True)
    ]

    list_items = [
        li.get_text(" ", strip=True)
        for li in soup.find_all("li")
        if li.get_text(strip=True)
    ]

    content = paragraphs + list_items

    if query:
        terms = query.lower().split()

        content.sort(
            key=lambda text: sum(
                term in text.lower() for term in terms
            ),
            reverse=True
        )

    return {
        "url": page["url"],
        "title": title,
        "headings": headings,
        "content": content[:30],
        "query": query
    }
