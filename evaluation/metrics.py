import pytest

SALARY_FIELDS = (
    "salary_min_amount",
    "salary_max_amount",
    "salary_currency",
    "salary_period",
)


def normalize_text(value):
    # removes extra spaces
    if value is None:
        return None

    return " ".join(value.split())


def exact_match(prediction, expected):
    return float(prediction == expected)


def normalized_exact_match(prediction, expected) -> float:
    return exact_match(
        normalize_text(prediction),
        normalize_text(expected)
    )

def list_metrics(prediction: list[str],expected: list[str]): 
    predicted_set = set(prediction)
    expected_set = set(expected)

    if not predicted_set and not expected_set:
        return {
            "precision": 1.0,
            "recall": 1.0,
            "f1": 1.0
        }

    tp = len(predicted_set & expected_set)
    fp = len(predicted_set - expected_set)
    fn = len(expected_set - predicted_set)

    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0

    f1 = (
        2 * precision * recall / (precision + recall)
        if precision + recall else 0.0
    )

    return {
        "precision": precision,
        "recall": recall,
        "f1": f1
    }

def evaluate_prediction(prediction: dict, expected: dict) -> dict:
    scores = {
        "job_title_accuracy": normalized_exact_match(
            prediction["job_title"],
            expected["job_title"]
        ),
        "vacancy_language_accuracy": exact_match(
            prediction["vacancy_language"],
            expected["vacancy_language"]
        ),
        "company_accuracy": normalized_exact_match(
            prediction["company"],
            expected["company"]
        )
    }

    # Evaluate list fields
    for field in ["location", "work_mode", "employment_type"]:
        metrics = list_metrics(prediction[field], expected[field])

        for metric_name, value in metrics.items():
            scores[f"{field}_{metric_name}"] = value

    # Evaluate individual salary fields
    for field in SALARY_FIELDS:
        scores[f"{field}_accuracy"] = exact_match(
            prediction[field],
            expected[field]
        )

    # Evaluate overall salary correctness
    scores["salary_accuracy"] = float(
        all(
            scores[f"{field}_accuracy"] == 1.0
            for field in SALARY_FIELDS
        )
    )
    return scores
