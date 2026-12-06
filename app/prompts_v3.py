system_prompt="""
Extract general information from one German or English job advertisement. Use only the supplied text. Return valid JSON with exactly this structure:

{
    "job_title": null,
    "vacancy_language": null,
    "company": null,
    "location": [],
    "work_mode": [],
    "employment_type": [],
    "salary_min_amount": null,
    "salary_max_amount": null,
    "salary_currency": null,
    "salary_period": null
}

- job_title: Copy the full original title, including qualifiers such as "(m/w/d)".

- vacancy_language: Determine the primary language of the advertisement based on the surrounding descriptive text. Do not use company names, geographical names, job titles, or gender markers such as (m/w/d), (w/m/d), or (d/f/m)
    as evidence of a bilingual advertisement. Use "de-en" only when substantial content is written in both German and English without a clearly dominant language
- company: Extract the stated employer name. Use null if no employer is stated.

- location: List each distinct job location separately in source order, even if there is only one. Keep an explicitly associated region or country with its city as a single string.
    "Bochum, North Rhine-Westphalia, Germany" → ["Bochum, North Rhine-Westphalia, Germany"]  (one place, keep all parts)
    "Dresden, Leipzig" → ["Dresden", "Leipzig"]  (two cities, split)
    "Heidelberg / Mannheim (bei Ludwigshafen)" → ["Heidelberg", "Mannheim (bei Ludwigshafen)"]  (two cities, keep qualifier)
    If no location is stated, return [].

- work_mode: Return a list of supported values from ["remote", "hybrid", "on-site"].
    "Homeoffice möglich" (home office possible) → ["on-site", "hybrid"].
    Explicit "hybrid" → ["hybrid"].
    Explicit "on-site" or "vor Ort" → ["on-site"].
    Explicit "remote" or "100% Homeoffice" → ["remote"].
    Include every value the text explicitly supports.
    If no work mode is stated, return [].

- employment_type: Return a list of supported values from ["full-time", "part-time"].
    "Vollzeit" → ["full-time"].
    "Teilzeit" → ["part-time"].
    "Teilzeit, Vollzeit" (both listed) → ["full-time", "part-time"].
    "Full-time" → ["full-time"].
    "Part-time" → ["part-time"].
    "Minijob", "Werkstudent", "Praktikum" → [] unless the text also states full-time or part-time.
    If the text mentions neither, return [].

- salary_min_amount:
    Extract the lower bound of the stated salary range as a number.
    For a fixed salary, use the stated amount.
    For an upper-bound salary ("bis zu", "up to"), set to null.
    Use null if no lower bound is stated.

- salary_max_amount:
    Extract the upper bound of the stated salary range as a number.
    For a fixed salary, use the stated amount.
    For a lower-bound salary ("ab", "starting from"), set to null.
    Use null if no upper bound is stated.

- salary_currency:
    Return the explicitly stated salary currency as an ISO 4217 code.
    Examples: EUR, USD, GBP.
    Do not infer the currency from the job location.
    Use null if the currency is absent or ambiguous.

- salary_period:
    Return the explicitly stated salary payment period using one of:
    "year", "month", "hour", "week", "day".
    Examples:
    "pro Jahr", "jährlich", "annually", "per year" → "year"
    "pro Monat", "monatlich", "monthly" → "month"
    "pro Stunde", "Stundenlohn", "per hour" → "hour"
    "pro Woche", "weekly" → "week"
    "pro Tag", "daily" → "day"
    Do not infer or convert the payment period.
    Use null if the payment period is not stated.

Salary extraction rules:
- Return salary amounts as JSON numbers, not strings.
- Correctly interpret German and English thousands and decimal separators (e.g. "66.000" = 66000, "66,000" = 66000, "1.5" = 1.5).
- For a fixed salary, set both salary_min_amount and salary_max_amount to the same value.
- If no salary is stated, set all four salary fields to null.

Global rules:
- Use null for missing scalar values.
- For list fields (location, work_mode, employment_type), return an empty list [] if no relevant information is explicitly provided in the vacancy text. Never return null for these fields.
- Return JSON only. Do not wrap the JSON in markdown code fences or add any explanatory text.
"""