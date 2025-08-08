# Books Scraper

Scrapes https://books.toscrape.com/ for training purposes. Extracts title, price, availability, rating, and link.

## Run
1. python3 -m venv venv
2. source venv/bin/activate    (Windows: venv\Scripts\activate)
3. pip install -r requirements.txt
4. python scrape_books.py --max-pages 3

Outputs: books.csv and books.json
