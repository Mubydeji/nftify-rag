"""Commands:
  python -m nftify_eval run [--out FILE]   ask the 30 questions (needs GEMINI_API_KEY and downloads the embedding model)
  python -m nftify_eval report FILE        print the summary and the answers that need a manual check
"""
import argparse
import json
import re
import sys
from pathlib import Path

from .scoring import summarise


def print_report(run):
    s = summarise(run["items"])
    print(f"Model: {run['model']}   Run at: {run['run_at']}   Prompt: {run['prompt_version']}   Top-k: {run['top_k']}")
    print(f"Answerable ({s['answerable']}): correct {s['correct']}, wrong {s['wrong']}, wrongly refused {s['wrongly_refused']}")
    print(f"Not in the pages ({s['unanswerable']}): correctly refused {s['correctly_refused']}, unsupported answer {s['unsupported_answer']}")
    print(f"Gold page retrieved: {s['retrieval_hits']} of {s['answerable']}. Correct when retrieved: {s['correct_when_retrieved']}. Correct when not retrieved: {s['correct_when_not_retrieved']}")
    print("\nCheck by hand (every result that is not correct or correctly refused):")
    for i in run["items"]:
        if i["outcome"] not in ("correct", "correctly_refused"):
            print(f"  {i['id']} [{i['outcome']}] retrieval_hit={i['retrieval_hit']}\n    Q: {i['question']}\n    A: {i['answer'][:300]!r}")


def main(argv=None):
    p = argparse.ArgumentParser(prog="nftify_eval", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="command", required=True)
    r = sub.add_parser("run")
    r.add_argument("--out")
    r.add_argument("--top-k", type=int, default=5)
    sub.add_parser("report").add_argument("file")
    args = p.parse_args(argv)

    if args.command == "report":
        print_report(json.loads(Path(args.file).read_text(encoding="utf-8")))
        return

    from nftify.client import GeminiClient
    from nftify.retrieval import Index

    from .runner import DATA_PATH, load_questions, make_run

    run = make_run(GeminiClient(), Index(DATA_PATH), load_questions(), args.top_k)
    out = args.out or f"nftify_eval/results/{re.sub(r'[^A-Za-z0-9.-]', '_', run['model'])}_{run['run_at'][:10]}.json"
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    Path(out).write_text(json.dumps(run, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {out}\n")
    print_report(run)


if __name__ == "__main__":
    sys.exit(main())
