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

The extraction response contains all ten fields. Source information that is absent is represented by `null` for nullable scalar fields and `[]` for list fields.

| Field | Type | Description |
| --- | --- | --- |
| `job_title` | String or null | Full original job title, including qualifiers such as `(m/w/d)` |
| `vacancy_language` | String | `de` for German, `en` for English, or `de-en` if neither language dominates |
| `company` | String or null | Explicitly stated employer name |
| `location` | Array of strings | Job locations in source order |
| `work_mode` | Array of strings | Explicitly stated work arrangements, such as remote, hybrid, or on-site |
| `employment_type` | Array of strings | Explicitly stated employment types |
| `salary_min_amount` | Number or null | Lower bound of the stated salary |
| `salary_max_amount` | Number or null | Upper bound of the stated salary |
| `salary_currency` | String or null | Stated currency as an ISO 4217 code, such as `EUR` |
| `salary_period` | String or null | Stated pay period, one of `year`, `month`, `hour`, `week`, or `day` |

### Extraction rules

The [v2 extraction prompt](prompts/prompts_v2.py) uses only the supplied advertisement and returns a single JSON object with the fields above. It copies the full original title and uses `de-en` for bilingual postings with no clear primary language.

- **Locations.** List distinct locations in source order. Keep a region, country, or qualifier with its associated city. For example, `Bochum, North Rhine-Westphalia, Germany` stays one entry, while `Dresden, Leipzig` becomes `["Dresden", "Leipzig"]`. `Heidelberg / Mannheim (bei Ludwigshafen)` becomes `["Heidelberg", "Mannheim (bei Ludwigshafen)"]`.
- **Work mode.** Include every supported arrangement from `remote`, `hybrid`, and `on-site`. `Homeoffice möglich` yields `["on-site", "hybrid"]`, and `100% Homeoffice` yields `["remote"]`. Explicit `hybrid` yields `["hybrid"]`, and `vor Ort` yields `["on-site"]`.
- **Employment type.** Map `Vollzeit` or `full-time` to `full-time` and `Teilzeit` or `part-time` to `part-time`. If both are listed, return `["full-time", "part-time"]`. Labels such as `Minijob`, `Werkstudent`, and `Praktikum` yield `[]` unless the posting also states full-time or part-time.
- **Salary amounts.** Return JSON numbers using the posting's German or English number conventions. Both `66.000` and `66,000` represent `66000` in the respective conventions. A fixed salary fills both amount fields. `Up to` or `bis zu` fills only the maximum, and `starting from` or `ab` fills only the minimum.
- **Salary currency and period.** Use an ISO 4217 code for the stated currency. An absent or ambiguous currency is `null`. Map the stated pay period to its corresponding value, such as `pro Jahr` to `year` and `Stundenlohn` to `hour`, without converting the amount. An unstated period is `null`. If no salary is stated, all four salary fields are `null`.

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
    "text": "Data Engineer (m/w/d) gesucht. Arbeitsorte: Dresden, Leipzig. Vollzeit. Homeoffice möglich. Gehalt: bis zu 66.000 EUR pro Jahr."
}
```

Example response:

```json
{
    "job_title": "Data Engineer (m/w/d)",
    "vacancy_language": "de",
    "company": null,
    "location": ["Dresden", "Leipzig"],
    "work_mode": ["on-site", "hybrid"],
    "employment_type": ["full-time"],
    "salary_min_amount": null,
    "salary_max_amount": 66000,
    "salary_currency": "EUR",
    "salary_period": "year"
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

- **Exact match:** Used for `vacancy_language` and each salary field. Overall salary accuracy requires all four salary fields to match.
- **Normalized match:** Used for `job_title` and `company`. Values are compared after whitespace normalization to avoid penalizing insignificant formatting differences.
- **Set-based metrics (Precision, Recall, F1):** Used for `location`, `work_mode`, and `employment_type`. These metrics measure extraction correctness and completeness, allow partial matches, and ignore element order.
- **Success rate:** Measures the proportion of successfully extracted and evaluated examples.
- **Mean latency:** Measures the average processing time per example.

See the [experiments report](evaluation/results/experiments_report.md) for baseline results, error analysis, model comparisons, and the reasoning-effort benchmark.