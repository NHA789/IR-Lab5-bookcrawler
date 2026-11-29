import hashlib, re, scrapy

RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}


class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls = ["https://books.toscrape.com/"]

    def __init__(self, max_pages=2, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.max_pages = max(1, int(max_pages))
        self.pages_seen = 0

    def parse(self, response):
        self.pages_seen += 1
        # follow every book on this listing page
        for card in response.css("article.product_pod"):
            href = card.css("h3 a::attr(href)").get()
            if href:
                yield response.follow(href, callback=self.parse_book)
        # go to next listing page until max_pages
        next_href = response.css("li.next a::attr(href)").get()
        if next_href and self.pages_seen < self.max_pages:
            yield response.follow(next_href, callback=self.parse)

    def parse_book(self, response):
        title = (response.css("div.product_main h1::text").get() or "").strip()
        desc_parts = response.css("#product_description + p::text").getall()
        description = " ".join(p.strip() for p in desc_parts).strip()
        category = response.css("ul.breadcrumb li:nth-child(3) a::text").get()

        price_gbp = None
        price_text = response.css("div.product_main p.price_color::text").get() or ""
        m = re.search(r"\d+(?:\.\d+)?", price_text)
        if m:
            price_gbp = float(m.group())

        rating = None
        rating_class = response.css("div.product_main p.star-rating::attr(class)").get() or ""
        for c in rating_class.split():
            if c in RATINGS:
                rating = RATINGS[c]

        avail = response.css("div.product_main p.availability::text").getall()
        availability = " ".join(a.strip() for a in avail).strip() or None

        yield {
            "doc_id": hashlib.sha1(response.url.encode("utf-8")).hexdigest()[:12],
            "title": title,
            "text": (title + "\n\n" + description).strip(),
            "description": description,
            "url": response.url,
            "category": category.strip() if category else None,
            "price_gbp": price_gbp,
            "rating": rating,
            "availability": availability,
            "source": "books.toscrape.com",
        }
