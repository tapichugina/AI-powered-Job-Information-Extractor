# Baseline Evaluation Results

| Experiment parameter       | Value            |
| -------------------------- | ---------------- |
| Experiment name            | `baseline_v1`    |
| Model                      | gpt-4.1-mini   |
| Prompt version             | v1               |
| Dataset version            | v1               |
| Dataset size               | 14               |
| Evaluation metrics version | v1               |
| Successful examples        | 14               |
| Failed examples            | 0                |
| Success rate               | 100%             |
| Job title accuracy         | 100%             |
| Vacancy language accuracy  | 92.86%           |
| Company accuracy           | 100%             |
| Salary accuracy            | 50%              |
| Location precision         | 96.43%           |
| Location recall            | 95.24%           |
| Location F1                | 95.71%           |
| Work mode precision        | 100%             |
| Work mode recall           | 100%             |
| Work mode F1               | 100%             |
| Employment type precision  | 100%             |
| Employment type recall     | 100%             |
| Employment type F1         | 100%             |
| Mean latency               | 2.19 s           |
| Token usage                | Not measured     |
| Cost                       | Not measured     |


## Error analysis

Baseline v1 achieved 50% salary accuracy. The predicted and expected salary
strings sometimes differed in formatting, causing exact-match errors even
when they conveyed the same salary.

- Predicted: `€66,000 - €91,000 per year (estimated for full-time)`
- Expected: `€66,000 - €91,000/year (estimated for full-time)`

For baseline v2, I replaced the single salary string with four structured
fields: `salary_min_amount`, `salary_max_amount`, `salary_currency`, and
`salary_period`. I updated the schema, prompt, and evaluation accordingly.


| Experiment parameter       | Value            |
| -------------------------- | ---------------- |
| Experiment name            | `baseline_v2`    |
| Model                      | gpt-4.1-mini     |
| Prompt version             | v2               |
| Dataset version            | v2               |
| Dataset size               | 14               |
| Evaluation metrics version | v2               |
| Successful examples        | 14               |
| Failed examples            | 0                |
| Success rate               | 100%             |
| Job title accuracy         | 100%             |
| Vacancy language accuracy  | 92.86%           |
| Company accuracy           | 100%             |
| Salary min amount accuracy | 100%             |
| Salary max amount accuracy | 100%             |
| Salary currency accuracy   | 100%             |
| Salary period accuracy     | 100%             |
| Salary accuracy            | 100%             |
| Location precision         | 96.43%           |
| Location recall            | 95.24%           |
| Location F1                | 95.71%           |
| Work mode precision        | 100%             |
| Work mode recall           | 100%             |
| Work mode F1               | 100%             |
| Employment type precision  | 100%             |
| Employment type recall     | 100%             |
| Employment type F1         | 100%             |
| Mean latency               | 2.71 s           |
| Token usage                | Not measured     |
| Cost                       | Not measured     |

Note: Mean latency increased from 2.19 s in baseline v1 to 2.71 s in baseline v2.


## Error analysis

### Vacancy language — Dräger

> Dräger  
> AI Engineer (m/w/d)  
> Lübeck, Schleswig-Holstein, Germany · Reposted 1 week ago · Over 100 people clicked apply  
> Promoted by hirer · Responses managed off LinkedIn  
> Full-time

| Field | Predicted | Expected |
| --- | --- | --- |
| `vacancy_language` | `de-en` | `en` |

The posting includes the German marker `(m/w/d)` in the job title. The surrounding text is in English, and the expected label is `en`.

### Location — telent GmbH

> AI Strategy & Implementation Manager (m/w/d)  
> telent GmbH  
> Backnang / Fellbach (bei Stuttgart) Teltow (bei Berlin)  
> Feste Anstellung  
> Vollzeit  
> Erschienen: vor 5 Tagen  
> 60.000€ - 95.000€/Jahr (geschätzt für Vollzeit)

| Field | Predicted | Expected |
| --- | --- | --- |
| `location` | `["Backnang / Fellbach (bei Stuttgart)", "Teltow (bei Berlin)"]` | `["Backnang", "Fellbach (bei Stuttgart)", "Teltow (bei Berlin)"]` |

The prediction grouped Backnang and Fellbach into a single entry. The expected list treats the slash as a separator and keeps `(bei Stuttgart)` attached to Fellbach.


## Model comparison

