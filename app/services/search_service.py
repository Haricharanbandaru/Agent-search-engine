
import os
from tavily import TavilyClient


def search_web(query: str, max_results: int = 5, search_depth: str = "advanced"):
    api_key = os.getenv("TAVILY_API_KEY")

    if not api_key:
        raise ValueError("TAVILY_API_KEY is missing from .env")

    client = TavilyClient(api_key=api_key)

    response = client.search(
        query=query,
        search_depth=search_depth,
        max_results=max_results,
        include_answer=False,
        include_raw_content=False
    )

    results = response.get("results", [])

    sources = []

    for result in results:
        sources.append({
            "title": result.get("title", ""),
            "url": result.get("url", ""),
            "snippet": result.get("content", ""),
            "relevance_score": result.get("score", 0.0),
            "published_date": result.get("published_date")
        })

    # Rank sources by Tavily's relevance score.
    sources.sort(
        key=lambda item: item["relevance_score"],
        reverse=True
    )

    return {
        "query": query,
        "total_results": len(sources),
        "sources": sources
    }
