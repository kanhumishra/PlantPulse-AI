
import json
import re
from collections import Counter
from pathlib import Path

from app.ingestion.ingestion_pipeline import DocumentIngestionPipeline


# ==========================================
# CONFIGURATION
# ==========================================

PDF_PATH = Path("data/raw/SINAMICS_G120P_Cabinet_en-US.pdf")
REPORT_PATH = Path("data/processed/extraction_report.json")

MIN_TEXT_LENGTH = 50

SAFETY_KEYWORDS = [
    "danger",
    "warning",
    "caution",
    "notice",
    "safety",
]


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def get_attribute(obj, possible_names, default=None):
    """Get an attribute or dictionary field using alternative names."""

    for name in possible_names:
        if isinstance(obj, dict) and name in obj:
            return obj[name]

        if hasattr(obj, name):
            return getattr(obj, name)

    return default


def get_table_data(table):
    """Extract table rows from different possible table structures."""

    data = get_attribute(
        table,
        ["data", "rows", "cells", "content"],
        []
    )

    if data is None:
        return []

    # Handle pandas DataFrame if the extractor returns one.
    if hasattr(data, "values") and hasattr(data, "columns"):
        return data.values.tolist()

    if hasattr(data, "tolist"):
        return data.tolist()

    return list(data)


def normalize_line(line):
    return " ".join(line.lower().split())


# ==========================================
# MAIN EVALUATION
# ==========================================

def evaluate_extraction():

    if not PDF_PATH.exists():
        raise FileNotFoundError(f"PDF not found: {PDF_PATH}")

    print("\nStarting PDF extraction evaluation...")

    pipeline = DocumentIngestionPipeline()
    result = pipeline.ingest(str(PDF_PATH))

    pages = result.pages
    tables = result.tables

    total_pages = len(pages)

    # ======================================
    # 1. DOCUMENT STATISTICS
    # ======================================

    text_pages = 0
    empty_pages = []
    short_pages = []
    total_characters = 0
    total_words = 0

    page_statistics = []

    for index, page in enumerate(pages, start=1):

        text = page.text or ""
        character_count = len(text)
        word_count = len(text.split())

        total_characters += character_count
        total_words += word_count

        if text.strip():
            text_pages += 1
        else:
            empty_pages.append(index)

        if 0 < character_count < MIN_TEXT_LENGTH:
            short_pages.append(index)

        page_statistics.append({
            "page_number": index,
            "characters": character_count,
            "words": word_count,
            "is_empty": not bool(text.strip()),
            "text_preview": text[:200]
        })

    # ======================================
    # 2. REPEATED HEADER / FOOTER ANALYSIS
    # ======================================

    line_frequency = Counter()

    for page in pages:

        lines = [
            normalize_line(line)
            for line in (page.text or "").splitlines()
            if line.strip()
        ]

        # Inspect first and last 3 non-empty lines.
        boundary_lines = lines[:3] + lines[-3:]

        # Count each line at most once per page.
        line_frequency.update(set(boundary_lines))

    repeated_lines = [
        {
            "line": line,
            "occurrences": count
        }
        for line, count in line_frequency.most_common(30)
        if count >= max(3, int(total_pages * 0.3))
    ]

    # ======================================
    # 3. TABLE ANALYSIS
    # ======================================

    table_statistics = []
    empty_tables = []
    suspicious_tables = []

    for index, table in enumerate(tables, start=1):

        data = get_table_data(table)

        row_count = len(data)

        column_count = max(
            (len(row) for row in data if isinstance(row, (list, tuple))),
            default=0
        )

        page_number = get_attribute(
            table,
            ["page_number", "page", "page_index"],
            None
        )

        non_empty_cells = sum(
            1
            for row in data
            if isinstance(row, (list, tuple))
            for cell in row
            if cell is not None and str(cell).strip()
        )

        total_cells = sum(
            len(row) for row in data
            if isinstance(row, (list, tuple))
        )

        if non_empty_cells == 0:
            empty_tables.append(index)

        if row_count < 2 or column_count < 2:
            suspicious_tables.append(index)

        table_statistics.append({
            "table_number": index,
            "page_number": page_number,
            "rows": row_count,
            "columns": column_count,
            "non_empty_cells": non_empty_cells,
            "total_cells": total_cells,
            "preview": data[:5]
        })

    # ======================================
    # 4. SAFETY CONTENT ANALYSIS
    # ======================================

    safety_pages = []

    for index, page in enumerate(pages, start=1):

        text = (page.text or "").lower()

        found_keywords = [
            keyword
            for keyword in SAFETY_KEYWORDS
            if keyword in text
        ]

        if found_keywords:
            safety_pages.append({
                "page_number": index,
                "keywords_found": found_keywords
            })

    # ======================================
    # 5. GENERATE REPORT
    # ======================================

    warnings = []

    if empty_pages:
        warnings.append(
            f"{len(empty_pages)} pages have no extracted text."
        )

    if short_pages:
        warnings.append(
            f"{len(short_pages)} pages have very little extracted text."
        )

    if empty_tables:
        warnings.append(
            f"{len(empty_tables)} tables contain no usable cells."
        )

    if suspicious_tables:
        warnings.append(
            f"{len(suspicious_tables)} tables have fewer than 2 rows or columns."
        )

    report = {
        "document_id": result.document_id,
        "file_name": PDF_PATH.name,

        "document_statistics": {
            "total_pages": total_pages,
            "pages_with_text": text_pages,
            "empty_pages": empty_pages,
            "short_pages": short_pages,
            "total_characters": total_characters,
            "total_words": total_words,
            "average_characters_per_page": (
                round(total_characters / total_pages, 2)
                if total_pages else 0
            )
        },

        "table_statistics": {
            "total_tables": len(tables),
            "empty_tables": empty_tables,
            "suspicious_tables": suspicious_tables,
            "tables": table_statistics
        },

        "repeated_boundary_lines": repeated_lines,

        "safety_content": {
            "pages_with_safety_keywords": safety_pages
        },

        "pipeline_warnings": result.warnings,
        "evaluation_warnings": warnings,

        "page_statistics": page_statistics
    }

    REPORT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with REPORT_PATH.open("w", encoding="utf-8") as file:
        json.dump(report, file, indent=4, ensure_ascii=False)

    # ======================================
    # 6. PRINT SUMMARY
    # ======================================

    print("\n" + "=" * 55)
    print("PDF EXTRACTION QUALITY REPORT")
    print("=" * 55)

    print(f"Document ID: {result.document_id}")
    print(f"Total pages: {total_pages}")
    print(f"Pages with text: {text_pages}")
    print(f"Empty pages: {len(empty_pages)}")
    print(f"Short pages: {len(short_pages)}")

    print(f"\nTotal characters: {total_characters}")
    print(f"Total words: {total_words}")

    print("\nTABLE STATISTICS")
    print(f"Total tables: {len(tables)}")
    print(f"Empty tables: {len(empty_tables)}")
    print(f"Suspicious tables: {len(suspicious_tables)}")

    print("\nREPEATED BOUNDARY LINES")

    for item in repeated_lines[:15]:
        print(
            f"{item['occurrences']} pages: {item['line']}"
        )

    print("\nSAFETY CONTENT")
    print(f"Pages containing safety keywords: {len(safety_pages)}")

    print("\nWARNINGS")

    for warning in warnings:
        print("-", warning)

    print("\nDetailed report saved to:", REPORT_PATH)


if __name__ == "__main__":
    evaluate_extraction()
