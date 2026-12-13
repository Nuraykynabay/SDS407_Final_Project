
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


def run_test(name, input_path, expected_code):
    result = subprocess.run(
        [PYTHON, str(VERIFIER), str(input_path)],
        capture_output=True,
        text=True
    )

    passed = result.returncode == expected_code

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

    def check(name, path, code):
        nonlocal passed, total
        total += 1
        if run_test(name, path, code):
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

        # 2. Path traversal
        check(
            "Path traversal",
            ROOT / ".." / "outside.json",
            2
        )

        # 3. External file access
        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".json",
            encoding="utf-8",
            delete=False
        ) as external:
            external.write(json.dumps(BASE_DOCUMENT))
            external_path = Path(external.name)

        try:
            check("External file access", external_path, 2)
        finally:
            external_path.unlink(missing_ok=True)

        # 4. Dangerous filenames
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

        # 5. Missing file
        check(
            "Missing input file",
            temp_dir / "does_not_exist.json",
            2
        )

        # 6. Wrong extension
        wrong_extension = temp_dir / "input.txt"
        wrong_extension.write_text("{}", encoding="utf-8")
        check("Wrong file extension", wrong_extension, 2)

        # 7. Invalid JSON
        invalid_json = temp_dir / "invalid.json"
        invalid_json.write_text("{invalid json", encoding="utf-8")
        check("Invalid JSON syntax", invalid_json, 2)

    print("\nSecurity test summary:")
    print(f"Passed: {passed}/{total}")
    print(f"Failed: {total - passed}/{total}")

    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
