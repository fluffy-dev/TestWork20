import asyncio
import logging
import datetime
from typing import List, Optional

import httpx
from bs4 import BeautifulSoup
from celery import Task, states
from celery.exceptions import Ignore
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from src.core.celery_app import celery_app
from src.core.config import quotes_settings, database_settings
from src.core.exceptions import ScrapingError
from src.quotes.repository import QuotesRepository
from src.quotes.schemas import QuoteCreate, QuoteForDB
from src.quotes.utils import generate_quote_hash

logger = logging.getLogger(__name__)


async def _parse_page_for_quotes(html_content: str) -> List[QuoteCreate]:
    """
    Parses the HTML content of a page to extract quotes.

    Args:
        html_content: The HTML content of the page.

    Returns:
        A list of QuoteCreate objects.
    """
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
                tags=tags, author=author, quote=cleaned_text, quote_hash=quote_hash
            )
        )
    return quotes_found


async def _fetch_and_parse_page(
        client: httpx.AsyncClient, page_url: str, semaphore: asyncio.Semaphore
) -> List[QuoteCreate]:
    """
    Fetches and parses a single page, respecting concurrency limits.

    Args:
        client: An httpx.AsyncClient instance.
        page_url: The URL of the page to fetch.
        semaphore: An asyncio.Semaphore to limit concurrency.

    Returns:
        A list of QuoteCreate objects from the page.

    Raises:
        ScrapingError: If a network error occurs.
    """
    async with semaphore:
        try:
            full_url = f"{quotes_settings.base_url}{page_url}"
            logger.info(f"Fetching page: {full_url}")
            response = await client.get(page_url)
            response.raise_for_status()
            return await _parse_page_for_quotes(response.text)
        except httpx.HTTPStatusError as e:
            logger.error(f"HTTP error fetching {e.request.url}: {e.response.status_code}")
            return []
        except httpx.RequestError as e:
            logger.error(f"Request error for {e.request.url}: {e}")
            raise ScrapingError(
                f"A network error occurred while trying to fetch {e.request.url}."
            ) from e


async def _scrape_all_quotes(
        task: Task, pages_to_parse: Optional[int] = None
) -> List[QuoteCreate]:
    """
    Orchestrates the concurrent scraping of quotes from the target website.

    Args:
        task: The Celery task instance for state updates.
        pages_to_parse: The number of pages to parse. If None, all pages are parsed.

    Returns:
        A list of all scraped QuoteCreate objects.
    """
    async with httpx.AsyncClient(base_url=quotes_settings.base_url) as client:
        logger.info("Starting URL discovery pass...")
        page_urls = ["/"]
        current_url = "/"
        while True:
            if pages_to_parse and len(page_urls) >= pages_to_parse:
                break
            try:
                response = await client.get(current_url)
                response.raise_for_status()
                soup = BeautifulSoup(response.text, "html.parser")
                next_page_li = soup.find("li", class_="next")
                if next_page_li and (next_link := next_page_li.find("a")):
                    current_url = next_link["href"]
                    page_urls.append(current_url)
                else:
                    break
            except httpx.HTTPStatusError:
                logger.warning(f"Could not discover next page from {current_url}. Stopping discovery.")
                break

        total_pages = len(page_urls)
        logger.info(f"Discovery complete. Found {total_pages} pages to scrape.")
        task.update_state(state='PROGRESS', meta={'current': 0, 'total': total_pages})

        semaphore = asyncio.Semaphore(quotes_settings.concurrent_requests)
        tasks = [_fetch_and_parse_page(client, url, semaphore) for url in page_urls]

        logger.info(f"Starting concurrent scraping with {quotes_settings.concurrent_requests} workers...")
        results_per_page = await asyncio.gather(*tasks)

    all_quotes = [quote for page_quotes in results_per_page for quote in page_quotes]
    logger.info(f"Scraping finished. Found a total of {len(all_quotes)} quotes.")
    return all_quotes


async def _save_quotes_to_db(db: AsyncIOMotorDatabase, quotes: List[QuoteCreate]):
    """
    Saves a list of quotes to the database.

    Args:
        db: An active Motor database session.
        quotes: A list of QuoteCreate objects to save.
    """
    if not quotes:
        logger.info("No new quotes were provided to save.")
        return

    repository = QuotesRepository(db)
    timestamp = datetime.datetime.now(datetime.timezone.utc)
    quotes_to_insert = [
        QuoteForDB(**quote.model_dump(), added_at=timestamp) for quote in quotes
    ]
    await repository.add_many(quotes_to_insert)
    logger.info("Database save operation complete.")


async def _async_task_runner(task: Task, pages_to_parse: Optional[int]):
    """
    The main asynchronous orchestrator for the task.

    This function safely manages the entire lifecycle of async resources,
    including the database client, within a single execution context.

    Args:
        task: The Celery task instance.
        pages_to_parse: The number of pages to parse.
    """
    db_client = None
    try:
        logger.info("Initializing Motor client for this task run...")
        db_client = AsyncIOMotorClient(database_settings.url)
        db = db_client.get_default_database()
        logger.info("Motor client initialized.")

        quotes_scraped = await _scrape_all_quotes(task, pages_to_parse=pages_to_parse)

        if quotes_scraped:
            logger.info(f"Preparing to save {len(quotes_scraped)} quotes.")
            await _save_quotes_to_db(db, quotes_scraped)
        else:
            logger.info("Scraping yielded no new quotes to save.")

    finally:
        if db_client:
            db_client.close()
            logger.info("Motor client for this task has been closed.")


@celery_app.task(
    name="quotes.parse_quotes",
    bind=True,
    autoretry_for=(ScrapingError,),
    retry_kwargs={'max_retries': 3},
    retry_backoff=True
)
def parse_quotes_task(self: Task, pages_to_parse: Optional[int] = None) -> None:
    """
    Celery task to scrape quotes and persist them to the database.

    This is the synchronous entry point called by the Celery worker. It uses
    `asyncio.run()` to execute a single, self-contained async runner function,
    which handles the entire process of scraping, database interaction, and
    resource cleanup. This design ensures stability by preventing event loop
    conflicts.

    Args:
        self: The task instance, passed automatically by `bind=True`.
        pages_to_parse: The number of pages to parse. If None, all pages
                        are scraped.
    """
    logger.info("Quote parsing task initiated.")
    try:
        asyncio.run(_async_task_runner(self, pages_to_parse))
        logger.info("Quote parsing task finished successfully.")
    except ScrapingError as e:
        logger.error(f"A network error occurred during scraping: {e}", exc_info=True)
        raise
    except Exception as e:
        logger.error(
            f"An unexpected error occurred during the parse_quotes_task: {e}",
            exc_info=True,
        )
        self.update_state(state=states.FAILURE, meta={'exc': str(e)})
        raise Ignore()