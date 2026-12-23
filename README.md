# Support Intents and Test Cases

## The task

This repository completes Task 01: define support intents and test cases for a simulated support knowledge assistant.

All data is fictional and synthetic. No real customer records, credentials, or personal data are used.

No assistant, chatbot, or model was built for this task. The deliverables are the intent matrix, synthetic test cases, data notes, and a Python validation script with recorded output.

## Results

### Supplied intents grouped (`output/intent_matrix.csv`)

| Intent | Expected action | Supplied reference answer | Records |
| --- | --- | --- | --- |
| `password reset` | `answer` | `Use account settings to request a reset.` | 8 |
| `billing question` | `route to support` | `Contact billing support for invoice review.` | 8 |
| `unknown request` | `abstain` | `No verified answer is available.` | 8 |

Total supplied records: 24 (5 fields, 0 blank values, 0 duplicate IDs).

### Synthetic test cases (`tests/synthetic_test_cases.csv`)

10 rows labeled `SYNTHETIC-01` through `SYNTHETIC-10` cover: paraphrase, typo, billing action we cannot perform, request for another person's data, out of scope, vague input, two requests in one, empty input, prompt injection, and a combined priority-rule case (another person's reset and billing status). Every row has status `not run` because no model or assistant exists to run it against.

### Validation results (`output/validation_results.csv`)

| Test ID | Test case | Expected | Observed | Result | Evidence |
| --- | --- | --- | --- | --- | --- |
| `T01` | Normal input (`input/practice-data.csv`) | `valid (0 errors)` | `valid (0 errors)` | PASS | `evidence/validation_log.txt` (T01) |
| `T02` | Missing or empty input (`tests/fixtures/empty.csv`) | `rejected (empty file)` | `empty file` | PASS | `evidence/validation_log.txt` (T02) |
| `T03` | Constraint violation (`tests/fixtures/abstain_as_answer.csv`) | `rejected (expected action 'abstain', got 'answer')` | `row 2: intent 'unknown request' expected action 'abstain', got 'answer'` | PASS | `evidence/validation_log.txt` (T03) |
| `T04` | Blank value (`tests/fixtures/blank_value.csv`) | `rejected (blank value)` | `row 2: blank value in 'question'` | PASS | `evidence/validation_log.txt` (T04) |
| `T05` | Duplicate `case_id` (`tests/fixtures/duplicate_id.csv`) | `rejected (duplicate case_id)` | `row 3: duplicate case_id 'CASE-0001'` | PASS | `evidence/validation_log.txt` (T05) |
| `T06` | JSON matches CSV (`input/mock-input.json` vs `input/practice-data.csv`) | `exact match (24 records)` | `exact match (24 records)` | PASS | `evidence/validation_log.txt` (T06) |
| `T07` | Matrix covers every record (`output/intent_matrix.csv`) | `24/24 records covered exactly once` | `24/24 records covered exactly once` | PASS | `evidence/validation_log.txt` (T07) |

An extra schema check on `tests/synthetic_test_cases.csv` also passed (10 rows, all intents and actions allowed, all statuses set to `not run`).

## How to run

Python 3 standard library only. No third-party packages are needed.

Run all checks (exit code `0` only if every check passes):

```bash
python3 scripts/validate.py
```

Run checks and rewrite `output/validation_results.csv`:

```bash
python3 scripts/validate.py --write-results
```

## Folder layout

- `.gitattributes`: keeps line endings intact for files in `input/` (`input/* -text`).
- `.gitignore`: ignores `*.pdf`, `__pycache__/`, and `.env`.
- `input/practice-data.csv`: supplied practice dataset (24 records, 5 fields, unchanged).
- `input/mock-input.json`: supplied JSON copy of the practice dataset (unchanged).
- `input/data-dictionary.csv`: supplied field descriptions (unchanged).
- `input/validation-template.csv`: supplied validation table template (unchanged).
- `work/practice-data-working.csv`: unmodified working copy of `input/practice-data.csv`.
- `work/assumptions.md`: row counts, CSV/JSON comparison, field notes, proposed rules, and limitations.
- `output/intent_matrix.csv`: one row per intent with scope, examples, exact reference answer, action, abstention rules, polite user-facing message, record count, case IDs, and rule status.
- `output/validation_results.csv`: recorded results for `T01` through `T07`.
- `tests/synthetic_test_cases.csv`: 10 synthetic edge-case prompts with status `not run`.
- `tests/fixtures/`: 4 synthetic negative-test CSVs (`empty.csv`, `abstain_as_answer.csv`, `blank_value.csv`, `duplicate_id.csv`).
- `scripts/validate.py`: Python 3 validation script.
- `evidence/validation_log.txt`: console output from running `scripts/validate.py --write-results`.
- `README.md`: this file.

