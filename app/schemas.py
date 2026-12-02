from typing import Literal
from pydantic import BaseModel, Field,ValidationError,ConfigDict 

class JobRequest(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True
    )

    text: str = Field(
        min_length=10,
        max_length=30000,
        description="Original job advertisement"
    )


class Job_Information(BaseModel):
    model_config = ConfigDict(extra="forbid")

    """General information extracted from one advertisement."""
    job_title: str | None = Field(
        description="Full original job title, including qualifiers such as (m/w/d)."
    )
    vacancy_language: Literal["de", "en", "de-en"] = Field(
        description="Primary language of the ad. Use de-en if neither language dominates."
    )
    company: str | None = Field(
        description="Explicitly stated employer name. Use null if absent."
    )
    location: list[str] = Field(
        description="Job locations in source order. Use an empty list if absent."
    )
    work_mode: list[str]= Field(
        description="Explicitly supported work arrangement .Use an empty list if absent."
    )
    employment_type:list[str]= Field(
        description="Explicitly supported employment type.Use an empty list if absent."
        )
    
    salary: str | None = Field(
        description=(
            "Salary in English, preserving the stated amount or range, currency, "
            "pay period, and qualifiers such as 'gross' or 'up to'. Use null if absent."
        )
    )


def validate_job_information(input_data):
    try:
        user_input = Job_Information(**input_data)
        print(f"Valid user input created:")
        print(f"{user_input.model_dump_json(indent=2)}")
        return user_input
    except ValidationError as e:
        for error in e.errors():
            print(f"Field: {error['loc']}")
            print(f"Error: {error['msg']}")
            print(f"Input: {error['input']}")