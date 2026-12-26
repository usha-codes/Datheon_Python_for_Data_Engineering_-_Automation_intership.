import requests
from bs4 import BeautifulSoup
import csv
import json
import time
import logging
from pathlib import Path
from urllib.parse import urljoin
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


# ==================================
# 1. PROJECT CONFIGURATION
# ==================================

BASE_URL = "https://books.toscrape.com/"
OUTPUT_DIR = Path("output")
LOG_DIR = Path("logs")

OUTPUT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)


# ==================================
# 2. LOGGING CONFIGURATION
# ==================================

logging.basicConfig(
    filename=LOG_DIR / "scraper.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ==================================
# 3. CREATE REQUEST SESSION
# ==================================

session = requests.Session()

session.headers.update({
    "User-Agent": "BookSphere Educational Web Scraper"
})

retry_strategy = Retry(
    total=5,
    connect=5,
    read=5,
    status=5,
    backoff_factor=2,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

adapter = HTTPAdapter(max_retries=retry_strategy)

session.mount("https://", adapter)
session.mount("http://", adapter)


# ==================================
# 4. EXTRACT BOOK INFORMATION
# ==================================

def extract_books(soup, page_number, current_page_url):

    books = []

    book_items = soup.find_all(
        "article",
        class_="product_pod"
    )

    for book in book_items:

        title_tag = book.find("h3").find("a")

        title = title_tag.get("title", "").strip()

        price = book.find(
            "p",
            class_="price_color"
        ).get_text(strip=True)

        rating_tag = book.find(
            "p",
            class_="star-rating"
        )

        rating = rating_tag.get("class")[1]

        availability = book.find(
            "p",
            class_="instock availability"
        ).get_text(strip=True)

        product_link = title_tag.get("href")

        product_url = urljoin(
            current_page_url,
            product_link
        )

        book_data = {
            "title": title,
            "price": price,
            "rating": rating,
            "availability": availability,
            "category": "All Books",
            "product_url": product_url,
            "page_number": page_number
        }

        books.append(book_data)

    return books


# ==================================
# 5. SCRAPE WEBSITE PAGES
# ==================================

def scrape_website():

    all_books = []

    current_page_url = BASE_URL
    page_number = 1

    while current_page_url:

        print(f"Scraping page {page_number}...")

        try:

            response = session.get(
                current_page_url,
                timeout=20
            )

            response.raise_for_status()

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            # Make the current URL available
            # to the extraction function
            books = extract_books(
                soup,
                page_number,
                current_page_url
            )

            all_books.extend(books)

            print(
                f"Collected {len(books)} books "
                f"from page {page_number}"
            )

            logging.info(
                f"Page {page_number}: "
                f"{len(books)} books collected"
            )

            # Find the next page
            next_button = soup.find(
                "li",
                class_="next"
            )

            if next_button:

                next_link = next_button.find("a")

                current_page_url = urljoin(
                    current_page_url,
                    next_link.get("href")
                )

                page_number += 1

                time.sleep(0.5)

            else:

                current_page_url = None

        except requests.exceptions.RequestException as error:

            logging.error(
                f"Request error on page "
                f"{page_number}: {error}"
            )

            print("Website request failed:", error)

            break

        except (AttributeError, IndexError, TypeError) as error:

            logging.error(
                f"HTML parsing error on page "
                f"{page_number}: {error}"
            )

            print("Unable to extract page:", error)

            break

    return all_books


# ==================================
# 6. EXPORT DATA TO CSV
# ==================================

def save_to_csv(books):

    if not books:
        print("No book records available.")
        return

    csv_file = OUTPUT_DIR / "books.csv"

    fieldnames = books[0].keys()

    with open(
        csv_file,
        "w",
        newline="",
        encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()
        writer.writerows(books)

    print("CSV file saved:", csv_file)


# ==================================
# 7. EXPORT DATA TO JSON
# ==================================

def save_to_json(books):

    json_file = OUTPUT_DIR / "books.json"

    with open(
        json_file,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            books,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("JSON file saved:", json_file)


# ==================================
# 8. MAIN PROGRAM
# ==================================

def main():

    print("=" * 45)
    print("       WELCOME TO BOOKSPHERE")
    print("  Automated Book Data Scraper")
    print("=" * 45)

    books = scrape_website()

    print("\nTotal books collected:", len(books))

    save_to_csv(books)
    save_to_json(books)

    if len(books) >= 100:
        print("\nTarget achieved: 100+ records collected!")
    else:
        print("\n100-record target not achieved.")

    logging.info(
        f"Scraping completed. Total records: {len(books)}"
    )

    print("\nBookSphere scraping completed!")


if __name__ == "__main__":
    main()