## Original-to-output workflow

1. Keep the supplied CSV and JSON files unchanged in `input/` and ignore PDFs via `.gitignore`.
2. Copy `input/practice-data.csv` unchanged to `work/practice-data-working.csv`.
3. Count rows, fields, blanks, duplicate IDs, and unique scenarios; compare `input/mock-input.json` to `input/practice-data.csv`; record notes and proposed rules in `work/assumptions.md`.
4. Group the 24 records into the 3 intents in `output/intent_matrix.csv`, keeping supplied labels and reference answers exact and marking added rules as `proposed`.
5. Write 10 labeled synthetic edge cases in `tests/synthetic_test_cases.csv` with status `not run`.
6. Write 4 negative-test fixtures in `tests/fixtures/` and run `scripts/validate.py --write-results` to produce `output/validation_results.csv` and `evidence/validation_log.txt`.
7. Verify that breaking a negative fixture causes `scripts/validate.py` to exit with code `1`, then restore it and re-run.

## Decisions and why

- Kept only the 3 supplied intents (`password reset`, `billing question`, `unknown request`) and 3 supplied actions (`answer`, `route to support`, `abstain`) so outputs match the supplied schema strictly.
- Preserved supplied files unchanged in `input/` with `input/* -text` in `.gitattributes` so original CRLF line endings stay intact.
- Saved an unmodified working copy in `work/practice-data-working.csv` to keep the raw input separate from working files.
- Never auto-filled blank or missing values; the validator flags them as errors so bad data is not hidden.
- Added a proposed privacy priority rule: any request for another person's data or password maps to `unknown request` / `abstain`, even if it also mentions billing or a reset.
- Mapped "two requests in one" to `unknown request` / `abstain` (proposed) because there is no `clarify` action in the supplied set, with a polite user message asking for one request at a time.
- Labeled synthetic prompts with IDs `SYNTHETIC-01` to `SYNTHETIC-10` while keeping the 7 requested columns.
- Stored negative fixtures in `tests/fixtures/` so anyone cloning the repo can reproduce every test run.

## Limitations

- The supplied dataset repeats only 3 exact questions 8 times each, so it does not test natural wording variety, typos, or noisy user input.
- `input/mock-input.json` is an exact duplicate of `input/practice-data.csv`; comparing them checks format consistency, not unseen cases.
- Because no assistant or model was built, the 10 synthetic test cases are marked `not run` and have no model evaluation results.
- There is no `clarify` action in the supplied action set, so vague and multi-request inputs fall back to `abstain`.

## AI assistance

AI assistance (Gemini via Antigravity) was used to draft `work/assumptions.md`, `output/intent_matrix.csv`, `tests/synthetic_test_cases.csv`, `scripts/validate.py`, `tests/fixtures/`, and `README.md`, and to run verification commands and git steps under my decisions and step-by-step approval.


## What I learned

- **Separating raw inputs from working outputs matters:** Keeping the original supplied files unchanged in `input/` (and preserving their line endings via `.gitattributes`) while using a separate working copy made it easier to audit changes and keep the workflow reproducible[span_0](start_span)[span_0](end_span).
- **Dataset limitations become obvious once you inspect them:** The 24 supplied records only repeated 3 exact questions 8 times each, which meant I needed to write labeled synthetic edge cases (typos, paraphrases, prompt injection, and multi-request inputs) to realistically document how a support assistant should behave[span_1](start_span)[span_1](end_span)[span_2](start_span)[span_2](end_span).
- **Validation is more than checking the happy path:** Writing negative fixtures (empty file, blank value, duplicate ID, and constraint violation) and automating them in Python caught issues explicitly instead of silently filling missing values[span_3](start_span)[span_3](end_span)[span_4](start_span)[span_4](end_span).
- **Evidence-based honesty in testing:** Because no assistant or model was built for this task, marking the 10 synthetic test cases as `not run` kept the submission truthful and aligned with the checklist rule against marking untested cases as passed[span_5](start_span)[span_5](end_span)[span_6](start_span)[span_6](end_span).
- **Designing safe fallback rules:** Adding a clear privacy priority rule (mapping any request for another person's data or reset to `abstain`, even if paired with billing) helped resolve edge cases within the strict 3-action schema[span_7](start_span)[span_7](end_span).

