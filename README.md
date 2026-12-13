
# Document Evidence & Sum Verifier

## Project Overview

The **Document Evidence & Sum Verifier** is a Python-based tool designed to validate financial amounts extracted from documents and check whether their calculated total matches an expected total.

The project also includes a custom AI Agent Skill that guides an AI agent in using the verification script correctly.

## Features

- Validates JSON input data.
- Checks required fields and source information.
- Uses Python's `Decimal` for accurate monetary calculations.
- Calculates the total of individual items.
- Compares the calculated total with the expected total.
- Reports PASS, FAIL, or INVALID INPUT.
- Validates input file paths and restricts access to files outside the project workspace.
- Preserves the original input data.

## Project Structure

```text
SDS407_Final_Project/
|
|-- .github/
|   |-- skills/
|       |-- document-evidence-sum-verifier/
|           |-- SKILL.md
|
|-- references/
|   |-- evidence-validation-rules.md
|
|-- scripts/
|   |-- verifier.py
|
|-- tests/
|   |-- sample_valid.json
|   |-- sample_invalid.json
|   |-- security_test.py
|
|-- .gitignore
|-- README.md
```

## Requirements

- Python 3.12 or compatible Python 3 version.
- Visual Studio Code (recommended).
- An AI agent environment that supports custom Agent Skills.

No external Python packages are required.

## Installation

Clone the repository:

```bash
git clone https://github.com/Nuraykynabay/SDS407_Final_Project.git
cd SDS407_Final_Project
```

Create a virtual environment:

```powershell
py -3.12 -m venv .venv
```

## How to Run

Open the project folder in Visual Studio Code and use the integrated terminal.

### Test with valid input

```powershell
.\.venv\Scripts\python.exe scripts/verifier.py tests/sample_valid.json
```

Expected result: `PASS` (exit code 0).

### Test with mismatched total

```powershell
.\.venv\Scripts\python.exe scripts/verifier.py tests/sample_invalid.json
```

Expected result: `FAIL` (exit code 1).

### Run security tests

```powershell
.\.venv\Scripts\python.exe tests/security_test.py
```

The security test script checks input validation, path traversal, external file access, unsafe filenames, missing files, incorrect file extensions, and invalid JSON.

## How the Verification Works

1. The script receives a JSON input file.
2. It validates the input file path and ensures that the file is inside the project workspace.
3. It checks whether the required data and fields are present.
4. It validates monetary amounts using `Decimal`.
5. It calculates the total of individual items.
6. It compares the calculated total with the expected total.
7. It reports the verification result and difference.

## Agent Skill

The project includes a custom Agent Skill:

`document-evidence-sum-verifier`

Location:

`.github/skills/document-evidence-sum-verifier/SKILL.md`

The Skill instructs the AI agent to:

- Use the Python verification script.
- Follow the documented validation rules.
- Execute the helper script using the project environment.
- Report actual execution results.
- Avoid claiming that original document evidence has been independently verified when it has not.

## Testing

The project includes the following test files:

- `sample_valid.json` – tests successful verification when calculated and expected totals match.
- `sample_invalid.json` – tests a mismatched expected total.
- `security_test.py` – tests security-related input validation and file path restrictions.

### Test Results

The two sample JSON files produced the expected results:

| Test Case | Calculated Total | Expected Total | Difference | Result | Exit Code |
|---|---:|---:|---:|---|---:|
| Valid input | 450.00 | 450.00 | 0.00 | PASS | 0 |
| Mismatched total | 450.00 | 500.00 | -50.00 | FAIL | 1 |

### Security Testing

The security test script previously completed successfully:

**14/14 tests passed.**

The tests cover:

- Valid input.
- Path traversal attempts using an existing external file.
- Access to files outside the workspace.
- Unsafe and reserved filenames.
- Missing input files.
- Incorrect file extensions.
- Invalid JSON syntax.

### Agent Integration Testing

The custom `document-evidence-sum-verifier` Skill was tested through an AI coding agent.

The agent successfully:

- Located and read the `SKILL.md` instructions.
- Located the Python helper script and JSON input files.
- Followed the documented workflow.
- Executed the helper script using the project's virtual environment.
- Reported the actual terminal output and exit codes.

## Limitations

The verifier checks the information supplied in the JSON file. It does not independently inspect the original PDF documents or confirm that extracted evidence is authentic.

The source information is treated as metadata and is not independently verified against the original documents.

## Author

**Project:** Document Evidence & Sum Verifier

**Course:** SDS407
