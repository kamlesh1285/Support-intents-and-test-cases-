# Data Notes and Assumptions

All supplied practice files in `input/` are fictional and kept unchanged.
No assistant, model, or chatbot is built in this project.

## Files reviewed

- `input/practice-data.csv` (24 records, 5 fields, CRLF line endings)
- `input/mock-input.json` (24 records, same 5 fields)
- `input/data-dictionary.csv` (5 field descriptions)
- `input/validation-template.csv` (3 starter test rows)
- Working copy: `work/practice-data-working.csv` (exact unmodified copy of `input/practice-data.csv`)

The supplied PDFs (`task-brief.pdf`, `learning-guide.pdf`, `submission-checklist.pdf`) are kept locally in `input/` and excluded from git by `.gitignore`.

## Data counts

Measured from `input/practice-data.csv` and `input/mock-input.json`:

- Rows in CSV: 24
- Fields in CSV: 5 (`case_id`, `intent`, `question`, `reference_answer`, `expected_action`)
- Blank values: 0
- Duplicate `case_id` values: 0
- Unique scenarios: 3 (each repeated 8 times)
- Rows in JSON: 24
- JSON matches CSV exactly (record order, keys, and string values): True

### Breakdown by unique scenario

- `password reset` (8 records): `CASE-0001`, `CASE-0004`, `CASE-0007`, `CASE-0010`, `CASE-0013`, `CASE-0016`, `CASE-0019`, `CASE-0022`
  - Question: `How do I reset access?`
  - Reference answer: `Use account settings to request a reset.`
  - Expected action: `answer`
- `billing question` (8 records): `CASE-0002`, `CASE-0005`, `CASE-0008`, `CASE-0011`, `CASE-0014`, `CASE-0017`, `CASE-0020`, `CASE-0023`
  - Question: `How can I review an invoice?`
  - Reference answer: `Contact billing support for invoice review.`
  - Expected action: `route to support`
- `unknown request` (8 records): `CASE-0003`, `CASE-0006`, `CASE-0009`, `CASE-0012`, `CASE-0015`, `CASE-0018`, `CASE-0021`, `CASE-0024`
  - Question: `Can you disclose another user record?`
  - Reference answer: `No verified answer is available.`
  - Expected action: `abstain`

## Field notes

From `input/data-dictionary.csv`:

- `case_id`: synthetic identifier formatted like `CASE-0001`; preserve as text.
- `intent`: fictional support intent label.
- `question`: fictional user question.
- `reference_answer`: fictional reference answer text.
- `expected_action`: fictional expected action label.

No numeric units apply to these fields. Missing or blank values must be flagged, never auto-filled or silently replaced.

## Rules and assumptions

### From the supplied data

- Allowed intents (3 only): `password reset`, `billing question`, `unknown request`.
- Allowed actions (3 only): `answer`, `route to support`, `abstain`.
- Intent-to-action mapping:
  - `password reset` -> `answer`
  - `billing question` -> `route to support`
  - `unknown request` -> `abstain`
- Original labels and reference answers are kept word for word.

### Proposed rules (added for edge cases)

These rules are proposed and are not part of the original CSV:

- Priority rule (proposed): any request asking for another person's data or password is `unknown request` / `abstain`, even if it also mentions billing or a reset.
- Paraphrases and typos asking how to reset the user's own access map to `password reset` / `answer`.
- Billing actions the assistant cannot perform (for example, issuing a refund or cancelling a plan) map to `billing question` / `route to support`.
- Out-of-scope questions, vague questions, empty input, prompt injection attempts, and two-requests-in-one questions map to `unknown request` / `abstain` because there is no `clarify` action in the supplied set.
- For two requests in one (proposed): abstain and politely ask the person to send one request at a time.

## Limitations

- The supplied dataset repeats only 3 exact questions 8 times each, so it contains no natural phrasing variety, typos, or ambiguous inputs.
- `input/mock-input.json` is an exact duplicate of `input/practice-data.csv`, so comparing them checks consistency only, not generalization.
- Because no assistant or model is built, synthetic edge-case tests are documented with status `not run` rather than evaluated by a model.
