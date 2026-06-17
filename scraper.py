"""
scraper.py — Web scraping logic for product extraction.
Targets books.toscrape.com by default; handles missing values gracefully.
"""

import requests
from bs4 import BeautifulSoup
from typing import Generator

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}

# Rating words used by books.toscrape.com
RATING_MAP = {
    "One": "1 ★",
    "Two": "2 ★",
    "Three": "3 ★",
    "Four": "4 ★",
    "Five": "5 ★",
}


def _parse_books_page(soup: BeautifulSoup) -> list[dict]:
    """Extract products from a single books.toscrape.com page."""
    products = []
    articles = soup.select("article.product_pod")
    for article in articles:
        # Name
        name_tag = article.select_one("h3 a")
        name = name_tag["title"] if name_tag and name_tag.has_attr("title") else (
            name_tag.get_text(strip=True) if name_tag else "N/A"
        )

        # Price
        price_tag = article.select_one("p.price_color")
        price = price_tag.get_text(strip=True) if price_tag else "N/A"

        # Rating
        rating_tag = article.select_one("p.star-rating")
        rating_word = rating_tag["class"][1] if rating_tag else None
        rating = RATING_MAP.get(rating_word, "N/A") if rating_word else "N/A"

        products.append({"Name": name, "Price": price, "Rating": rating})
    return products


def _get_next_url(soup: BeautifulSoup, base_url: str, current_url: str) -> str | None:
    """Return the URL of the next page, or None if on the last page."""
    next_btn = soup.select_one("li.next a")
    if not next_btn:
        return None
    href = next_btn["href"]
    # Build absolute URL
    if href.startswith("http"):
        return href
    # For catalogue/ sub-pages the relative path needs the catalogue prefix
    if "catalogue/" in current_url:
        base = current_url.rsplit("/", 1)[0]
    else:
        base = base_url.rstrip("/") + "/catalogue"
    return f"{base}/{href}"


def scrape(
    url: str,
    progress_callback=None,
    stop_event=None,
) -> Generator[dict, None, None]:
    """
    Generator that yields one product dict at a time.

    Args:
        url: Starting URL to scrape.
        progress_callback: Optional callable(message: str) for status updates.
        stop_event: Optional threading.Event; scraping stops when set.
    """
    session = requests.Session()
    session.headers.update(HEADERS)

    current_url = url
    page_num = 1

    while current_url:
        if stop_event and stop_event.is_set():
            break

        if progress_callback:
            progress_callback(f"Scraping page {page_num}…  {current_url}")

        try:
            response = session.get(current_url, timeout=15)
            response.raise_for_status()
        except requests.exceptions.RequestException as exc:
            raise ConnectionError(f"Failed to fetch {current_url}: {exc}") from exc

        soup = BeautifulSoup(response.text, "html.parser")

        products = _parse_books_page(soup)
        if not products:
            break

        for product in products:
            if stop_event and stop_event.is_set():
                return
            yield product

        next_url = _get_next_url(soup, url, current_url)
        current_url = next_url
        page_num += 1
