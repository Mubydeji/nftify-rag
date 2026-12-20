"""Pure logic shared by the app and the evaluation. No Streamlit, no network."""
import json
from pathlib import Path

CHUNK_SIZE = 900
CHUNK_OVERLAP = 150
EMBED_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
DEFAULT_TOP_K = 5  # the app slider starts here


def load_jsonl(path: Path) -> list[dict]:
    rows = []
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def row_to_text(row: dict) -> tuple[str, dict]:
    title = row.get("title") or row.get("name") or row.get("heading") or "Untitled"
    url = row.get("url") or row.get("source") or ""
    content = (
        row.get("content")
        or row.get("text")
        or row.get("body")
        or row.get("description")
        or ""
    )
    metadata = {
        "title": title,
        "url": url,
        "source": url or title,
    }
    text = f"Title: {title}\nURL: {url}\n\n{content}".strip()
    return text, metadata


def build_prompt(query: str, results: dict) -> str:
    docs = results.get("documents", [[]])[0]
    metas = results.get("metadatas", [[]])[0]

    context_blocks = []
    for i, doc in enumerate(docs):
        meta = metas[i] if i < len(metas) else {}
        title = meta.get("title", f"Source {i+1}")
        url = meta.get("url", "")
        context_blocks.append(
            f"[Source {i+1}]\nTitle: {title}\nURL: {url}\nContent:\n{doc}"
        )

    context = "\n\n".join(context_blocks)

    return f"""
You are Nftify, a precise assistant for answering questions from the provided knowledge base.

Rules:
- Answer using the retrieved context.
- Be clear, direct, and helpful.
- If the context is not enough, say that clearly.
- Do not invent facts.
- When useful, summarize the relevant sources naturally.

Knowledge base context:
{context}

User question:
{query}
""".strip()
