import pytest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_missing_text_field():
    response = client.post("/extract", json={})

    assert response.status_code == 422


@pytest.mark.parametrize(
    "invalid_text",
    [123, None, [], {}, True]
)
def test_invalid_text_type(invalid_text):
    response = client.post(
        "/extract",
        json={"text": invalid_text}
    )

    assert response.status_code == 422


def test_successful_extraction():
    job_text = "We are looking for a Data Engineer in Kiel."

    mock_result = {
        "job_title": "Data Engineer",
        "vacancy_language": "en",
        "company": None,
        "location": ["Kiel"],
        "work_mode": [],
        "employment_type": [],
        "salary_min_amount": 85000,
        "salary_max_amount": 85000,
        "salary_currency": "EUR",
        "salary_period": "year",
        }
    with patch(
        "app.main.extract_job_information",
        return_value=mock_result
    ) as mock_extract:

        response = client.post(
            "/extract",
            json={"text": job_text}
        )

        assert response.status_code == 200
        assert response.json() == mock_result

        mock_extract.assert_called_once_with(job_text)


def test_unsuccessful_extraction():
    job_text = "We are looking for a Data Engineer in Kiel."

    mock_result = None

    with patch(
        "app.main.extract_job_information",
        return_value=mock_result
    ) as mock_extract:

        response = client.post(
            "/extract",
            json={"text": job_text}
        )

        assert response.status_code == 502

        assert response.json() == {
            "detail": "LLM did not return structured output."
        }

        mock_extract.assert_called_once_with(job_text)