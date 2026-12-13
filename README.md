# Document Evidence & Sum Verifier

## Project Overview

The **Document Evidence & Sum Verifier** is a Python-based tool designed to validate financial amounts extracted from documents and check whether their calculated total matches an expected total.

The project also includes a custom AI Agent Skill that guides an AI agent in using the verification script correctly.

## Features

- Validates JSON input data.
- Checks required fields and source information.
- Converts monetary amounts using Python's `Decimal` for accurate calculations.
- Calculates the total of individual items.
- Compares the calculated total with the expected total.
- Reports PASS, FAIL, or INVALID INPUT.
- Preserves the original input data.

## Project Structure

```text
SDS407_Final_Project/
│
├── .github/
│   └── skills/
│       └── document-evidence-sum-verifier/
│           └── SKILL.md
│
├── .vscode/
│   └── settings.json
│
├── evidence/
│
├── references/
│   └── evidence-validation-rules.md
│
├── scripts/
│   └── verifier.py
│
├── tests/
│   ├── sample_invalid.json
│   └── sample_valid.json
│
├── .gitignore
└── README.md

## Requirements

- Python 3
- Visual Studio Code
- An AI agent environment that supports custom Agent Skills

No external Python packages are required.

## How to Run

Open the project folder in VS Code.

Run the following commands in the terminal:

### Test with valid input

```bash
python scripts/verifier.py tests/sample_valid.json
```

### Test with invalid input

```bash
python scripts/verifier.py tests/sample_invalid.json
```

## How the Verification Works

1. The script receives a JSON input file.
2. It checks whether the required data and fields are present.
3. It reads the individual amounts.
4. It calculates the total using Decimal.
5. It compares the calculated total with the expected total.
6. It reports the verification result.

## Agent Skill

The project includes a custom Skill:

`document-evidence-sum-verifier`

Location:

`.github/skills/document-evidence-sum-verifier/SKILL.md`

The Skill instructs the AI agent to use the Python verification script, follow the validation rules, report actual execution results, and avoid claiming that document evidence has been independently verified when it has not.

## Testing

Two sample JSON files are provided:

- `sample_valid.json` – used to test valid input and successful verification.
- `sample_invalid.json` – used to test invalid input handling.

## Limitations

The verifier checks the information supplied in the JSON file. It does not independently verify the original PDF documents or confirm that extracted evidence is authentic.

## Author

SDS407 Final Project

**Project:** Document Evidence & Sum Verifier
## Test Results

The project was tested using two sample JSON files.

| Test Case | Calculated Total | Expected Total | Difference | Result | Exit Code |
|---|---:|---:|---:|---|---:|
| Valid input | 450.00 | 450.00 | 0.00 | PASS | 0 |
| Mismatched total | 450.00 | 500.00 | -50.00 | FAIL | 1 |

### Agent Integration Testing

The custom `document-evidence-sum-verifier` Skill was tested through an AI coding agent.

The agent successfully:
- Located and read the `SKILL.md` instructions.
- Located the Python helper script and JSON input files.
- Followed the documented workflow.
- Executed the helper script using the project's virtual environment.
- Reported the actual terminal output and exit codes.

Both valid and invalid test scenarios produced the expected results.

**Conclusion:** The Python verifier and custom Agent Skill integration were successfully tested.