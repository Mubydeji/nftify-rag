import json

from nftify.client import FakeClient, model_name
from nftify_eval.runner import load_questions, make_run, prompt_version
from nftify_eval.scoring import abstained, facts_present, normalise, retrieval_hit, score_item, summarise


def q_answerable():
    return {"type": "answerable", "gold_urls": ["https://x/a/"], "must_include": [["45", "forty-five"]]}


def q_unanswerable():
    return {"type": "unanswerable", "gold_urls": [], "must_include": []}


HIT = {"metadatas": [[{"url": "https://x/a"}]]}
MISS = {"metadatas": [[{"url": "https://x/b"}]]}


def test_normalise():
    assert normalise("$100,000") == "100000"
    assert normalise("Amina J. Mohammed") == "amina j mohammed"
    assert normalise("5,400") == "5400"


def test_facts_present_needs_every_group():
    must = [["kaduna north"], ["chikun"]]
    assert facts_present("Kaduna North and Chikun", must)
    assert not facts_present("Kaduna North only", must)


def test_abstained():
    assert abstained("The context does not mention a budget.")
    assert abstained("I cannot find this in the sources.")
    assert not abstained("The grant is $100,000.")


def test_retrieval_hit_ignores_trailing_slash():
    assert retrieval_hit(HIT, ["https://x/a/"])
    assert not retrieval_hit(MISS, ["https://x/a/"])


def test_outcomes():
    a, u = q_answerable(), q_unanswerable()
    assert score_item(a, "45 fellows", HIT) == {"outcome": "correct", "retrieval_hit": True}
    assert score_item(a, "50 fellows", MISS) == {"outcome": "wrong", "retrieval_hit": False}
    assert score_item(a, "The context does not contain this.", HIT)["outcome"] == "wrongly_refused"
    assert score_item(u, "The pages do not mention it.", MISS)["outcome"] == "correctly_refused"
    assert score_item(u, "It is 3 million naira.", MISS)["outcome"] == "unsupported_answer"


class FakeIndex:
    """Returns the gold page for answerable questions and an unrelated page otherwise."""

    def __init__(self, questions):
        self.by_question = {q["question"]: q for q in questions}

    def retrieve(self, query, n_results=5):
        q = self.by_question[query]
        url = q["gold_urls"][0] if q["gold_urls"] else "https://other"
        return {"documents": [["text"]], "metadatas": [[{"title": "t", "url": url}]]}


def test_full_run_with_a_fake_model():
    questions = load_questions()
    answers = {}
    for q in questions:
        if q["type"] == "answerable":
            facts = " ".join(group[0] for group in q["must_include"])
            answers[f"User question:\n{q['question']}"] = facts
        else:
            answers[f"User question:\n{q['question']}"] = "The context does not contain this."
    client = FakeClient(answers)
    run = make_run(client, FakeIndex(questions), questions)
    s = summarise(run["items"])
    assert s["correct"] == 22 and s["correctly_refused"] == 8
    assert s["wrong"] == s["wrongly_refused"] == s["unsupported_answer"] == 0
    assert s["retrieval_hits"] == 22
    assert len(client.calls) == 30
    assert run["model"] == "fake" and run["top_k"] == 5 and len(run["data_sha256"]) == 64
    assert all(i["manual_review"] is None for i in run["items"])
    json.dumps(run)  # must be serialisable


def test_prompt_version_is_stable():
    assert prompt_version() == prompt_version() and len(prompt_version()) == 12


def test_model_comes_from_environment(monkeypatch):
    monkeypatch.setenv("LLM_MODEL", "gemini-3.5-flash-lite")
    assert model_name() == "gemini-3.5-flash-lite"


def test_a_failed_call_does_not_stop_the_run():
    from nftify_eval.runner import run

    class Flaky:
        model = "fake"

        def answer(self, prompt):
            raise RuntimeError("504")

    qs = load_questions()[:2]
    items = run(Flaky(), FakeIndex(qs), qs)
    assert len(items) == 2 and all("model call failed" in i["answer"] for i in items)


def test_failed_call_is_its_own_outcome():
    assert score_item(q_answerable(), "[model call failed: ServerError]", HIT)["outcome"] == "call_failed"
