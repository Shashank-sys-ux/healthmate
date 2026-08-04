"""
services/report_service.py
--------------------------
This service turns raw OCR text into a simple, structured summary.

IMPORTANT:
  - This uses ONLY plain Python text processing. No OpenAI/Gemini/Claude, no
    API keys, no internet. The whole project runs locally.
  - It does NOT diagnose, interpret, or invent values. It only tries to
    recognise lines that look like "Test name : value unit (reference range)".
  - If it cannot confidently find structured rows, it falls back to returning
    a cleaned, shortened version of the text.

This is "document summarization and structured information extraction",
NOT medical advice.
"""

import re

# A short disclaimer attached to every summary so it is always clear that this
# is informational only.
DISCLAIMER = (
    "This summary is generated automatically from the uploaded document for "
    "informational purposes only and is not medical advice."
)


def _clean_text(text):
    """Collapse extra whitespace and remove empty lines from OCR text."""
    lines = [line.strip() for line in text.splitlines()]
    non_empty = [line for line in lines if line]
    return non_empty


def _find_test_rows(lines):
    """
    Try to find lines that look like a medical test result.

    We look for a common pattern:
        <Test Name> <number> <optional unit> <optional reference range>

    Example lines this can detect:
        Hemoglobin 13.5 g/dL (13.0 - 17.0)
        WBC: 7200 /uL
        Glucose - 95 mg/dL

    Returns a list of formatted strings. We do NOT judge whether a value is
    normal or abnormal; we only report what was read.
    """
    rows = []

    # Regex explanation (kept simple on purpose):
    #   group 1: the test name  -> letters, spaces, some symbols
    #   group 2: the value      -> a number (may have a decimal point)
    #   group 3: everything else after the number (units / ranges) - optional
    pattern = re.compile(
        r"^([A-Za-z][A-Za-z0-9\s/().%-]{1,40}?)"   # test name
        r"[\s:=-]+"                                  # separator (: = - or space)
        r"(\d+(?:\.\d+)?)"                            # numeric value
        r"\s*(.*)$"                                   # rest: unit + range
    )

    for line in lines:
        match = pattern.match(line)
        if match:
            name = match.group(1).strip(" :=-")
            value = match.group(2).strip()
            rest = match.group(3).strip()

            # Build a clean, readable row.
            if rest:
                rows.append(f"{name}: {value} {rest}")
            else:
                rows.append(f"{name}: {value}")

    return rows


def generate_summary(extracted_text):
    """
    Build a structured summary string from the extracted OCR text.

    Returns a human-readable summary. If no structured rows are found, it
    returns a cleaned and shortened version of the original text instead.
    """
    # If OCR produced nothing, say so honestly.
    if not extracted_text or not extracted_text.strip():
        return (
            "No readable text could be extracted from this document.\n\n"
            + DISCLAIMER
        )

    lines = _clean_text(extracted_text)
    rows = _find_test_rows(lines)

    if rows:
        # We found structured-looking data: present it as a clean list.
        body = "Detected values:\n" + "\n".join(f"- {row}" for row in rows)
    else:
        # Fallback: return a cleaned, shortened preview of the text.
        preview_lines = lines[:10]  # first 10 non-empty lines only.
        body = "Document text preview:\n" + "\n".join(preview_lines)

    return f"{body}\n\n{DISCLAIMER}"
