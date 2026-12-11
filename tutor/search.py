"""Web search and information fetching tools."""

from typing import Optional

try:
    from ddgs import DDGS
except ImportError:
    DDGS = None

import httpx


def search_web(query: str) -> str:
    """Search the web using DuckDuckGo.

    Args:
        query: Search query string

    Returns:
        Formatted search results
    """
    if DDGS is None:
        return "Web search unavailable: ddgs not installed"

    try:
        results = []
        ddgs = DDGS()
        for result in ddgs.text(query, max_results=5):
            results.append(f"- {result['title']}: {result['href']}")
        return "\n".join(results) if results else "No results found"
    except Exception as e:
        return f"Search failed: {e}"


def fetch_page(url: str, max_chars: int = 5000) -> str:
    """Fetch and extract text from a webpage.

    Args:
        url: URL to fetch
        max_chars: Maximum characters to return

    Returns:
        Plain text content from the page
    """
    try:
        response = httpx.get(url, timeout=10, follow_redirects=True)
        response.raise_for_status()

        # Simple text extraction (strip HTML tags)
        text = response.text

        # Remove script and style tags
        text = re.sub(r'<script.*?</script>', '', text, flags=re.DOTALL)
        text = re.sub(r'<style.*?</style>', '', text, flags=re.DOTALL)

        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '\n', text)

        # Clean up whitespace
        text = '\n'.join(line.strip() for line in text.split('\n') if line.strip())

        return text[:max_chars]
    except Exception as e:
        return f"Failed to fetch page: {e}"


import re

