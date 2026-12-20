import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from nftify.core import DEFAULT_TOP_K, build_prompt

from .scoring import score_item

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = Path(__file__).resolve().parent / "questions.json"
DATA_PATH = ROOT / "nfti_pages.jsonl"


def load_questions(path=QUESTIONS_PATH):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def prompt_version():
    """Hash of the prompt template, so a saved run says which prompt produced it."""
    probe = build_prompt("{query}", {"documents": [["{context}"]], "metadatas": [[{}]]})
    return hashlib.sha256(probe.encode()).hexdigest()[:12]


def data_checksum(path=DATA_PATH):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def run(client, index, questions, top_k=DEFAULT_TOP_K):
    """Retrieve, build the prompt, ask the model. Raw answers are kept as they came."""
    items = []
    for q in questions:
        results = index.retrieve(q["question"], n_results=top_k)
        try:
            answer = client.answer(build_prompt(q["question"], results))
        except Exception as e:  # keep going; the failure is recorded and scored as a non-answer
            answer = f"[model call failed: {type(e).__name__}]"
        metas = (results.get("metadatas") or [[]])[0]
        items.append({
            **q,
            "answer": answer,
            "retrieved_urls": [m.get("url", "") for m in metas],
            "_results": results,
        })
    return items


def make_run(client, index, questions, top_k=DEFAULT_TOP_K):
    items = run(client, index, questions, top_k)
    scored = []
    for it in items:
        results = it.pop("_results")
        scored.append({**it, **score_item(it, it["answer"], results), "manual_review": None})
    return {
        "model": client.model,
        "run_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "prompt_version": prompt_version(),
        "top_k": top_k,
        "data_sha256": data_checksum(),
        "items": scored,
    }
