import logging
import re
import time
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
import requests
from bs4 import BeautifulSoup

# Configuration
BASE_URL = "https://books.toscrape.com/catalogue/"
HEADERS = {"User-Agent": "Mozilla/5.0"}
RATING_MAP = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}

OUTPUT_DIR = Path("data")
OUTPUT_FILE = OUTPUT_DIR / "books.csv"
REQUEST_DELAY = 0.5

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger(__name__)


def parse_book(book):
    """Extract data for a single book from its <article> HTML block"""
    title_tag = book.h3.a if book.h3 else None
    title = title_tag["title"] if title_tag else "N/A"
    link = urljoin(BASE_URL, title_tag["href"]) if title_tag else "N/A"

    img_tag = book.find("img")
    cover = urljoin(BASE_URL, img_tag["src"]) if img_tag else "N/A"

    price_tag = book.find("p", class_="price_color")
    price = float(re.sub(r"[^\d.]", "", price_tag.text)) if price_tag else None

    avail_tag = book.find("p", class_="instock availability")
    availability = avail_tag.text.strip() if avail_tag else "N/A"

    rating_tag = book.find("p", class_="star-rating")
    rating = RATING_MAP.get(rating_tag["class"][1]) if rating_tag else None

    return {
        "title": title,
        "price": price,
        "rating": rating,
        "availability": availability,
        "link": link,
        "cover": cover,
    }


def scrape_books():
    """Crawl all catalogue pages and return a list of books"""
    all_books = []

    with requests.Session() as session:
        session.headers.update(HEADERS)
        page = 1

        while True:
            url = f"{BASE_URL}page-{page}.html"
            try:
                response = session.get(url, timeout=10)
                response.raise_for_status()
                response.encoding = "utf-8"
            except requests.HTTPError:
                logger.info("No more pages after page-%s (404)", page)
                break
            except requests.RequestException as e:
                logger.error("Network error on page %s: %s", page, e)
                break

            soup = BeautifulSoup(response.text, "html.parser")
            books = soup.find_all("article", class_="product_pod")

            if not books:
                logger.info("No books found on page %s — stopping", page)
                break

            for book in books:
                all_books.append(parse_book(book))

            logger.info("Page %s done — %s books", page, len(books))
            page += 1
            time.sleep(REQUEST_DELAY)

    return all_books


def save_books(books):
    """Save the list of books to a CSV file"""
    OUTPUT_DIR.mkdir(exist_ok=True)
    df = pd.DataFrame(books)
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")
    logger.info("Saved to %s", OUTPUT_FILE)


def main():
    books = scrape_books()

    if not books:
        logger.warning("No books scraped — check the site or the selectors")
        return

    save_books(books)
    logger.info("Finished! Scraped %s books", len(books))


if __name__ == "__main__":
    main()
