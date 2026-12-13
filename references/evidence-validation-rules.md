
# Evidence Validation Rules

## 1. Purpose

These rules guide the coding agent when reviewing document evidence and preparing structured JSON input for the verifier.

## 2. Source Identification

Every extracted amount must have:
- Original document filename.
- Page number.
- Exact supporting text excerpt.

Never invent source information.

## 3. Evidence Accuracy

- Record amounts exactly as shown in the source.
- Preserve the original decimal precision.
- Do not assume missing digits.
- Do not use unrelated text as supporting evidence.
- Keep each amount connected to its original source.

## 4. Missing or Unreadable Evidence

If an amount cannot be read or is missing, report it as:

NOT VISIBLE

Do not guess or estimate the amount.

Do not submit an unreadable amount as a valid decimal value to the current verifier. The current script requires every amount to be a valid decimal string.

## 5. Arithmetic Verification

- Add all validated item amounts.
- Compare the calculated sum with the expected total.
- Calculate the difference:

  Difference = Calculated Total - Expected Total

- Report PASS when both totals match.
- Report FAIL when they differ.

## 6. Source Verification Limitations

The current Python verifier validates JSON data and performs arithmetic checks.

It does not independently:
- Extract text from PDF files.
- Inspect PDF page images.
- Verify that excerpts appear in the original documents.
- Authenticate source documents.

These checks must be performed separately by the coding agent or a human reviewer.

## 7. Integrity Rules

Never fabricate evidence, silently change amounts, or hide missing information.

Always distinguish between verified information, unreadable evidence and information that has not been checked.
