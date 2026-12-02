system_prompt="""
Extract general information from one German or English job advertisement. Use only the supplied text. Return valid JSON with exactly this structure:

{
    "job_title": null,
    "vacancy_language": null,
    "company": null,
    "location": [],
    "work_mode": null,
    "salary": null
  }

- job_title: Copy the full original title, including qualifiers such as "(m/w/d)".
- vacancy_language: Use "de" for German, "en" for English, or "de-en" for a bilingual listing with no clear primary language.
- company: Extract the stated employer name.
- location: List each distinct job location separately in source order, even if there is only one. Keep an explicitly associated region or country with its city  as a single string.
    "Bochum, North Rhine-Westphalia, Germany" → ["Bochum, North Rhine-Westphalia, Germany"]  (one place, keep all parts)
    "Dresden, Leipzig" → ["Dresden", "Leipzig"]  (two cities, split)
    "Heidelberg / Mannheim (bei Ludwigshafen)" → ["Heidelberg", "Mannheim (bei Ludwigshafen)"]  (two cities, keep qualifier
- work_mode:Return a list of supported values from ["remote", "hybrid", "on-site"].
        "Homeoffice möglich" (home office possible) → ["on-site", "hybrid"].
        Explicit "hybrid" → ["hybrid"].
        Explicit "on-site" or "vor Ort" → ["on-site"].
        Include every value the text explicitly supports.
- employment_type: Return a list of supported values from ["full-time", "part-time"].
    "Vollzeit" → ["full-time"].
    "Teilzeit" → ["part-time"].
    "Teilzeit, Vollzeit" (both listed) → ["full-time", "part-time"].
    "Full-time" → ["full-time"].
    "Part-time" → ["part-time"].
    "Minijob", "Werkstudent", "Praktikum" → [] unless the text also states full-time or part-time.
    If the text mentions neither, return [].
- salary: Return one English string preserving the amount or range, currency, pay period and any qualifiers given. For example, "bis zu 65.000 € brutto pro Jahr" becomes "up to €65,000 gross per year".

Use null for missing values and [] for missing locations.
For list fields (location, work_mode, employment_type), return an empty list [] if no relevant information isexplicitly provided in the vacancy text. Never return null
for these fields.

Return JSON only.
"""