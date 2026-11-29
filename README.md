# IR Lab 5 - bookcrawler

Scrapy project for IR Lab 5. It crawls 2 listing pages of https://books.toscrape.com/ and the detail page of each book, which gives about 40 books.

## Run

```bash
cd bookcrawler
scrapy crawl books -a max_pages=2 -O books_scrapy.json -O books_scrapy.csv
```

## Files

- `bookcrawler/spiders/books.py` - the spider with `parse` and `parse_book`
- `bookcrawler/settings.py` - polite settings: robots.txt on, 1 request at a time, 0.5 sec delay
- `books_scrapy.json`, `books_scrapy.csv` - output of the crawl
