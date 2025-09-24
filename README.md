
# Quotes Scraper API

This project is a FastAPI-based service that scrapes data from `https://quotes.toscrape.com/`, saves it to a MongoDB database, and provides a REST API to access the quotes. The scraping process is handled asynchronously using Celery with Redis as a message broker.

The entire application is containerized using Docker and orchestrated with Docker Compose.

## Features

*   **Asynchronous API**: Built with FastAPI for high performance.
*   **Background Task Processing**: Uses Celery and Redis to handle web scraping in the background without blocking the API.
*   **MongoDB Storage**: Stores quotes in a NoSQL database, with each quote as a separate document.
*   **Duplicate Prevention**: A hashing mechanism ensures that the same quote is not saved more than once.
*   **RESTful Endpoints**: Provides endpoints to trigger the scraping task and to retrieve quotes with filtering options.
*   **Containerized**: Fully containerized with Docker and Docker Compose for easy setup and deployment.
*   **Clean Architecture**: Follows SOLID principles with a layered architecture (API -> Service -> Repository) for maintainability and testability.

## Tech Stack

*   **Backend**: FastAPI
*   **Database**: MongoDB
*   **Task Queue**: Celery
*   **Message Broker**: Redis
*   **Scraping**: HTTChocolatey, BeautifulSoup
*   **Containerization**: Docker, Docker Compose
*   **Async Driver**: Motor

---

## Getting Started

### Prerequisites

*   Docker
*   Docker Compose

### Setup

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/fluffy-dev/TestWork20.git
    cd TestWork20
    ```

2.  **Create an environment file:**
    Create a file named `.env` in the project root. Copy the contents below and save the file. This file provides the configuration for all services.

    ```ini
    # .env
    MONGO_URL=mongodb://root:example@mongodb:27017/quotes_db?authSource=admin
    REDIS_URL=redis://redis:6379/0
    ```

### Running the Application

1.  **Build and run the services:**
    From the project root directory, run the following command:

    ```bash
    docker-compose up --build
    ```

    This command will:
    *   Build the Docker image for the FastAPI application and Celery worker.
    *   Start containers for the API, worker, MongoDB, and Redis.
    *   Wait for the database to be healthy before starting the API and worker.
    *   Mount the local `src` directory into the containers, enabling hot-reloading for the API.

2.  **Access the API:**
    The API will be available at `http://localhost:8000`.
    You can access the interactive Swagger documentation at `http://localhost:8000/docs`.

---

## How to Use

1.  **Start the Scraping Task:**
    Send a `POST` request to the `/api/v1/parse-quotes-task` endpoint. You can do this easily from the `/docs` page.

    *   **Endpoint**: `POST /api/v1/parse-quotes-task`
    *   **Description**: This will trigger a background task to scrape `quotes.toscrape.com`. The API will immediately respond with a `202 Accepted` status and a JSON object containing the `task_id`.
    *   **Response**: `{"task_id": "some-celery-task-id"}`

    You can monitor the logs of the Celery worker to see the scraping progress:
    ```bash
    docker logs -f celery_quotes_worker
    ```

2.  **Retrieve Quotes:**
    Send a `GET` request to the `/api/v1/quotes` endpoint.

    *   **Endpoint**: `GET /api/v1/quotes`
    *   **Description**: Retrieves all quotes from the database.
    *   **Filtering**: You can filter the results using the `author` and `tag` query parameters (e.g., `GET /api/v1/quotes?author=Albert%20Einstein&tag=life`). The search is case-insensitive.
    *   **Response**: A JSON array of quote objects. If no quotes are found, it returns an empty array `[]`.

### Stopping the Application

To stop and remove all the running containers, press `Ctrl+C` in the terminal where `docker-compose` is running, then execute:

```bash
docker-compose down
```

To remove the database volume and all stored data, add the `-v` flag:
```bash
docker-compose down -v
```