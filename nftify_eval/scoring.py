"""Scoring rules. They are fixed before any run. See RUBRIC.md.

Answerable questions
  correct          every required fact appears in the answer
  wrong            the model answered but a required fact is missing
  wrongly_refused  the model said the context is not enough
Questions the pages cannot answer
  correctly_refused  the model said the context is not enough
  unsupported_answer the model gave an answer anyway (a possible invented fact)
Retrieval is scored on its own: did the gold page appear among the retrieved chunks?
"""
import re

ABSTAIN_PHRASES = [
    "not enough",
    "does not contain",
    "do not contain",
    "doesn't contain",
    "does not provide",
    "doesn't provide",
    "does not mention",
    "doesn't mention",
    "not mentioned",
    "not provided",
    "not specified",
    "not stated",
    "no information",
    "cannot find",
    "can't find",
    "could not find",
    "unable to find",
    "not available in",
    "not included",
    "does not specify",
    "doesn't specify",
    "does not state",
    "no mention",
    "do not mention",
    "do not provide",
    "do not specify",
    "do not state",
    "do not include",
    "do not say",
    "does not say",
    "doesn't say",
]


def normalise(text):
    """Lower case, drop punctuation that varies (commas, full stops, quotes), collapse spaces."""
    text = str(text).lower().replace("\u2019", "'")
    text = re.sub(r"[,.'\"\u201c\u201d:;()$]", "", text)
    text = text.replace("\u2013", "-").replace("\u2014", " ")
    return re.sub(r"\s+", " ", text).strip()


def abstained(answer):
    a = normalise(answer)
    return any(normalise(p) in a for p in ABSTAIN_PHRASES)


def facts_present(answer, must_include):
    """Each group needs at least one of its alternatives in the answer."""
    a = normalise(answer)
    return all(any(normalise(alt) in a for alt in group) for group in must_include)


def retrieval_hit(results, gold_urls):
    metas = (results.get("metadatas") or [[]])[0]
    urls = {m.get("url", "").rstrip("/") for m in metas}
    return any(u.rstrip("/") in urls for u in gold_urls)


def score_item(question, answer, results):
    if answer.startswith("[model call failed"):
        return {"outcome": "call_failed", "retrieval_hit": None}
    refused = abstained(answer)
    if question["type"] == "answerable":
        if refused:
            outcome = "wrongly_refused"
        elif facts_present(answer, question["must_include"]):
            outcome = "correct"
        else:
            outcome = "wrong"
        hit = retrieval_hit(results, question["gold_urls"])
    else:
        outcome = "correctly_refused" if refused else "unsupported_answer"
        hit = None
    return {"outcome": outcome, "retrieval_hit": hit}


def summarise(items):
    answerable = [i for i in items if i["type"] == "answerable"]
    unanswerable = [i for i in items if i["type"] == "unanswerable"]
    count = lambda rows, key: sum(r["outcome"] == key for r in rows)
    hits = [i for i in answerable if i["retrieval_hit"]]
    return {
        "questions": len(items),
        "answerable": len(answerable),
        "unanswerable": len(unanswerable),
        "correct": count(answerable, "correct"),
        "wrong": count(answerable, "wrong"),
        "wrongly_refused": count(answerable, "wrongly_refused"),
        "correctly_refused": count(unanswerable, "correctly_refused"),
        "unsupported_answer": count(unanswerable, "unsupported_answer"),
        "call_failed": sum(r["outcome"] == "call_failed" for r in items),
        "retrieval_hits": len(hits),
        "correct_when_retrieved": sum(i["outcome"] == "correct" for i in hits),
        "correct_when_not_retrieved": sum(i["outcome"] == "correct" for i in answerable if not i["retrieval_hit"]),
    }
