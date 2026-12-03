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


Error analysis
Company logo for, Dräger.

Dräger

AI Engineer (m/w/d) 

Lübeck, Schleswig-Holstein, Germany · Reposted 1 week ago · Over 100 people clicked apply

Promoted by hirer · Responses managed off LinkedIn
Full-time
predicted_vacancy_language=de-en
expected_satary vacancy_language= en