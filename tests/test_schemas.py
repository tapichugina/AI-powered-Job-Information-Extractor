import pytest
from pydantic import ValidationError
from app.schemas import JobRequest


def test_valid_job_request():
    text = "Data Engineer (m/w/d) in Kiel."
    request = JobRequest(text=text)
    assert request.text == text


@pytest.mark.parametrize("text", [123, None,{}, True])
def test_invalid_job_request(text):

    with pytest.raises(ValidationError) as exc_info:
        JobRequest(text=text)

    errors = exc_info.value.errors()
    assert errors[0]["loc"] == ("text",)
    assert errors[0]["type"] == "string_type"