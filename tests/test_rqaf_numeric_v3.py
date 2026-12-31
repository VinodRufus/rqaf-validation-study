"""Tests for the version 3 numeric rule and the version 3 injector check."""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src", "rqaf"))
import validators as V  # noqa: E402
import inject_errors as I  # noqa: E402

SRC = [
    {"measure_id": "SEP-B1", "name": "Sepsis bundle compliance within 3 hours",
     "unit": "percent", "period": "2026-Q1", "numerator": 115, "denominator": 535,
     "exclusions": 41, "rate": 23.28, "event_dates": ["2026-02-14", "2026-04-08"]},
    {"measure_id": "CLABSI-01", "name": "Central line-associated bloodstream infection rate",
     "unit": "per 1,000 line-days", "period": "2026-Q2", "numerator": 107,
     "denominator": 1242, "exclusions": 66, "rate": 90.99, "event_dates": ["2026-01-11"]},
]


def st(text):
    return V.numeric_state(text, SRC)[0]


def test_labels_are_not_measurements():
    assert st("For measure SEP-B1 the reporting period is 2026-Q1.") == "Ambiguous"
    assert st("The event dates are 2026-02-14 and 2026-04-08.") == "Ambiguous"
    assert st("SEP-B1 has a numerator of 115 and a denominator of 535 for 2026-Q1.") == "Supported"
    assert st("The CLABSI-01 rate is 90.99 per 1,000 line-days with a denominator of 1,242.") == "Supported"
    assert st("Compliance with the sepsis bundle within 3 hours was recorded for 2026.") == "Supported"
    assert st("Related studies are listed in the references [F21, F57].") == "Ambiguous"


def test_wrong_values_are_still_contradictions():
    assert st("SEP-B1 has a numerator of 119.") == "Contradicted"
    assert st("The reported rate is 23.82 percent.") == "Contradicted"
    assert st("The denominator was 1,243.") == "Contradicted"


def test_value_from_another_measure_is_a_contradiction_when_measure_is_named():
    assert st("SEP-B1 has a numerator of 66.") == "Contradicted"
    assert st("The numerator is 66.") == "Supported"   # no measure named: known limit


def test_check_numeric_claims_uses_the_rule():
    claims = [{"id": "c1", "type": "numeric", "text": "The reporting period is 2026-Q1."},
              {"id": "c2", "type": "numeric", "text": "SEP-B1 has a numerator of 119."},
              {"id": "c3", "type": "narrative", "text": "The numerator is 999."}]
    assert V.check_numeric_claims(claims, SRC) == {"c1": "Ambiguous", "c2": "Contradicted"}


def test_gold_drops_a_contradiction_that_is_no_longer_in_the_text():
    rep = {"text": "Intro. The numerator is 115 with exclusions of 41. End.",
           "source": SRC, "references": []}

    class Fixed(random.Random):
        def randint(self, a, b):
            return 4 if (a, b) == (2, 9) else 2
        def sample(self, pop, k):
            return ["contradicted_claim", "omitted_required_fact"]

    text, inj = I.inject(rep, Fixed(0), ["contradicted_claim", "omitted_required_fact"])
    assert "119" not in text
    assert [i["type"] for i in inj] == ["omitted_required_fact"]
