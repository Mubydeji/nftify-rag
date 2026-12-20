"""The answer key must agree with the pages it points to."""
import json

import pytest

from nftify.core import load_jsonl
from nftify_eval.runner import DATA_PATH, QUESTIONS_PATH, load_questions
from nftify_eval.scoring import normalise


@pytest.fixture(scope="module")
def pages():
    return {r["url"].rstrip("/"): normalise(r["text"]) for r in load_jsonl(DATA_PATH)}


@pytest.fixture(scope="module")
def questions():
    return load_questions(QUESTIONS_PATH)


def test_shape(questions):
    assert len(questions) == 30
    assert len({q["id"] for q in questions}) == 30
    assert sum(q["type"] == "answerable" for q in questions) == 22
    assert sum(q["type"] == "unanswerable" for q in questions) == 8


def test_gold_pages_exist(questions, pages):
    for q in questions:
        for url in q["gold_urls"]:
            assert url.rstrip("/") in pages, f"{q['id']}: {url} is not in the data"


def test_every_required_fact_is_on_a_gold_page(questions, pages):
    for q in questions:
        if q["type"] != "answerable":
            continue
        assert q["gold_urls"] and q["must_include"], q["id"]
        text = " ".join(pages[u.rstrip("/")] for u in q["gold_urls"])
        for group in q["must_include"]:
            assert any(normalise(alt) in text for alt in group), f"{q['id']}: none of {group} on the gold pages"


def test_unanswerable_terms_are_not_in_the_pages(questions, pages):
    alltext = " ".join(pages.values())
    for q in questions:
        if q["type"] == "unanswerable":
            assert q["absent_terms"], q["id"]
            for term in q["absent_terms"]:
                assert normalise(term) not in alltext, f"{q['id']}: '{term}' appears in the pages"


def test_questions_file_is_valid_json_with_required_keys():
    for q in json.loads(QUESTIONS_PATH.read_text(encoding="utf-8")):
        assert {"id", "type", "kind", "question", "gold_urls", "must_include"} <= set(q)
