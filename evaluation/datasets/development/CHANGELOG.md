# Dataset Changelog

All notable changes to the Job Information Extraction dataset are documented in this file.

Dataset versions follow the `MAJOR.MINOR.PATCH` convention:

- **MAJOR:** Breaking changes to the annotation schema.
- **MINOR:** Addition or removal of examples, or changes to dataset splits.
- **PATCH:** Annotation corrections without schema changes.


## [2.0.0] - 2026-12

### Changed

- Replaced the unstructured `salary` field with four structured fields:
  - `salary_min_amount`
  - `salary_max_amount`
  - `salary_currency`
  - `salary_period`
- Updated ground-truth salary annotations to match the new schema.

### Dataset summary

| Parameter          | Value  |
| ------------------ | ------ |
| Number of examples | 14     |
| Schema version     | 2.0.0  |
| Annotation method  | Manual |
| Format             | JSONL  |


## [1.0.0] - 2026-12

### Added

- Initial dataset containing 14 manually annotated job postings.
- Ground-truth annotations for:
  - `job_title`
  - `vacancy_language`
  - `company`
  - `location`
  - `work_mode`
  - `employment_type`
  - `salary`

### Dataset summary

| Parameter          | Value  |
| ------------------ | ------ |
| Number of examples | 14     |
| Schema version     | 1.0.0  |
| Annotation method  | Manual |
| Format             | JSONL  |

### Known limitations

- Small dataset size.
- Limited diversity of vacancy formats.
- No independent holdout set.
- Unstructured salary representation.