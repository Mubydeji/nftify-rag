# Scoring rubric

Written before any model run. Do not change it after seeing results. If a rule is wrong, change it in a new commit with the reason, and say so next to the results.

## The 30 questions

22 questions have an answer in the indexed pages. 8 do not. Every answerable question lists the page or pages that hold the answer (`gold_urls`) and the facts a correct answer must state (`must_include`). A test checks that every required fact really appears on its gold page, so the answer key cannot drift from the pages.

The 8 questions with no answer in the pages test whether the model admits it. A test checks that the terms the model might invent an answer from (`absent_terms`) do not appear in the pages.

Question Q22 has two pages that disagree (one says the fellowship launched in 2018, another says 2020). A correct answer mentions both years.

## Outcomes

| Question type | Outcome | Rule |
|---|---|---|
| Answerable | correct | the answer states every required fact |
| Answerable | wrong | the model answered, but a required fact is missing |
| Answerable | wrongly refused | the model said the context is not enough |
| Not in the pages | correctly refused | the model said the context is not enough |
| Not in the pages | unsupported answer | the model answered anyway |

Retrieval is scored separately: the gold page counts as retrieved when one of the top 5 chunks comes from it. This shows whether a failure comes from search or from the model.

## How the checks work

A fact is present when one of its listed forms appears in the answer after lower-casing and removing commas, full stops, quotes and similar marks. A refusal is any answer containing one of the phrases in `nftify_eval/scoring.py`.

These are string checks. They are a first pass, and they can be wrong in both directions (a right answer worded unusually, or a refusal worded unusually). So every result that is not "correct" or "correctly refused" is read by hand, and the reviewer's verdict goes in the `manual_review` field of the saved run.

## What is published

The raw answers of the run, with the model, date, prompt version, top-k and a checksum of the pages. Poor results are published too, with a short note on what I would change.
