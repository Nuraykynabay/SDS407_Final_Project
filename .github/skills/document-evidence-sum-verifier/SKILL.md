
---
name: document-evidence-sum-verifier
description: Verify structured document evidence amounts, validate JSON input fields and source references, calculate totals accurately using Decimal, and compare calculated totals with expected totals. Use when a coding agent needs to check document evidence records and detect arithmetic mismatches.
---

# Document Evidence & Sum Verifier

## Purpose

Use this skill to validate structured document evidence records and verify whether their amounts match an expected total.

The skill uses a Python helper script to perform deterministic validation and arithmetic checks.

## When to Use

Use this skill when:
- A task contains multiple document evidence amounts.
- Each amount has a document filename, page number and evidence excerpt.
- An expected total is provided.
- The agent needs to verify the arithmetic independently.

## Workflow

1. Locate the JSON input file provided by the user.
2. Inspect its structure and confirm that it contains `items` and `expected_total`.
3. Check that each item contains:
   - `label`
   - `amount`
   - `source`
4. Validate source information:
   - `file`: non-empty filename.
   - `page`: positive integer.
   - `excerpt`: non-empty evidence text.
5. Validate all amounts as finite decimal strings.
6. Run the helper script from the project root directory.

   On Windows (PowerShell):

   `.venv\Scripts\python.exe scripts/verifier.py path/to/input.json`

   On Linux/macOS:

   `python3 scripts/verifier.py path/to/input.json`

7. Review the complete terminal output.
8. Report the calculated total, expected total, difference and result.
9. Clearly report invalid input errors without inventing missing information.

## Result Interpretation

- PASS: Calculated total equals expected total.
- FAIL: Calculated total differs from expected total.
- INVALID INPUT: The JSON file cannot be read or does not satisfy validation requirements.

The difference is calculated as:

`Calculated Total - Expected Total`

## Important Rules

- Use Decimal arithmetic instead of floating-point arithmetic.
- Do not invent amounts, filenames, page numbers or evidence excerpts.
- Do not silently correct invalid input.
- Preserve the original input file.
- Report the actual script output.
- Never claim that evidence was verified against a PDF when the PDF was not independently inspected.

## Limitations

The current helper script:
- Reads structured JSON input only.
- Does not extract information directly from PDF or image files.
- Does not independently confirm that an excerpt appears on the referenced page.
- Does not determine whether the source document is authentic.

## Helper Script

The project helper script is located at:

`scripts/verifier.py`

Run it from the project root directory using:

`python scripts/verifier.py tests/sample_valid.json`

Exit codes:
- 0: PASS
- 1: FAIL
- 2: INVALID INPUT
