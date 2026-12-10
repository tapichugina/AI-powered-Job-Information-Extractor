from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from openai import APIConnectionError, APITimeoutError, APIError
from pydantic import ValidationError

from app.config import get_settings
from app.schemas import JobRequest, Job_Information
from app.llm_extractor import extract_job_information


import logging


# Configuration
settings = get_settings()

# logger
log_path = Path(__file__).resolve().parent.parent / "app.log"
file_handler = logging.FileHandler(log_path, encoding="utf-8")
file_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)
logger.addHandler(file_handler)



# Initialize FastAPI
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="Extract structured information from job advertisements.",
    debug=settings.debug
)

@app.exception_handler(RequestValidationError)
async def log_validation_error(request: JobRequest, exc: RequestValidationError):
    errors = [
        {"loc": error["loc"], "type": error["type"], "msg": error["msg"]}
        for error in exc.errors()
    ]
    logger.warning(
        "%s %s returned 422: %s",
        request.method,
        request.url.path,
        errors,
    )
    return await request_validation_exception_handler(request, exc)

@app.get("/")
def home():
    return {
        "message": "Welcome to the Job Information Extractor",
        "version": settings.app_version
    }


@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.post("/extract", response_model=Job_Information)
def extract_job(request: JobRequest):

    logger.info("Initial Job request received")

    try:
        result = extract_job_information(request.text)

        if result is None:
            logger.warning("LLM returned no structured output")

            raise HTTPException(
                status_code=502,
                detail="LLM did not return structured output."
            )
    
    
        return Job_Information.model_validate(result)

    except APITimeoutError:
        raise HTTPException(
            status_code=504,
            detail="LLM request timed out."
        )

    except APIConnectionError:
        raise HTTPException(
            status_code=503,
            detail="LLM service is unavailable."
        )

    except APIError:
        logger.exception("LLM API error")
        raise HTTPException(
            status_code=502,
            detail="LLM service returned an error."
        )

    except ValidationError:
        logger.exception("Invalid extraction result")
        raise HTTPException(
            status_code=502,
            detail="Invalid structured output from LLM."
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Unexpected extraction error")
        raise HTTPException(
            status_code=500,
            detail="Internal server error."
        )

