
from bs4 import BeautifulSoup
from app.services.safe_fetch import safe_fetch
from urllib.parse import urljoin as page_url_join


def inspect_page(url: str):
    page = safe_fetch(url)

    soup = BeautifulSoup(page["html"], "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else ""

    description_tag = soup.find(
        "meta",
        attrs={"name": "description"}
    )

    description = (
        description_tag.get("content", "")
        if description_tag else ""
    )

    headings = []

    for tag in soup.find_all(["h1", "h2", "h3"])[:30]:
        text = tag.get_text(" ", strip=True)

        if text:
            headings.append({
                "tag": tag.name,
                "text": text
            })

    links = []

    for tag in soup.find_all("a", href=True)[:30]:
        text = tag.get_text(" ", strip=True)

        if text:
            links.append({
                "text": text[:200],
                "url": str(page_url_join(page["url"], tag["href"]))
            })

    for tag in soup(["script", "style", "noscript", "svg"]):
        tag.decompose()

    main_content = soup.find("main") or soup.find("article") or soup.body

    text_preview = (
        main_content.get_text(" ", strip=True)
        if main_content else ""
    )

    return {
        "url": page["url"],
        "title": title,
        "description": description,
        "headings": headings,
        "links": links,
        "text_preview": text_preview[:3000]
    }
