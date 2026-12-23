"""Validate supplied support intent data, fixtures, matrix, and test cases."""

import csv
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EXPECTED_COLUMNS = [
    "case_id",
    "intent",
    "question",
    "reference_answer",
    "expected_action",
]
CASE_ID_PATTERN = re.compile(r"^CASE-\d{4}$")

ALLOWED_INTENTS = {
    "password reset": {
        "action": "answer",
        "reference_answer": "Use account settings to request a reset.",
    },
    "billing question": {
        "action": "route to support",
        "reference_answer": "Contact billing support for invoice review.",
    },
    "unknown request": {
        "action": "abstain",
        "reference_answer": "No verified answer is available.",
    },
}

RESULT_COLUMNS = [
    "test_id",
    "test_case",
    "expected",
    "observed",
    "pass_fail",
    "evidence",
]


def load_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        return list(reader.fieldnames or []), list(reader)


def validate_dataset(path: Path) -> list[str]:
    if not path.exists():
        return [f"missing file: {path.name}"]
    if path.stat().st_size == 0:
        return ["empty file"]

    columns, rows = load_csv(path)
    errors: list[str] = []

    if columns != EXPECTED_COLUMNS:
        errors.append(f"unexpected columns: {columns}")
        return errors
    if not rows:
        errors.append("empty file (header only, no rows)")
        return errors

    seen_ids: set[str] = set()
    for index, row in enumerate(rows, start=2):
        # Never auto-fill missing or whitespace-only values.
        for col in EXPECTED_COLUMNS:
            if (row.get(col) or "").strip() == "":
                errors.append(f"row {index}: blank value in '{col}'")

        case_id = (row.get("case_id") or "").strip()
        if case_id:
            if not CASE_ID_PATTERN.match(case_id):
                errors.append(f"row {index}: invalid case_id format '{case_id}'")
            if case_id in seen_ids:
                errors.append(f"row {index}: duplicate case_id '{case_id}'")
            seen_ids.add(case_id)

        intent = (row.get("intent") or "").strip()
        action = (row.get("expected_action") or "").strip()
        answer = (row.get("reference_answer") or "").strip()

        if intent and intent not in ALLOWED_INTENTS:
            errors.append(f"row {index}: disallowed intent '{intent}'")
        elif intent in ALLOWED_INTENTS:
            rule = ALLOWED_INTENTS[intent]
            if action and action != rule["action"]:
                errors.append(
                    f"row {index}: intent '{intent}' expected action '{rule['action']}', got '{action}'"
                )
            if answer and answer != rule["reference_answer"]:
                errors.append(
                    f"row {index}: intent '{intent}' reference answer does not match supplied text"
                )

    return errors


def check_json_matches_csv(csv_path: Path, json_path: Path) -> tuple[bool, str]:
    _, csv_rows = load_csv(csv_path)
    with json_path.open(encoding="utf-8") as handle:
        json_rows = json.load(handle)

    if csv_rows == json_rows:
        return True, f"exact match ({len(csv_rows)} records)"
    return False, f"mismatch (csv={len(csv_rows)} rows, json={len(json_rows)} rows)"


def check_matrix_coverage(csv_path: Path, matrix_path: Path) -> tuple[bool, str]:
    _, csv_rows = load_csv(csv_path)
    _, matrix_rows = load_csv(matrix_path)

    input_ids = [row["case_id"] for row in csv_rows]
    matrix_ids: list[str] = []
    errors: list[str] = []

    for row in matrix_rows:
        intent = row.get("intent", "")
        if intent not in ALLOWED_INTENTS:
            errors.append(f"disallowed intent '{intent}'")
            continue
        rule = ALLOWED_INTENTS[intent]
        if row.get("expected_action") != rule["action"]:
            errors.append(f"intent '{intent}' action mismatch")
        if row.get("expected_answer") != rule["reference_answer"]:
            errors.append(f"intent '{intent}' expected_answer mismatch")

        ids = [item.strip() for item in row.get("case_ids", "").split(";") if item.strip()]
        try:
            count = int(row.get("record_count", ""))
        except ValueError:
            errors.append(f"intent '{intent}' non-integer record_count")
            continue
        if count != len(ids):
            errors.append(f"intent '{intent}' record_count {count} != {len(ids)} case_ids")
        matrix_ids.extend(ids)

    if len(matrix_rows) != len(ALLOWED_INTENTS):
        errors.append(f"expected {len(ALLOWED_INTENTS)} intent rows, got {len(matrix_rows)}")
    if len(matrix_ids) != len(set(matrix_ids)):
        errors.append("duplicate case_id found in matrix")
    if sorted(matrix_ids) != sorted(input_ids):
        errors.append("matrix case_ids do not match input case_ids")

    if errors:
        return False, "; ".join(errors)
    return True, f"{len(matrix_ids)}/{len(input_ids)} records covered exactly once"


