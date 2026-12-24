# Nftify: a chatbot that answers from real pages

![CI](https://github.com/Mubydeji/nftify-rag/actions/workflows/ci.yml/badge.svg)

Ask about Click-On Kaduna, its data science fellowship or NFTI. Nftify searches public pages from natviewfoundation.org, answers from what it finds and shows the sources. It is told to say so when the pages do not have the answer.

**Try it:** [nftifybot.streamlit.app](https://nftifybot.streamlit.app)

## Why

General AI models know little about small programmes and may make things up. Giving the model the right pages first lowers that risk. It does not remove it.

## How it works

1. I saved the text of the pages with Trafilatura.
2. The text is cut into pieces of 900 characters, each sharing 150 with the next so sentences are not lost at the edges.
3. Each piece is turned into numbers (all-MiniLM-L6-v2) and stored in ChromaDB.
4. For each question, the closest pieces are found (3 to 8, your choice).
5. Gemini 3.6 Flash writes the answer from those pieces.

The index is kept in memory and rebuilt when the server restarts.

## Files

| File | What it is |
|---|---|
| `app.py` | The app |
| `nftify/` | Loading, search, prompt and model calls |
| `nftify_eval/` | 30 test questions, marking rules and scoring |
| `tests/` | Tests that need no key |
| `nfti_pages.jsonl` | The saved pages |

## Testing the answers

There are 30 questions: 22 that the pages answer and 8 that they do not. I wrote the marking rules before any run (`nftify_eval/RUBRIC.md`).

```bash
export GEMINI_API_KEY=your-key
make eval
```

The questions, rules and scoring are ready. I have not published results yet.

## Author

Mubarak Adesola Adedeji. [LinkedIn](https://linkedin.com/in/mubarak-adedeji-776804273), [GitHub](https://github.com/Mubydeji)

## Licence

MIT. You may use, change and build on this if you give credit.
