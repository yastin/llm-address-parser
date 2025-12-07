# LLM Address Parser

A service for parsing addresses from arbitrary text using a local Large Language Model (LLM) via Ollama.

## Description

The project consists of two containers:
- **Backend**: A FastAPI application that accepts text and sends it to the LLM.
- **Ollama**: A service for running the LLM (uses the `tinydolphin` model).

## Requirements

- Docker
- Docker Compose

## Setup

1. Start the project using Docker Compose:

```bash
docker compose up -d --build
```

2. **Mandatory**: Pull the `tinydolphin` model into the Ollama container. Run the following command:

```bash
docker compose exec ollama ollama pull tinydolphin
```

> Without running this command, the service will return an error because the model will not be found.

## Usage

The service is available at: `http://localhost:8000`

### API Endpoint

- **URL**: `/parse`
- **Method**: `POST`
- **Body**: JSON object with a `text` field

### cURL Example

```bash
curl -X POST "http://localhost:8000/parse" \
     -H "Content-Type: application/json" \
     -d '{"text": "вул. Хрещатик, 22, Київ, Україна, 01001"}'
```

### Response Example

```json
{
  "street": "вул. Хрещатик, 22",
  "city": "Київ",
  "country": "Україна",
  "postal": "01001"
}
```