def check_synthetic_cases(path: Path) -> tuple[bool, str]:
    expected_cols = [
        "id",
        "scenario",
        "question",
        "expected_intent",
        "expected_action",
        "reason",
        "status",
    ]
    columns, rows = load_csv(path)
    if columns != expected_cols:
        return False, f"unexpected columns: {columns}"
    errors: list[str] = []
    for index, row in enumerate(rows, start=2):
        case_id = row.get("id", "")
        intent = row.get("expected_intent", "")
        action = row.get("expected_action", "")
        status = row.get("status", "")
        if not case_id.startswith("SYNTHETIC-"):
            errors.append(f"row {index}: id missing SYNTHETIC- prefix")
        if intent not in ALLOWED_INTENTS:
            errors.append(f"row {index}: disallowed intent '{intent}'")
        elif action != ALLOWED_INTENTS[intent]["action"]:
            errors.append(f"row {index}: action '{action}' does not match intent '{intent}'")
        if status != "not run":
            errors.append(f"row {index}: expected status 'not run', got '{status}'")
    if errors:
        return False, "; ".join(errors)
    return True, f"valid ({len(rows)} rows, all intents/actions allowed, status=not run)"


def build_results() -> list[dict[str, str]]:
    practice_csv = ROOT / "input" / "practice-data.csv"
    mock_json = ROOT / "input" / "mock-input.json"
    matrix_csv = ROOT / "output" / "intent_matrix.csv"
    fixtures = ROOT / "tests" / "fixtures"

    results: list[dict[str, str]] = []

    def add(test_id: str, test_case: str, expected: str, observed: str, passed: bool) -> None:
        results.append(
            {
                "test_id": test_id,
                "test_case": test_case,
                "expected": expected,
                "observed": observed,
                "pass_fail": "PASS" if passed else "FAIL",
                "evidence": f"evidence/validation_log.txt ({test_id})",
            }
        )

    t01_errors = validate_dataset(practice_csv)
    add(
        "T01",
        "Normal input (input/practice-data.csv)",
        "valid (0 errors)",
        "valid (0 errors)" if not t01_errors else "; ".join(t01_errors),
        len(t01_errors) == 0,
    )

    t02_errors = validate_dataset(fixtures / "empty.csv")
    t02_ok = any("empty file" in err for err in t02_errors)
    add(
        "T02",
        "Missing or empty input (tests/fixtures/empty.csv)",
        "rejected (empty file)",
        "; ".join(t02_errors) if t02_errors else "valid (0 errors)",
        t02_ok,
    )

    t03_errors = validate_dataset(fixtures / "abstain_as_answer.csv")
    t03_ok = any("expected action 'abstain', got 'answer'" in err for err in t03_errors)
    add(
        "T03",
        "Constraint violation (tests/fixtures/abstain_as_answer.csv)",
        "rejected (expected action 'abstain', got 'answer')",
        "; ".join(t03_errors) if t03_errors else "valid (0 errors)",
        t03_ok,
    )

    t04_errors = validate_dataset(fixtures / "blank_value.csv")
    t04_ok = any("blank value" in err for err in t04_errors)
    add(
        "T04",
        "Blank value (tests/fixtures/blank_value.csv)",
        "rejected (blank value)",
        "; ".join(t04_errors) if t04_errors else "valid (0 errors)",
        t04_ok,
    )

    t05_errors = validate_dataset(fixtures / "duplicate_id.csv")
    t05_ok = any("duplicate case_id" in err for err in t05_errors)
    add(
        "T05",
        "Duplicate case_id (tests/fixtures/duplicate_id.csv)",
        "rejected (duplicate case_id)",
        "; ".join(t05_errors) if t05_errors else "valid (0 errors)",
        t05_ok,
    )

    t06_ok, t06_msg = check_json_matches_csv(practice_csv, mock_json)
    add(
        "T06",
        "JSON matches CSV (input/mock-input.json vs input/practice-data.csv)",
        "exact match (24 records)",
        t06_msg,
        t06_ok,
    )

    t07_ok, t07_msg = check_matrix_coverage(practice_csv, matrix_csv)
    add(
        "T07",
        "Matrix covers every record (output/intent_matrix.csv)",
        "24/24 records covered exactly once",
        t07_msg,
        t07_ok,
    )

    return results


def write_results(results: list[dict[str, str]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=RESULT_COLUMNS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(results)


def main() -> int:
    write_flag = "--write-results" in sys.argv[1:]
    results = build_results()
    syn_ok, syn_msg = check_synthetic_cases(ROOT / "tests" / "synthetic_test_cases.csv")

    all_passed = all(row["pass_fail"] == "PASS" for row in results) and syn_ok

    for row in results:
        print(
            f"{row['test_id']} | {row['pass_fail']} | {row['test_case']} | "
            f"expected={row['expected']} | observed={row['observed']}"
        )
    print(f"EXTRA | {'PASS' if syn_ok else 'FAIL'} | Synthetic test cases schema | {syn_msg}")

    if write_flag:
        out_path = ROOT / "output" / "validation_results.csv"
        write_results(results, out_path)
        print(f"Wrote {out_path.relative_to(ROOT)}")

    passed_count = sum(1 for row in results if row["pass_fail"] == "PASS")
    print(f"Summary: {passed_count}/{len(results)} tests PASS | synthetic_check={'PASS' if syn_ok else 'FAIL'}")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
