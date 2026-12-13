
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
VERIFIER = ROOT / "scripts" / "verifier.py"
PYTHON = sys.executable

BASE_DOCUMENT = {
    "items": [
        {
            "label": "Services",
            "amount": "200.00",
            "source": {
                "file": "invoice.pdf",
                "page": 1,
                "excerpt": "Services subtotal: 200.00"
            }
        }
    ],
    "expected_total": {
        "amount": "200.00"
    }
}


def run_test(name, input_path, expected_code, expected_text=None):
    result = subprocess.run(
        [PYTHON, str(VERIFIER), str(input_path)],
        capture_output=True,
        text=True,
        cwd=ROOT
    )

    output = result.stdout + result.stderr

    passed = result.returncode == expected_code

    if expected_text is not None:
        passed = passed and expected_text in output

    print(
        f"[{'PASS' if passed else 'FAIL'}] {name} "
        f"(exit code: {result.returncode})"
    )

    if not passed:
        print(result.stdout)
        print(result.stderr)

    return passed


def main():
    passed = 0
    total = 0

    def check(name, path, code, expected_text=None):
        nonlocal passed, total

        total += 1

        if run_test(name, path, code, expected_text):
            passed += 1

    with tempfile.TemporaryDirectory(dir=ROOT) as temp:
        temp_dir = Path(temp)

        # 1. Valid JSON
        valid = temp_dir / "valid.json"
        valid.write_text(
            json.dumps(BASE_DOCUMENT),
            encoding="utf-8"
        )

        check("Valid JSON", valid, 0)

        # 2. Create an existing JSON file outside the workspace.
        with tempfile.TemporaryDirectory(dir=ROOT.parent) as external_temp:
            external_dir = Path(external_temp)
            external_path = external_dir / "outside.json"

            external_path.write_text(
                json.dumps(BASE_DOCUMENT),
                encoding="utf-8"
            )

            # 3. Path traversal using a relative path.
            traversal_path = (
                Path("..") / external_dir.name / external_path.name
            )

            check(
                "Path traversal to existing external file",
                traversal_path,
                2,
                "Input file must be inside the project workspace."
            )

            # 4. External file access using an absolute path.
            check(
                "External file access",
                external_path,
                2,
                "Input file must be inside the project workspace."
            )

        # 5-12. Dangerous filenames
        dangerous_names = [
            "../invoice.pdf",
            "..",
            "CON",
            "NUL.txt",
            "COM1.pdf",
            "folder/invoice.pdf",
            "invoice?.pdf",
            "invoice.pdf."
        ]

        for filename in dangerous_names:
            document = json.loads(json.dumps(BASE_DOCUMENT))
            document["items"][0]["source"]["file"] = filename

            test_file = temp_dir / "dangerous.json"
            test_file.write_text(
                json.dumps(document),
                encoding="utf-8"
            )

            check(
                f"Dangerous filename: {filename}",
                test_file,
                2
            )

        # 13. Missing input file
        check(
            "Missing input file",
            temp_dir / "does_not_exist.json",
            2
        )

        # 14. Wrong extension
        wrong_extension = temp_dir / "input.txt"
        wrong_extension.write_text("{}", encoding="utf-8")

        check(
            "Wrong file extension",
            wrong_extension,
            2
        )

        # 15. Invalid JSON
        invalid_json = temp_dir / "invalid.json"
        invalid_json.write_text(
            "{invalid json",
            encoding="utf-8"
        )

        check(
            "Invalid JSON syntax",
            invalid_json,
            2
        )

    print("\nSecurity test summary:")
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
