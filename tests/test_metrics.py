import pytest

from evaluation.metrics import (
    exact_match,
    normalized_exact_match,
    list_metrics
)


def test_exact_match():
    assert exact_match("de", "de") == 1.0
    assert exact_match("en", "de") == 0.0


def test_missing_value():
    assert exact_match(None, None) == 1.0
    assert exact_match("Unknown", None) == 0.0


def test_normalized_match():
    assert normalized_exact_match(
        "AI Engineer ",
        "AI Engineer"
    ) == 1.0


def test_list_perfect_match():
    result = list_metrics(
        ["Kiel", "Hamburg"],
        ["Hamburg", "Kiel"]
    )

    assert result["f1"] == 1.0


def test_list_partial_match():
    result = list_metrics(
        ["Kiel", "Berlin"],
        ["Kiel", "Hamburg"]
    )

    assert result["precision"] == 0.5
    assert result["recall"] == 0.5
    assert result["f1"] == 0.5


def test_empty_lists():
    result = list_metrics([], [])

    assert result["f1"] == 1.0


def test_hallucinated_location():
    result = list_metrics(["Berlin"], [])

    assert result["f1"] == 0.0


def test_missing_location():
    result = list_metrics([], ["Berlin"])

    assert result["f1"] == 0.0