The [model comparison notebook](../../notebooks/03_model_comparison.ipynb) compares three models on 14 job postings using MLflow benchmark `benchmark_20261206_204116_807838`. The quality score is the unweighted mean of seven metrics covering job title, vacancy language, company, salary, location, work mode, and employment type.

| Model | Quality score | Vacancy language accuracy | Location F1 | Mean trace latency | Mean cost per extraction (USD) | Estimated cost per 10,000 (USD) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `gpt-5.4-mini` | 99.39% | 100% | 95.71% | 1.34 s | $0.001561 | $15.61 |
| `gpt-6-luna` | 98.98% | 92.86% | 100% | 1.76 s | $0.000109 | $1.09 |
| `gpt-4.1-mini` | 97.35% | 85.71% | 95.71% | 2.30 s | $0.000748 | $7.48 |

All three models completed all 14 extractions and scored 100% on job title, company, and salary accuracy, as well as work mode and employment type F1. Vacancy language and location accounted for the differences in quality scores.

`gpt-5.4-mini` had the highest quality score and the lowest mean trace latency. It correctly classified the vacancy language in all 14 postings. `gpt-6-luna` achieved perfect location F1 and had the lowest mean cost per extraction. The estimated cost for 10,000 extractions scales the observed mean cost linearly. The rankings describe this 14-posting sample.


## Research question: Does increasing reasoning effort improve extraction quality when the model itself remains unchanged?

# Reasoning effort benchmark

The December 7 benchmark (`benchmark_20261207_105734__UTC`) tested four reasoning effort settings for `gpt-6-luna`, with `gpt-4.1-mini` as a reference. All five configurations completed all 14 job postings using prompt v3. The quality score uses the same seven metrics as the model comparison above. See the [reasoning comparison notebook](../../notebooks/03_model_comparison_reasoning.ipynb).

| Model | Reasoning effort | Quality score | Vacancy language accuracy | Location F1 | Mean trace latency | Mean reasoning tokens | Mean cost per extraction (USD) |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `gpt-6-luna` | `none` | 98.98% | 92.86% | 100% | 1.55 s | 0.00 | $0.000079 |
| `gpt-6-luna` | `low` | 98.98% | 92.86% | 100% | 1.98 s | 38.50 | $0.000097 |
| `gpt-6-luna` | `medium` | 100% | 100% | 100% | 1.79 s | 50.71 | $0.000103 |
| `gpt-6-luna` | `high` | 100% | 100% | 100% | 2.00 s | 70.86 | $0.000113 |
| `gpt-4.1-mini` | `not_applicable` | 99.39% | 100% | 95.71% | 2.62 s | 0.00 | $0.000748 |

Vacancy language was the only quality metric that varied across `gpt-6-luna` settings. It was correct on 13 of 14 postings at `none` and `low`, and on all 14 at `medium` and `high`. The `medium` setting matched `high` on every quality metric while averaging about 20 fewer reasoning tokens and 0.22 s less trace latency per extraction. The `none` setting had the lowest observed cost and latency of the five configurations.

## Prompt benchmark results

Three versions of the job-information extraction prompt were evaluated on the same 14 job postings from `jobs_eval_v2.jsonl`, using `gpt-6-luna` with reasoning effort set to `none`. All three versions returned a result for every posting. The quality score is the unweighted mean of seven extraction metrics.

| Prompt version | Prompt design | Quality score | Mean input tokens | Mean output tokens | Mean latency | Estimated cost per 10,000 postings |
|---|---|---:|---:|---:|---:|---:|
| v1 | Zero-shot prompt | 92.86% | 900 | 91.14 | 2.17 s | $1.36 |
| v2 | Few-shot prompt used in previous calculations | 97.96% | 1,539 | 91.21 | 1.60 s | $0.77 |
| v3 | Detailed, LLM-generated prompt | 100.00% | 4,404 | 91.07 | 1.65 s | $1.24 |

**Version 3 achieved the highest extraction quality**, scoring 100% on all seven metrics. Version 1 scored 0.50 on work-mode F1. Version 2 raised work-mode F1 to 1.00 but misclassified the vacancy language in two of the 14 postings. Version 3 correctly extracted both fields across the sample.

**Version 2 had the lowest estimated cost and mean latency.** Version 3 used about 2.9 times as many input tokens as v2, while all three versions averaged about 91 output tokens per posting. These results reflect performance on the 14 postings in the benchmark.

