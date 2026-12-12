# Web Scraper for Quotes

A polite Python web scraper built with `requests` and `beautifulsoup4` that collects quotes, authors, and tags across all pages of **Quotes to Scrape**, saves them to structured JSON (`quotes.json`) and readable text (`quotes.txt`), and prints a summary of the results.

## Source & Legality

- **Target Site:** `https://quotes.toscrape.com`
- **Why it is allowed:** `quotes.toscrape.com` is an open sandbox website intentionally built for practicing web scraping. It hosts public literary quotes, requires no authentication, and contains no personal or sensitive user data.

## Scraping & Politeness Rules

This scraper follows responsible scraping practices:

1. **Descriptive `User-Agent`:** Every request identifies itself with `InternCircle-Python-Project4/1.0 (educational web scraper)`.
2. **Request Timeout:** All HTTP `GET` requests enforce `timeout=10` seconds so the script never hangs indefinitely.
3. **Polite Rate Limiting:** Waits `1` second (`time.sleep(1)`) between paginated requests so the server is not overloaded.
4. **Error Handling:** Checks `response.status_code`, calls `response.raise_for_status()`, and catches `Timeout`, `HTTPError`, and `RequestException` cleanly.
5. **Defensive Parsing:** Keeps CSS selectors (`div.quote`, `span.text`, `small.author`, `a.tag`, `li.next a`) in a single `SELECTORS` dictionary and checks for `None` before extracting text.

## Setup & Usage

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```
3. Or set up and run in one command:

   ```powershell
   python -m venv .venv; .\.venv\Scripts\pip.exe install -r requirements.txt; .\.venv\Scripts\python.exe scraper.py
   ```

4. Run the scraper:

   ```powershell
   python scraper.py
   ```

## Output Files

- `quotes.json` — UTF-8 JSON array of objects (`text`, `author`, `tags`) formatted with `indent=2` and `ensure_ascii=False`.
- `quotes.txt` — Human-readable numbered list of quotes, authors, and tags.
