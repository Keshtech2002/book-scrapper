#!/usr/bin/env python3
"""
scrape_books.py
Scrapes http://books.toscrape.com/ for book title, price, availability, rating and product page.
Usage:
    python scrape_books.py --max-pages 5
"""
import argparse
import csv
import json
import time
import random
import sys
from urllib.parse import urljoin
from urllib import robotparser

import requests
from bs4 import BeautifulSoup

BASE_URL = "http://books.toscrape.com/"

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}

def check_robots(base_url, user_agent="*"):
    robots_url = urljoin(base_url, "robots.txt")
    rp = robotparser.RobotFileParser()
    rp.set_url(robots_url)
    try:
        rp.read()
    except Exception:
        print(f"[WARN] Could not read robots.txt at {robots_url} — proceeding cautiously.")
        return True
    return rp.can_fetch(user_agent, base_url)

def parse_book_article(article, page_url):
    a = article.find("h3").find("a")
    title = a["title"].strip()
    relative_link = a["href"]
    link = urljoin(page_url, relative_link)
    price = article.find("p", class_="price_color").get_text().strip()
    availability = article.find("p", class_="instock availability").get_text().strip()
    rating_classes = article.find("p", class_="star-rating")["class"]
    rating_word = next((c for c in rating_classes if c != "star-rating"), "")
    rating = RATING_MAP.get(rating_word, None)
    return {
        "title": title,
        "price": price,
        "availability": availability,
        "rating": rating,
        "link": link
    }

def scrape_pages(start_url, max_pages=5, min_delay=1.0, max_delay=2.5):
    session = requests.Session()
    session.headers.update({
        "User-Agent": "StudentScraper/1.0 (+mailto:your-email@example.com)"
    })

    if not check_robots(start_url, user_agent="*"):
        print("[ERROR] robots.txt disallows scraping the site. Stop.")
        sys.exit(1)

    results = []
    # Iterate page-1..page-n: pages are at /catalogue/page-#.html after first
    for i in range(1, max_pages + 1):
        if i == 1:
            page_url = start_url
        else:
            page_url = urljoin(start_url, f"catalogue/page-{i}.html")

        print(f"[INFO] Fetching page {i}: {page_url}")
        r = session.get(page_url, timeout=10)
        if r.status_code == 404:
            print("[INFO] Reached end of pages (404). Stopping.")
            break
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "lxml")

        articles = soup.find_all("article", class_="product_pod")
        if not articles:
            print("[INFO] No product pods found on this page — stopping.")
            break

        for art in articles:
            try:
                book = parse_book_article(art, page_url)
                results.append(book)
            except Exception as e:
                print(f"[WARN] Failed to parse one book: {e}")

        # delay
        time.sleep(random.uniform(min_delay, max_delay))

    return results

def save_csv(data, filename="books.csv"):
    if not data:
        print("[INFO] No data to write to CSV.")
        return
    keys = data[0].keys()
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for item in data:
            writer.writerow(item)
    print(f"[INFO] CSV saved to {filename}")

def save_json(data, filename="books.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"[INFO] JSON saved to {filename}")

def main():
    parser = argparse.ArgumentParser(description="Scrape books.toscrape.com")
    parser.add_argument("--max-pages", type=int, default=5, help="Max number of pages to scrape")
    parser.add_argument("--min-delay", type=float, default=1.0, help="Minimum delay between requests")
    parser.add_argument("--max-delay", type=float, default=2.5, help="Maximum delay between requests")
    parser.add_argument("--csv", default="books.csv", help="CSV output filename")
    parser.add_argument("--json", default="books.json", help="JSON output filename")
    args = parser.parse_args()

    data = scrape_pages(BASE_URL, max_pages=args.max_pages, min_delay=args.min_delay, max_delay=args.max_delay)
    save_csv(data, args.csv)
    save_json(data, args.json)
    print(f"[DONE] Scraped {len(data)} books.")

if __name__ == "__main__":
    main()
