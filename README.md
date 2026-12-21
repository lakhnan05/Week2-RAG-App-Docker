# Spotify Architecture RAG Application

A Dockerized PDF retrieval-augmented generation (RAG) application for asking questions about Spotify architecture documents. The project includes a FastAPI backend and a Streamlit frontend.

## Features

- Loads PDF documents from `documents/`
- Splits document text into chunks
- Creates embeddings with OpenAI
- Stores the vector index in `my_store`
- Retrieves relevant document chunks for a question
- Sends retrieved context to an OpenAI chat model
- Shows the answer, sources, and page references in the Streamlit UI
- Runs the backend and frontend as separate Docker Compose services

## Architecture

```text
Browser
  |
  | HTTP
  v
Streamlit frontend (port 8501)
  |
  | Docker network
  v
FastAPI backend (port 8000)
  |
  +--> PDF documents
  +--> Vector store
  +--> OpenAI APIs
```

The frontend calls the backend using `SERVER_URL`. Docker Compose sets this to `http://backend:8000`.

## Project Structure

```text
.
|-- backend/
|   |-- app.py
|   |-- Dockerfile
|   `-- requirements.txt
|-- frontend/
|   |-- app.py
|   |-- Dockerfile
|   `-- requirements.txt
|-- documents/
|   `-- spotify_web_app_architecture.pdf
|-- my_store/
|-- docker-compose.yml
`-- README.md
```

## Prerequisites

- Docker Desktop or Docker Engine
- Docker Compose
- An OpenAI API key

## Configuration

Create a `.env` file in the project root:

```dotenv
OPENAI_API_KEY=your_openai_api_key
```

Docker Compose reads this file for the backend service. Do not commit `.env` or API keys to source control.

## Run with Docker Compose

From the project root:

```powershell
docker compose up --build
```

Open:

- Frontend: http://localhost:8501
- Backend API: http://localhost:8000
- API documentation: http://localhost:8000/docs

Stop the services:

```powershell
docker compose down
```

## Build the Vector Index

Place PDF files in `documents/`, then open the Streamlit frontend and use the application's indexing action. This calls `POST /index`.

The backend:

1. Finds PDF files in `documents/`
2. Loads their text
3. Splits text into chunks
4. Generates embeddings
5. Writes the vector store to `my_store`

Re-run indexing after changing source PDFs or rebuilding the chunks.

## Backend API

### `GET /health`

Reports whether the vector store file is available.

Example response:

```json
{
  "store_ready": true
}
```

### `POST /index`

Indexes PDFs from `documents/` and creates `my_store`.

Example response:

```json
{
  "pdfs": 1,
  "chunks": 120
}
```

### `POST /ask`

Retrieves relevant PDF chunks and generates an answer.

Request body:

```json
{
  "question": "What database is used?",
  "model": "gpt-4o-mini",
  "temperature": 0.2,
  "top_k": 5
}
```

Response fields include:

- `question`
- `answer`
- `sources`
- `citations`

## Run Locally Without Docker

Backend:

```powershell
python -m pip install -r backend/requirements.txt
$env:OPENAI_API_KEY="your_openai_api_key"
python -m uvicorn backend.app:app --host 127.0.0.1 --port 8000
```

Frontend in another terminal:

```powershell
python -m pip install -r frontend/requirements.txt
$env:SERVER_URL="http://127.0.0.1:8000"
python -m streamlit run frontend/app.py
```

Open http://localhost:8501.

## Notes

- The backend currently has no CORS middleware. CORS is typically relevant when a browser-side JavaScript application calls the API directly.
- The frontend uses Python `requests`, so CORS is not the primary mechanism for its backend calls.
- `SERVER_URL=http://backend:8000` is the Docker Compose service-network address. Outside Docker Compose, use a host-accessible backend URL such as `http://127.0.0.1:8000`.
- Vector-store and PDF paths are based on the project/container layout configured in [docker-compose.yml](docker-compose.yml).

## Troubleshooting

### Backend cannot be reached

- Verify both containers are running:

  ```powershell
  docker compose ps
  ```

- Check backend logs:

  ```powershell
  docker compose logs backend
  ```

### Store not ready

Call `POST /index` or use the frontend indexing action, then retry `/ask`.

### Missing API key

Ensure `.env` contains `OPENAI_API_KEY`, then recreate the containers:

```powershell
docker compose down
docker compose up --build
```
