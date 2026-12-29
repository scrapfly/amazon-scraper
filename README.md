<p align="center">
  <a href="https://scrapfly.io/scrapers/amazon"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="./assets/cover-orbweb-night.svg">
    <img src="./assets/cover-orbweb-day.svg" alt="Scrapfly Amazon Scraper for Python. Products, search and reviews." width="100%">
  </picture></a>
</p>

# Amazon Scraper for Python

Look up a product by URL, collect search results or read reviews visible on a product page. Start with the [Amazon scraper guide](https://scrapfly.io/blog/posts/how-to-scrape-amazon) for a walkthrough, or try the local example below.

[Extracted fields](#extracted-fields) · [Source and contributions](https://github.com/scrapfly/scrapfly-scrapers/tree/main/amazon-scraper) · [Test results](https://github.com/scrapfly/scrapfly-scrapers/blob/ci-status/status/amazon-scraper.md) · [License](LICENSE)

## Try the example offline

With Python 3.12+, run this command from the repository root. It reads a [local example](results/product.json) and prints the first record's field names. It makes no requests and needs no credentials.

```sh
python preview.py
```

```json
["asin", "description", "features", "images", "info_table", "name", "rating_count", "stars", "style"]
```

The [sample](results/product.json) is a fictional blue mug. Use `asin` to distinguish variants and `style` to display the selected option. For example, the sample returns `SAMPLE0001` and `Blue, 350 ml`. The product parser does not expose a dedicated price field.

## Run with Scrapfly

Install dependencies in a virtual environment. Get a [Scrapfly API key](https://scrapfly.io/register) and set `SCRAPFLY_KEY` in your environment. Keep it out of source control.

```sh
python -m venv .venv
. .venv/bin/activate
python -m pip install "scrapfly-sdk>=1,<2" "parsel>=1.8.1,<2" "loguru>=0.7,<0.8"
```

Set `PRODUCT_URL` to a public Amazon product URL containing `/dp/` and a ten-character ASIN. Set `SEARCH_URL` to a search URL containing `/s?k=`. Use English search results. The parser reads English result counts. The supported storefronts are listed in [run.py](run.py). Pick one command. Each writes JSON to standard output.

```sh
python run.py product "$PRODUCT_URL"
python run.py search "$SEARCH_URL"
python run.py reviews "$PRODUCT_URL"
```

Live requests use [API credits](https://scrapfly.io/pricing). A product lookup can fetch more pages for variants. Search is limited to one page here. Reviews come from the product page and can require up to six attempts. Review pagination and sign-in are unsupported.

## Inputs

| Input | Meaning | Required | Default |
|---|---|---|---|
| Mode | `product`, `search` or `reviews` | Yes | None |
| URL | Public HTTPS URL for that mode | Yes | None |
| `SCRAPFLY_KEY` | API key for live runs | Live only | None |

## Extracted fields

Each JSON Schema lists common fields. A page may omit some of them.

### `product`

One record per variant. `rating_count` and `stars` contain the text shown on the page. Keys in `info_table` are product detail labels.

```json
{
  "type": "array",
  "items": {
    "type": "object",
    "properties": {
      "name": {"type": "string"},
      "asin": {"type": "string"},
      "description": {"type": "string"},
      "stars": {"type": "string"},
      "rating_count": {"type": "string"},
      "style": {"type": "string"},
      "features": {"type": "array", "items": {"type": "string"}},
      "images": {"type": "array", "items": {"type": "string"}},
      "info_table": {
        "type": "object",
        "additionalProperties": {"type": ["string", "null"]}
      }
    }
  }
}
```

<details>
<summary><code>search</code> · url, title, price, real_price</summary>

Each result has separate fields for the displayed price and the crossed-out list price. The rating count is numeric when available.

```json
{
  "type": "array",
  "items": {
    "type": "object",
    "properties": {
      "url": {"type": "string"},
      "title": {"type": ["string", "null"]},
      "price": {"type": ["string", "null"]},
      "real_price": {"type": ["string", "null"]},
      "rating": {"type": ["number", "null"]},
      "rating_count": {"type": ["integer", "null"]}
    }
  }
}
```

</details>

<details>
<summary><code>reviews</code> · text, title, location_and_date, verified</summary>

A review can have text without a title, date or star rating.

```json
{
  "type": "array",
  "items": {
    "type": "object",
    "properties": {
      "text": {"type": "string"},
      "title": {"type": ["string", "null"]},
      "location_and_date": {"type": ["string", "null"]},
      "verified": {"type": "boolean"},
      "rating": {"type": ["number", "null"]}
    }
  }
}
```

</details>

## Troubleshooting

If a response contains a notice instead of the product title, confirm the URL is public and the selected variant is available in the requested region. Keep your last complete record until a valid one arrives. An empty review list does not prove that the product has no reviews.

Run `python -m unittest -v test_preview test_run` to check the local schema, URL validation and Python call signatures. [Upstream tests](https://github.com/scrapfly/scrapfly-scrapers/blob/main/amazon-scraper/test.py) cover live extraction separately.

## Maintenance

This repository tracks [the maintained scraper](https://github.com/scrapfly/scrapfly-scrapers/tree/main/amazon-scraper).
See [UPSTREAM](UPSTREAM) for the exact revision and split tree.
[Report an issue upstream](https://github.com/scrapfly/scrapfly-scrapers/issues/new).
[Français](https://github.com/scrapfly/scrapfly-scrapers/blob/main/amazon-scraper/README.fr.md) · [Español](https://github.com/scrapfly/scrapfly-scrapers/blob/main/amazon-scraper/README.es.md) · [Deutsch](https://github.com/scrapfly/scrapfly-scrapers/blob/main/amazon-scraper/README.de.md)
