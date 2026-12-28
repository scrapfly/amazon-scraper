"""Run one selected scraper. No network calls until an input is supplied."""

import argparse
import asyncio
import json
import os
import re
from urllib.parse import parse_qs, urlsplit
from uuid import uuid4


class AmazonExample:
    STORES = {"amazon.com", "amazon.es", "amazon.co.uk", "amazon.ca", "amazon.de", "amazon.fr", "amazon.it"}

    @classmethod
    def normalize(cls, mode: str, url: str) -> str:
        parts = urlsplit(url)
        if (
            parts.scheme != "https"
            or not parts.hostname
            or parts.hostname.removeprefix("www.") not in cls.STORES
            or parts.username is not None
            or parts.port not in (None, 443)
            or "\\" in url
        ):
            raise ValueError("Use a supported Amazon HTTPS URL without credentials")
        if mode == "search":
            if parts.path.rstrip("/") != "/s" or not parse_qs(parts.query).get("k"):
                raise ValueError("Search needs a /s URL with a k query")
            return parts._replace(fragment="").geturl()
        match = re.fullmatch(r"/(?:[^/]+/)?dp/([A-Za-z0-9]{10})(?:/.*)?", parts.path)
        if not match:
            raise ValueError("Product and reviews need a /dp/ URL with a ten-character ASIN")
        return f"https://{parts.hostname}/dp/{match[1].upper()}"

    @staticmethod
    async def run(mode: str, url: str) -> list:
        import amazon

        amazon.BASE_CONFIG.update(tags=["amazon-example"], correlation_id=f"amazon-{uuid4().hex}")
        if mode == "search":
            return await amazon.scrape_search(url, max_pages=1)
        if mode == "reviews":
            return await amazon.scrape_reviews(url)
        return await amazon.scrape_product(url)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["product", "search", "reviews"])
    parser.add_argument("url", help="Public Amazon HTTPS URL")
    args = parser.parse_args()
    try:
        target = AmazonExample.normalize(args.mode, args.url)
    except ValueError as exc:
        parser.error(str(exc))
    if not os.getenv("SCRAPFLY_KEY"):
        parser.error("Set SCRAPFLY_KEY before running a live scrape")
    print(json.dumps(asyncio.run(AmazonExample.run(args.mode, target)), indent=2, ensure_ascii=False))
