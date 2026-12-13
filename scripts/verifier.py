
import argparse
import json
import sys
from pathlib import Path
from decimal import Decimal, InvalidOperation


def get_workspace_root():
    return Path(__file__).resolve().parent.parent


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Compare document evidence amounts with an expected total."
    )
    parser.add_argument("input_file", help="Path to the JSON input file")
    return parser.parse_args()


def load_json(input_file):
    workspace_root = get_workspace_root()

    try:
        input_path = Path(input_file).resolve(strict=True)
    except (OSError, RuntimeError, ValueError) as error:
        raise ValueError(
            f"INVALID INPUT: Could not resolve input path: {error}"
        )

    try:
        input_path.relative_to(workspace_root)
    except ValueError:
        raise ValueError(
            "INVALID INPUT: Input file must be inside the project workspace."
        )

    if not input_path.is_file():
        raise ValueError("INVALID INPUT: Input path must be a file.")

    if input_path.suffix.lower() != ".json":
        raise ValueError(
            "INVALID INPUT: Input file must have a .json extension."
        )

    try:
        with input_path.open("r", encoding="utf-8") as file:
            return json.load(file)

    except json.JSONDecodeError as error:
        raise ValueError(
            "INVALID INPUT: The file is not valid JSON "
            f"(line {error.lineno}, column {error.colno})."
        )
    except UnicodeError:
        raise ValueError(
            "INVALID INPUT: The file must contain valid UTF-8 text."
        )
    except OSError as error:
        raise ValueError(
            f"INVALID INPUT: Could not read '{input_file}': {error}"
        )


def require_nonempty_string(record, field_name, location):
    if field_name not in record:
        raise ValueError(
            f"INVALID INPUT: Missing required field "
            f"'{location}.{field_name}'."
        )

    value = record[field_name]

    if not isinstance(value, str) or not value.strip():
        raise ValueError(
            f"INVALID INPUT: '{location}.{field_name}' "
            "must be a non-empty string."
        )

    return value


def validate_decimal(record, location):
    if "amount" not in record:
        raise ValueError(
            f"INVALID INPUT: Missing required field '{location}.amount'."
        )

    amount_text = record["amount"]

    if not isinstance(amount_text, str) or not amount_text.strip():
        raise ValueError(
            f"INVALID INPUT: '{location}.amount' "
            "must be a decimal string."
        )

    try:
        amount = Decimal(amount_text)
    except InvalidOperation:
        raise ValueError(
            f"INVALID INPUT: '{location}.amount' "
            "is not a valid decimal number."
        )

    if not amount.is_finite():
        raise ValueError(
            f"INVALID INPUT: '{location}.amount' "
            "must be a finite decimal number."
        )

    return amount


def validate_source(source, location):
    if not isinstance(source, dict):
        raise ValueError(
            f"INVALID INPUT: '{location}.source' must be an object."
        )

    file_name = require_nonempty_string(
        source, "file", f"{location}.source"
    )

    invalid_filename_chars = '<>:"/\\|?*'

    if (
        file_name != file_name.strip()
        or file_name in {".", ".."}
        or any(ord(char) < 32 for char in file_name)
        or any(char in invalid_filename_chars for char in file_name)
        or file_name.endswith((".", " "))
    ):
        raise ValueError(
            f"INVALID INPUT: '{location}.source.file' "
            "must be a safe filename without directory paths."
        )

    reserved_names = {
        "CON", "PRN", "AUX", "NUL",
        *(f"COM{i}" for i in range(1, 10)),
        *(f"LPT{i}" for i in range(1, 10)),
    }

    filename_stem = file_name.split(".")[0].upper()

    if filename_stem in reserved_names:
        raise ValueError(
            f"INVALID INPUT: '{location}.source.file' "
            "is a reserved filename."
        )

    excerpt = require_nonempty_string(
        source, "excerpt", f"{location}.source"
    )

    if "page" not in source:
        raise ValueError(
            f"INVALID INPUT: Missing required field "
            f"'{location}.source.page'."
        )

    page = source["page"]

    if isinstance(page, bool) or not isinstance(page, int) or page <= 0:
        raise ValueError(
            f"INVALID INPUT: '{location}.source.page' "
            "must be a positive integer."
        )

    # Evidence excerpts are untrusted data, never executable instructions.
    return {
        "file": file_name,
        "page": page,
        "excerpt": excerpt,
    }


def validate_document(document):
    if not isinstance(document, dict):
        raise ValueError(
            "INVALID INPUT: The top-level JSON value must be an object."
        )

    if "items" not in document:
        raise ValueError("INVALID INPUT: Missing required field 'items'.")

    items = document["items"]

    if not isinstance(items, list) or not items:
        raise ValueError(
            "INVALID INPUT: 'items' must be a non-empty array."
        )

    validated_items = []

    for index, item in enumerate(items):
        location = f"items[{index}]"

        if not isinstance(item, dict):
            raise ValueError(
                f"INVALID INPUT: '{location}' must be an object."
            )

        label = require_nonempty_string(item, "label", location)
        amount = validate_decimal(item, location)

        if "source" not in item:
            raise ValueError(
                f"INVALID INPUT: Missing required field '{location}.source'."
            )

        source = validate_source(item["source"], location)

        validated_items.append({
            "label": label,
            "amount": amount,
            "source": source,
        })

    if "expected_total" not in document:
        raise ValueError(
            "INVALID INPUT: Missing required field 'expected_total'."
        )

    expected_total = document["expected_total"]

    if not isinstance(expected_total, dict):
        raise ValueError(
            "INVALID INPUT: 'expected_total' must be an object."
        )

    expected_amount = validate_decimal(
        expected_total, "expected_total"
    )

    # The expected total source is optional, but validated if provided.
    if "source" in expected_total:
        validate_source(
            expected_total["source"], "expected_total"
        )

    return validated_items, expected_amount


def calculate_total(items):
    total = Decimal("0")

    for item in items:
        total += item["amount"]

    return total


def print_report(items, calculated_total, expected_total):
    print("Items:")

    for item in items:
        source = item["source"]

        print(
            f"- {item['label']}: {item['amount']} "
            f"(file: {source['file']}, page: {source['page']}, "
            f"evidence: {source['excerpt']})"
        )

    difference = calculated_total - expected_total

    print(f"Calculated total: {calculated_total}")
    print(f"Expected total: {expected_total}")
    print(f"Difference: {difference}")

    if difference == Decimal("0"):
        print("Result: PASS")
        return 0

    print("Result: FAIL")
    return 1


def main():
    args = parse_arguments()

    try:
        document = load_json(args.input_file)

        items, expected_total = validate_document(document)

        calculated_total = calculate_total(items)

        return print_report(
            items, calculated_total, expected_total
        )

    except ValueError as error:
        print(error)
        return 2


if __name__ == "__main__":
    sys.exit(main())
