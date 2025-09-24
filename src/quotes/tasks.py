import logging
import asyncio
from datetime import datetime
from typing import List

import httpx
from bs4 import BeautifulSoup
from motor.motor_asyncio import AsyncIOMotorClient

from src.core.celery_app import celery_app
from src.core.config import settings
from src.quotes.repository import MongoQuotesRepository
from src.quotes.schemas import QuoteCreate, QuoteForDB
from src.quotes.utils import generate_quote_hash

logger = logging.getLogger(__name__)

BASE_URL = "https://quotes.toscrape.com"
# --- CONFIGURATION FOR CONCURRENCY ---
CONCURRENT_REQUESTS = 10


async def _parse_page_for_quotes(html_content: str) -> List[QuoteCreate]:
    soup = BeautifulSoup(html_content, "html.parser")
    quotes_found = []

    quote_elements = soup.find_all("div", class_="quote")

    for quote_element in quote_elements:
        text = quote_element.find("span", class_="text").get_text(strip=True)
        author = quote_element.find("small", class_="author").get_text(strip=True)
        tags = [
            tag.get_text(strip=True)
            for tag in quote_element.find_all("a", class_="tag")
        ]

        cleaned_text = text.replace("“", "").replace("”", "")
        quote_hash = generate_quote_hash(author, cleaned_text)

        quotes_found.append(
            QuoteCreate(
                tags=tags,
                author=author,
                quote=cleaned_text,
                quote_hash=quote_hash,
            )
        )
    return quotes_found


async def _fetch_and_parse_page(
        client: httpx.AsyncClient,
        page_url: str,
        semaphore: asyncio.Semaphore
) -> List[QuoteCreate]:
    """
    Fetches and parses a single page within the semaphore's control.

    Args:
        client: The shared httpx client.
        page_url: The specific page URL to scrape (e.g., '/page/2/').
        semaphore: The asyncio.Semaphore to limit concurrency.

    Returns:
        A list of quotes found on the page, or an empty list if an error occurs.
    """
    async with semaphore:
        try:
            logger.info(f"Fetching page: {BASE_URL}{page_url}")
            response = await client.get(page_url)
            response.raise_for_status()
            return await _parse_page_for_quotes(response.text)
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching {e.request.url}: {e.response.status_code}")
            return []


async def _scrape_all_quotes() -> List[QuoteCreate]:
    """
    Scrapes all pages of quotes.toscrape.com concurrently.

    This function first performs a discovery pass to find all page URLs,
    then fetches and parses them in parallel using a controlled number of
    concurrent requests.
    """
    async with httpx.AsyncClient(base_url=BASE_URL) as client:
        # 1. Discovery Pass: Find all page URLs first
        logger.info("Starting URL discovery pass...")
        page_urls = ["/"]
        current_url = "/"
        while True:
            response = await client.get(current_url)
            soup = BeautifulSoup(response.text, "html.parser")
            next_page_li = soup.find("li", class_="next")
            if next_page_li and (next_link := next_page_li.find("a")):
                current_url = next_link["href"]
                page_urls.append(current_url)
            else:
                break
        logger.info(f"Discovery complete. Found {len(page_urls)} pages.")

        # 2. Concurrent Pass: Fetch and parse all pages
        semaphore = asyncio.Semaphore(CONCURRENT_REQUESTS)
        tasks = [
            _fetch_and_parse_page(client, url, semaphore) for url in page_urls
        ]

        logger.info(f"Starting concurrent scraping with {CONCURRENT_REQUESTS} workers...")
        results_per_page = await asyncio.gather(*tasks)

    # 3. Flatten the list of lists into a single list of quotes
    all_quotes = [quote for page_quotes in results_per_page for quote in page_quotes]

    logger.info(f"Scraping finished. Found a total of {len(all_quotes)} quotes.")
    return all_quotes


@celery_app.task(name="quotes.parse_quotes")
def parse_quotes_task() -> None:
    import asyncio

    logger.info("Starting quote parsing task...")

    quotes_scraped: List[QuoteCreate] = asyncio.run(_scrape_all_quotes())

    db_client = None
    try:
        logger.info(f"Preparing to save {len(quotes_scraped)} quotes to the database.")
        db_client = AsyncIOMotorClient(settings.MONGO_URL)
        db = db_client.get_default_database()
        repository = MongoQuotesRepository(db)

        timestamp = datetime.utcnow()
        quotes_to_insert: List[QuoteForDB] = [
            QuoteForDB(**quote.model_dump(), added_at=timestamp)
            for quote in quotes_scraped
        ]

        async def save_data():
            if quotes_to_insert:
                await repository.add_many(quotes_to_insert)

        asyncio.run(save_data())
        logger.info("Successfully finished saving quotes.")
    except Exception as e:
        logger.error(f"An error occurred during the parse_quotes_task: {e}", exc_info=True)
    finally:
        if db_client:
            db_client.close()
            logger.info("MongoDB connection closed.")