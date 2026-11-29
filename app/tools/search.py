from functools import lru_cache

from langchain_core.tools import tool
from tavily import TavilyClient

from app import config


@lru_cache(maxsize=1)
def _client() -> TavilyClient:
    if not config.TAVILY_API_KEY:
        raise RuntimeError("TAVILY_API_KEY is not set")
    return TavilyClient(config.TAVILY_API_KEY)


@tool
def search(query: str) -> str:
    """Search the internet for current events or facts about a given topic."""
    try:
        response = _client().search(query=query, search_depth="basic", max_results=5)
    except Exception as exc:  # return the error so the model can tell the user
        return f"Search failed: {exc}"

    return str(
        [
            {"title": r["title"], "url": r["url"], "content": r["content"]}
            for r in response["results"]
        ]
    )
