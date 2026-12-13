import argparse
import json
import sys
from decimal import Decimal, InvalidOperation


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Compare document evidence amounts with an expected total."
    )
    parser.add_argument("input_file", help="Path to the JSON input file")
    return parser.parse_args()


def load_json(input_file):
    try:
        with open(input_file, "r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError as error:
        raise ValueError(
            "INVALID INPUT: The file is not valid JSON "
            f"(line {error.lineno}, column {error.colno})."
        )
    except OSError as error:
        raise ValueError(f"INVALID INPUT: Could not read '{input_file}': {error}")


def require_nonempty_string(record, field_name, location):
    if field_name not in record:
        raise ValueError(f"INVALID INPUT: Missing required field '{location}.{field_name}'.")

    value = record[field_name]
    if not isinstance(value, str) or not value.strip():
        raise ValueError(
            f"INVALID INPUT: '{location}.{field_name}' must be a non-empty string."
        )
    return value


def validate_decimal(record, location):
    if "amount" not in record:
        raise ValueError(f"INVALID INPUT: Missing required field '{location}.amount'.")

    amount_text = record["amount"]
    if not isinstance(amount_text, str) or not amount_text.strip():
        raise ValueError(
            f"INVALID INPUT: '{location}.amount' must be a decimal string."
        )

    try:
        amount = Decimal(amount_text)
    except InvalidOperation:
        raise ValueError(
            f"INVALID INPUT: '{location}.amount' is not a valid decimal number."
        )

    if not amount.is_finite():
        raise ValueError(
            f"INVALID INPUT: '{location}.amount' must be a finite decimal number."
        )
    return amount


def validate_source(source, location):
    if not isinstance(source, dict):
        raise ValueError(
            f"INVALID INPUT: '{location}.source' must be an object."
        )

    file_name = require_nonempty_string(source, "file", f"{location}.source")
    excerpt = require_nonempty_string(source, "excerpt", f"{location}.source")

    if "page" not in source:
        raise ValueError(
            f"INVALID INPUT: Missing required field '{location}.source.page'."
        )
    page = source["page"]
    if isinstance(page, bool) or not isinstance(page, int) or page <= 0:
        raise ValueError(
            f"INVALID INPUT: '{location}.source.page' must be a positive integer."
        )

    return {"file": file_name, "page": page, "excerpt": excerpt}


def validate_document(document):
    if not isinstance(document, dict):
        raise ValueError("INVALID INPUT: The top-level JSON value must be an object.")

    if "items" not in document:
        raise ValueError("INVALID INPUT: Missing required field 'items'.")
    items = document["items"]
    if not isinstance(items, list) or not items:
        raise ValueError("INVALID INPUT: 'items' must be a non-empty array.")

    validated_items = []
    for index, item in enumerate(items):
        location = f"items[{index}]"
        if not isinstance(item, dict):
            raise ValueError(f"INVALID INPUT: '{location}' must be an object.")

        label = require_nonempty_string(item, "label", location)
        amount = validate_decimal(item, location)

        if "source" not in item:
            raise ValueError(f"INVALID INPUT: Missing required field '{location}.source'.")
        source = validate_source(item["source"], location)

        validated_items.append({
            "label": label,
            "amount": amount,
            "source": source,
        })

    if "expected_total" not in document:
        raise ValueError("INVALID INPUT: Missing required field 'expected_total'.")
    expected_total = document["expected_total"]
    if not isinstance(expected_total, dict):
        raise ValueError("INVALID INPUT: 'expected_total' must be an object.")

    expected_amount = validate_decimal(expected_total, "expected_total")
    if "source" not in expected_total:
        raise ValueError(
            "INVALID INPUT: Missing required field 'expected_total.source'."
        )
    expected_source = validate_source(
        expected_total["source"], "expected_total"
    )

    return validated_items, expected_amount, expected_source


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
        items, expected_total, _ = validate_document(document)
        calculated_total = calculate_total(items)
        return print_report(items, calculated_total, expected_total)
    except ValueError as error:
        print(error)
        return 2


if __name__ == "__main__":
    sys.exit(main())
