# AI-powered-Job-Information-Extractor

## Job Extractor — Project Overview
A Job Extractor is an AI-powered service that transforms unstructured job advertisements into structured, machine-readable information.

1. Motivation
The main purpose is to extract specific information from the job descrption and organize it according to a predefined schema, not to summarize a vacancy or assess whether a candidate is suitable.

Once information is structured, traditional Python code can process, filter, compare and analyze job advertisements without additional LLM calls.

LLM is used here because it can understands context, relationships and multilingual text and works better than keywords matching.


2. Requirenments
    * It supports both German and English job descriptions. 
    * The LLM only extracts information without making recommendations, evaluating candidates or inventing missing information.

Extracted Fields
General information:
    job_title
    post_date
    company
    industry
    location
    work_mode (remote, hybrid, on-site)) 
    employment_type

Requirenments:
    required_skills
    preferred_skills
    minimum_experience
    education
    languages

Responsibilities:
Compensation:
    sallary
    currency
    benefits

Contact
    Link
    Person 

Run FAST API
poetry run uvicorn app.main:app --reload --port 8001

Run Tests
poetry run python -m pytest