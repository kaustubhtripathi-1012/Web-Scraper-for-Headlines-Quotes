from collections import Counter
import json
from pathlib import Path
import time
from typing import Any
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup, Tag

BASE_URL = "https://quotes.toscrape.com"
REQUEST_TIMEOUT_SECONDS = 10
POLITE_DELAY_SECONDS = 1.0
HEADERS = {
    "User-Agent": "InternCircle-Python-Project4/1.0 (educational web scraper)"
}

# Keep CSS selectors in one place so they are easy to update if the site changes.
SELECTORS = {
    "quote_card": "div.quote",
    "text": "span.text",
    "author": "small.author",
    "tags": "a.tag",
    "next_link": "li.next a",
}


def fetch_page(url: str) -> BeautifulSoup:
    """Fetch a single HTML page and return a parsed BeautifulSoup object."""
    response = requests.get(url, headers=HEADERS, timeout=REQUEST_TIMEOUT_SECONDS)
    if response.status_code != 200:
        print(f"Warning: received HTTP {response.status_code} for {url}")
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def extract_quote(card: Tag) -> dict[str, Any] | None:
    """Extract text, author, and tags from a single quote container element."""
    text_el = card.select_one(SELECTORS["text"])
    author_el = card.select_one(SELECTORS["author"])

    if text_el is None or author_el is None:
        return None

    tags = [
        tag_el.get_text(strip=True)
        for tag_el in card.select(SELECTORS["tags"])
        if tag_el.get_text(strip=True)
    ]

    return {
        "text": text_el.get_text(strip=True),
        "author": author_el.get_text(strip=True),
        "tags": tags,
    }


def scrape_all_quotes(start_url: str = BASE_URL) -> list[dict[str, Any]]:
    """Scrape all pages starting at start_url until no Next link remains."""
    quotes: list[dict[str, Any]] = []
    next_url: str | None = start_url
    page_number = 1

    while next_url:
        print(f"Fetching page {page_number}: {next_url}")
        soup = fetch_page(next_url)

        for card in soup.select(SELECTORS["quote_card"]):
            quote = extract_quote(card)
            if quote is not None:
                quotes.append(quote)

        next_el = soup.select_one(SELECTORS["next_link"])
        href = next_el.get("href") if next_el is not None else None
        next_url = urljoin(BASE_URL, str(href)) if href else None

        if next_url:
            time.sleep(POLITE_DELAY_SECONDS)
            page_number += 1

    return quotes


def save_json(quotes: list[dict[str, Any]], output_path: Path) -> None:
    """Save scraped quotes to a UTF-8 JSON file."""
    with output_path.open("w", encoding="utf-8") as f:
        json.dump(quotes, f, indent=2, ensure_ascii=False)


def save_text(quotes: list[dict[str, Any]], output_path: Path) -> None:
    """Save scraped quotes to a human-readable UTF-8 text file."""
    with output_path.open("w", encoding="utf-8") as f:
        for index, quote in enumerate(quotes, start=1):
            tags_str = ", ".join(quote["tags"]) if quote["tags"] else "none"
            f.write(f"{index}. {quote['text']}\n")
            f.write(f"   — {quote['author']}\n")
            f.write(f"   Tags: {tags_str}\n\n")


def print_summary(quotes: list[dict[str, Any]]) -> None:
    """Print total quotes, most quoted author, and most common tag."""
    total_quotes = len(quotes)
    print("\n--- Scrape Summary ---")
    print(f"Total quotes scraped: {total_quotes}")

    if not quotes:
        print("No quotes were found.")
        return

    author_counts = Counter(q["author"] for q in quotes)
    top_author, top_author_count = author_counts.most_common(1)[0]
    print(f"Most quoted author: {top_author} ({top_author_count} quotes)")

    tag_counts = Counter(tag for q in quotes for tag in q["tags"])
    if tag_counts:
        top_tag, top_tag_count = tag_counts.most_common(1)[0]
        print(f"Most common tag: {top_tag} ({top_tag_count} occurrences)")
    else:
        print("Most common tag: none")


def main() -> int:
    """Run the scraper, save outputs, and report summary statistics."""
    try:
        quotes = scrape_all_quotes()
    except requests.exceptions.Timeout:
        print("Error: The request timed out while connecting to the server.")
        return 1
    except requests.exceptions.HTTPError as exc:
        print(f"HTTP error while scraping: {exc}")
        return 1
    except requests.exceptions.RequestException as exc:
        print(f"Network error while scraping: {exc}")
        return 1

    output_dir = Path(__file__).resolve().parent
    json_path = output_dir / "quotes.json"
    txt_path = output_dir / "quotes.txt"

    save_json(quotes, json_path)
    save_text(quotes, txt_path)
    print_summary(quotes)
    print(f"\nSaved JSON to: {json_path.name}")
    print(f"Saved readable text to: {txt_path.name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
