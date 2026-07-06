# Books Scraper

A Python web scraper that collects every book from
[books.toscrape.com](https://books.toscrape.com) and exports the data to a CSV file.

Built as a portfolio project to demonstrate web scraping, HTML parsing,
and data handling in Python.

## Features

- Crawls the entire catalogue automatically — no hardcoded page count
- Extracts title, price, rating, availability, book link, and cover image URL
- Cleans and types the data: price as a number, rating as 1–5, absolute URLs
- Graceful error handling for network issues and malformed pages
- Polite scraping: request timeout, custom User-Agent, delay between requests
- Timestamped logging of progress and errors
- Exports to CSV ready for analysis in pandas or Excel

## Requirements

- Python 3.8+
- See `requirements.txt` for dependencies

## Installation

```bash
# Clone the repository
git clone https://github.com/develboxofficial/books-scraper.git
cd books-scraper

# (Optional) create and activate a virtual environment
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python src/scraper.py
```

The scraper will crawl all catalogue pages and write the results to
`data/books.csv`. The `data/` folder is created automatically if it
doesn't exist.

Example log output:
14:32:01 | INFO | Page 1 done — 20 books
14:32:02 | INFO | Page 2 done — 20 books
...
14:33:15 | INFO | No more pages after page-51 (404)
14:33:15 | INFO | Saved to data/books.csv
14:33:15 | INFO | Finished! Scraped 1000 books

## Output

The script produces `data/books.csv` with the following columns:

| Column         | Description                          | Example                          |
|----------------|--------------------------------------|----------------------------------|
| `title`        | Book title                           | A Light in the Attic             |
| `price`        | Price as a number                    | 51.77                            |
| `rating`       | Star rating from 1 to 5              | 3                                |
| `availability` | Stock status                         | In stock                         |
| `link`         | Absolute URL to the book page        | https://books.toscrape.com/...   |
| `cover`        | Absolute URL to the cover image      | https://books.toscrape.com/...   |

## How It Works

The scraper is organized into four functions:

- **`parse_book`** — extracts all fields from a single book's HTML block
- **`scrape_books`** — walks through catalogue pages until it reaches a 404
  or an empty page, collecting all books
- **`save_books`** — writes the collected data to CSV
- **`main`** — ties everything together and handles the empty-result case

Pagination stops automatically: the scraper keeps requesting pages until
the site returns a 404 or a page with no books, so it works regardless of
how many pages the catalogue has.

## Notes

This project scrapes [books.toscrape.com](https://books.toscrape.com), a site
built specifically for practicing web scraping. When scraping real websites,
always check the site's `robots.txt` and terms of service, and keep request
rates reasonable.

## License

MIT
