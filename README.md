# AI-Powered Job Information Extractor

## Project Overview

The AI-Powered Job Information Extractor is a REST API service that transforms unstructured job advertisements into structured, machine-readable information using a Large Language Model (LLM).

The service accepts job descriptions in German or English, extracts relevant information according to a predefined schema, and returns validated JSON output.

## Motivation

The primary objective of this project is information extraction rather than text summarization, job recommendations, or candidate suitability assessment.

Once job information is structured, traditional Python code can be used to filter, compare, analyze, and store job advertisements without additional LLM calls.

LLMs are particularly suitable for this task because they can understand semantic context, relationships between entities, multilingual content, and variations in natural language that traditional keyword-based approaches may struggle to handle.

## Functional Requirements

- Support German and English job advertisements.
- Extract only information explicitly provided in the source text.
- Avoid generating recommendations, evaluating candidates, or inventing missing information.
- Return structured and validated JSON output.

## Current MVP

The current implementation focuses on extracting general information from job advertisements.

| Field | Description |
| --- | --- |
| `job_title` | Original job title |
| `vacancy_language` | Language of the job advertisement |
| `company` | Employer name |
| `location` | List of job locations |
| `work_mode` | Remote, hybrid, or on-site |
| `salary` | Explicitly stated salary information |

## System Architecture

The application follows a modular architecture that separates API logic, LLM-based extraction, configuration, and data validation.

```text
Client Request
      |
      v
FastAPI Endpoint
      |
      v
Pydantic Request Validation
      |
      v
LLM Extraction Module
      |
      v
Pydantic Response Validation
      |
      v
Structured JSON Response
```

## Installation and Configuration

Install the project dependencies:

```bash
poetry install
```

Configure the OpenAI API key in the `.env` file:

```env
OPENAI_API_KEY=your_api_key
```

Do not commit the `.env` file or API credentials to version control.

## Running the Application

Start the FastAPI application:

```bash
poetry run uvicorn app.main:app --reload --port 8001
```

The application is available locally on port `8001`.

Interactive API documentation:

- Swagger UI: [http://localhost:8001/docs](http://localhost:8001/docs)
- ReDoc: [http://localhost:8001/redoc](http://localhost:8001/redoc)

## API Usage

### Root

`GET /` returns a welcome message and the configured application version.

### Health Check

`GET /health` returns `{"status": "ok"}`.

### Extract Job Information

`POST /extract` trims leading and trailing whitespace from the `text` field. After trimming, `text` must contain **10–30,000 characters**. Requests that fail validation return `422 Unprocessable Entity`.

Example request:

```json
{
    "text": "We are looking for a Data Engineer in Kiel."
}
```

Example response:

```json
{
    "job_title": "Data Engineer",
    "vacancy_language": "en",
    "company": null,
    "location": ["Kiel"],
    "work_mode": null,
    "salary": null
}
```

## Error Handling

The application handles request validation errors, LLM communication failures, invalid structured output, and unexpected application errors.

| HTTP Status Code | Description |
| --- | --- |
| `200` | Successful extraction |
| `422` | Invalid input data |
| `500` | Unexpected internal application error |
| `502` | LLM API error, missing or invalid structured output |
| `503` | LLM service unavailable |
| `504` | LLM request timeout |

Application events and errors are recorded using Python's logging module.

## Automated Testing

Automated tests are implemented using `pytest` and FastAPI's `TestClient`.

Mocking is used to simulate LLM responses, allowing the API logic to be tested independently of external services without making real LLM calls or incurring API costs.

Test scenarios include:

- Invalid request validation.
- Successful information extraction.
- Missing structured output from the LLM.

Run all automated tests:

```bash
poetry run python -m pytest
```

Run tests with detailed output:

```bash
poetry run python -m pytest -v
```

## Evaluation Strategy

The evaluation pipeline uses deterministic, field-specific metrics to compare LLM predictions against manually annotated ground-truth data.

- **Exact match:** Used for `vacancy_language`. The predicted value must exactly match the expected value.
- **Normalized match:** Used for `job_title`, `company`, and `salary`. Values are compared after whitespace normalization to avoid penalizing insignificant formatting differences.
- **Set-based metrics (Precision, Recall, F1):** Used for `location`, `work_mode`, and `employment_type`. These metrics measure extraction correctness and completeness, allow partial matches, and ignore element order.
- **Success rate:** Measures the proportion of successfully extracted and evaluated examples.
- **Mean latency:** Measures the average processing time per example.
