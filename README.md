# Quotes Scraper API

[![Python Version](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Framework](https://img.shields.io/badge/Framework-FastAPI-blue)](https://fastapi.tiangolo.com/)
[![Database](https://img.shields.io/badge/Database-MongoDB-green)](https://www.mongodb.com/)
[![Task Queue](https://img.shields.io/badge/Task%20Queue-Celery-orange)](https://docs.celeryq.dev/en/stable/)

An asynchronous, production-ready RESTful API built with FastAPI to scrape quotes from [quotes.toscrape.com](http://quotes.toscrape.com/), store them in a MongoDB database, and serve them to clients with filtering and pagination.

## Overview

This project provides a robust backend solution for web scraping and data serving. It leverages a modern, asynchronous technology stack to ensure high performance and scalability. The core functionality involves launching a background task via a REST endpoint to scrape a website. The scraped data is then de-duplicated and stored. Another set of endpoints allows clients to retrieve this data with powerful filtering and pagination capabilities.

## Key Features

-   **Asynchronous from the Ground Up**: Built with FastAPI and `async/await` syntax for high-performance, non-blocking I/O.
-   **Background Task Processing**: Uses Celery and Redis for handling long-running, resource-intensive scraping tasks without blocking the API.
-   **Clean, Decoupled Architecture**: Employs a Service Layer and Repository Pattern to separate business logic from data access, enhancing maintainability and testability.
-   **Robust Data Persistence**: Utilizes MongoDB with the `motor` async driver, ideal for storing semi-structured scraped data.
-   **Dependency Injection**: Follows a clean DI approach for managing dependencies, making the codebase modular and easy to refactor.
-   **Automatic API Documentation**: Leverages FastAPI's native support for OpenAPI and Swagger UI for interactive, auto-generated documentation.
-   **Configuration Management**: Centralized and environment-aware configuration using Pydantic's `BaseSettings`.

## Architectural Decisions & Philosophy

This project was designed with production readiness in mind. Every technology and pattern was chosen for specific reasons to build a scalable, maintainable, and robust application.

#### **Why FastAPI?**

FastAPI was chosen for its incredible performance, which rivals that of NodeJS and Go. Its native support for `async` operations is a perfect fit for I/O-bound tasks like web scraping and database interactions. Furthermore, its automatic data validation via Pydantic and interactive API documentation (Swagger UI/ReDoc) drastically reduce development time and improve developer experience.

#### **Why MongoDB with Motor?**

The data we scrape (quotes, authors, tags) is document-oriented and doesn't require a rigid schema, making MongoDB a natural fit. **Motor** is the officially recommended asynchronous driver for MongoDB, which integrates seamlessly into our FastAPI application, ensuring that database operations do not block the event loop.

#### **Why Celery for Background Tasks?**

Web scraping can be a long and unpredictable process. Performing it within an HTTP request-response cycle is not feasible as it would lead to request timeouts. **Celery** is the industry-standard distributed task queue for Python. It allows us to offload the scraping process to background "worker" processes, making the API responsive. The API can accept a task, immediately return a task ID to the client, and the worker can process the job independently.

#### **Why the Repository and Service Layer Pattern?**

-   **Repository Pattern (`QuotesRepository`)**: This pattern provides an abstraction layer over the database. The service layer doesn't need to know *how* data is stored or queried (e.g., MongoDB queries, SQL, etc.). It simply calls methods like `add_many()` or `find_by()`. This decouples our business logic from the database, making it possible to switch the database implementation with minimal changes to the core logic.

-   **Service Layer (`QuotesService`)**: This layer encapsulates all the business logic. It orchestrates the flow of data and operations between the API endpoints (the presentation layer) and the data access layer (the repository). This separation of concerns keeps our endpoint functions thin and focused on handling HTTP requests and responses, while the complex logic resides in the service.

#### **Why My Dependency Injection Style?**

The use of `Annotated[Type, Depends()]` is a modern and explicit way to handle DI in FastAPI. While FastAPI's `Depends()` is powerful, this approach makes dependencies clearer and leverages Python's type-hinting system more effectively. It respects the principle of "Inversion of Control," where components declare their dependencies rather than creating them, which is fundamental for building testable and modular applications.

## Project Structure

The project is organized into a `src` layout, promoting clear separation of concerns.

```
.
├── src
│   ├── core                 # Core application components (DB, Celery, config)
│   │   ├── config.py        # Centralized Pydantic settings management
│   │   ├── database         # MongoDB connection and session management
│   │   ├── celery_app.py    # Celery application instance
│   │   └── ...
│   │
│   ├── quotes               # The "quotes" feature module
│   │   ├── dependency       # DI helpers for the quotes module
│   │   ├── router.py        # API endpoints for quotes
│   │   ├── service.py       # Business logic for quotes
│   │   ├── repository.py    # Data access logic for quotes (MongoDB)
│   │   ├── schemas.py       # Pydantic models for data validation and serialization
│   │   ├── tasks.py         # Celery task definitions for scraping
│   │   └── ...
│   │
│   ├── main.py              # FastAPI application entry point
│   └── router.py            # Root API router
│
├── docker-compose.yml       # Orchestrates the application and its services
├── Dockerfile               # Defines the Python application container
└── .env.example             # Example environment variables
```

## Getting Started

You can run this project using Docker (recommended for ease of use) or by setting up a local Python environment.

### Prerequisites

-   Docker and Docker Compose
-   Python 3.11+ (for manual setup)

---

### 1. Docker Setup (Recommended)

This is the simplest way to get the entire application stack (API, Celery Worker, MongoDB, Redis) running.

**Step 1: Clone the repository**

```bash
git clone https://github.com/fluffy-dev/TestWork20.git
cd TestWork20
```

**Step 2: Create the environment file**

Copy the example environment file. You can customize the values, but the defaults are configured to work with `docker-compose`.

```bash
cp .env.example .env
```

**`.env` file contents:**

```ini
# MongoDB Settings
DB_USER=myuser
DB_PASSWORD=mypassword
DB_NAME=quotesdb
DB_HOST=mongo
DB_PORT=27017

# Redis Settings
REDIS_HOST=redis
REDIS_PORT=6379

# Quotes Collection Settings
QUOTES_COLLECTION=quotes
BASE_URL=https://quotes.toscrape.com
CONCURRENT_REQUESTS=10
```

**Step 3: Build and run the services**

From the root of the project, run:

```bash
docker-compose up --build -d
```

This command will:
-   Build the FastAPI application image.
-   Pull official images for MongoDB and Redis.
-   Start all services in detached mode.

**Step 4: You're all set!**

-   **API is running at**: `http://localhost:8000`
-   **Interactive Docs (Swagger UI)**: `http://localhost:8000/docs`
-   **Alternative Docs (ReDoc)**: `http://localhost:8000/redoc`

---

### 2. Manual Setup (Alternative)

If you prefer not to use Docker, you can run the services locally.

**Step 1: Set up MongoDB and Redis**

Ensure you have local instances of MongoDB and Redis running and accessible.

**Step 2: Create and configure your `.env` file**

Update the `DB_HOST` and `REDIS_HOST` to point to your local instances (e.g., `localhost` or `127.0.0.1`).

**Step 3: Set up a virtual environment and install dependencies**

```bash
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
pip install -r requirements.txt
```

**Step 4: Run the FastAPI application**

```bash
uvicorn src.main:app --host 0.0.0.0 --port 8000 --reload
```

**Step 5: Run the Celery worker**

In a separate terminal (with the virtual environment activated), start the Celery worker:

```bash
celery -A src.core.celery_app worker --loglevel=info
```

## API Endpoints Documentation

### 1. Create a Background Scraping Task

Launches a Celery background task to scrape quotes from the website.

-   **Endpoint**: `POST /api/v1/quotes/parse-task`
-   **Status Code**: `202 ACCEPTED`
-   **Query Parameters**:
    -   `pages_to_parse` (optional, integer): The number of pages to scrape. If omitted, all pages will be scraped.
-   **Success Response**: An object containing the ID of the dispatched task.

**Example `curl` Request (scrape first 5 pages):**

```bash
curl -X 'POST' \
  'http://localhost:8000/api/v1/quotes/parse-task?pages_to_parse=5' \
  -H 'accept: application/json' \
  -d ''
```

**Example Response:**

```json
{
  "task_id": "f2b9b8b0-5b4e-4a6c-8e8e-1f7c7d7e7e7e"
}
```

### 2. Get the Status of a Parsing Task

Retrieves the current status and result of a background scraping task.

-   **Endpoint**: `GET /api/v1/quotes/parse-task/{task_id}`
-   **Success Response**: An object with the task's current status and result (if any). Possible statuses include `PENDING`, `STARTED`, `PROGRESS`, `SUCCESS`, `FAILURE`.

**Example `curl` Request:**

```bash
curl -X 'GET' \
  'http://localhost:8000/api/v1/quotes/parse-task/f2b9b8b0-5b4e-4a6c-8e8e-1f7c7d7e7e7e' \
  -H 'accept: application/json'
```

**Example Response (in progress):**

```json
{
  "task_id": "f2b9b8b0-5b4e-4a6c-8e8e-1f7c7d7e7e7e",
  "status": "PROGRESS",
  "result": {
    "current": 5,
    "total": 10
  }
}
```

**Example Response (completed):**

```json
{
  "task_id": "f2b9b8b0-5b4e-4a6c-8e8e-1f7c7d7e7e7e",
  "status": "SUCCESS",
  "result": null
}
```

### 3. Get Quotes from the Database

Retrieves a paginated list of quotes stored in the database, with optional filtering.

-   **Endpoint**: `GET /api/v1/quotes`
-   **Query Parameters**:
    -   `author` (optional, string): Filter quotes by author name (case-insensitive).
    -   `tag` (optional, string): Filter quotes by a specific tag (case-insensitive).
    -   `skip` (integer, default: 0): The number of quotes to skip for pagination.
    -   `limit` (integer, default: 10): The maximum number of quotes to return.
-   **Success Response**: A list of quote objects.

**Example `curl` Request (find quotes by Albert Einstein):**

```bash
curl -X 'GET' \
  'http://localhost:8000/api/v1/quotes?author=Albert%20Einstein&limit=5' \
  -H 'accept: application/json'
```

**Example Response:**

```json
[
  {
    "tags": [
      "change",
      "deep-thoughts",
      "thinking",
      "world"
    ],
    "author": "Albert Einstein",
    "quote": "The world as we have created it is a process of our thinking. It cannot be changed without changing our thinking.",
    "id": "67041b6c8b931a084715f335",
    "added_at": "2025-09-24T18:30:00.123Z"
  }
]
```