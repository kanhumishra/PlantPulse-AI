
from pathlib import Path

from app.ingestion.document_loader import PDFLoader
from app.ingestion.table_extractor import TableExtractor


PDF_PATH = Path(
    "data/raw/SINAMICS_G120P_Cabinet_en-US.pdf"
)

OUTPUT_PATH = Path(
    "data/processed/table_quality_samples.txt"
)

SELECTED_PAGES = [31, 75, 509]


def main():

    if not PDF_PATH.exists():
        raise FileNotFoundError(PDF_PATH)

    # Get document ID
    loader = PDFLoader()
    result = loader.load(str(PDF_PATH))

    # Extract tables
    extractor = TableExtractor()

    tables = extractor.extract_tables(
        pdf_path=str(PDF_PATH),
        document_id=result.document_id
    )

    selected_tables = [
        table for table in tables
        if table.page_number in SELECTED_PAGES
    ]

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        for page_number in SELECTED_PAGES:

            page_tables = [
                table for table in selected_tables
                if table.page_number == page_number
            ]

            file.write("\n" + "=" * 80 + "\n")
            file.write(f"PAGE: {page_number}\n")
            file.write("=" * 80 + "\n")

            if not page_tables:
                file.write("No tables detected.\n")
                continue

            for table in page_tables:

                file.write(
                    f"\nTABLE NUMBER: {table.table_number}\n"
                )

                file.write(
                    f"Rows: {table.row_count}\n"
                )

                file.write(
                    f"Columns: {table.column_count}\n"
                )

                file.write(
                    f"BBox: {table.bbox}\n"
                )

                file.write("\nEXTRACTED ROWS:\n")

                for row_index, row in enumerate(table.rows):

                    file.write(
                        f"\nRow {row_index}: "
                        f"{repr(row)}\n"
                    )

                empty_cells = sum(
                    1
                    for row in table.rows
                    for cell in row
                    if cell is None or not str(cell).strip()
                )

                file.write(
                    f"\nEmpty cells: {empty_cells}\n"
                )

    print("TABLE INSPECTION COMPLETED")
    print(f"Tables inspected: {len(selected_tables)}")
    print(f"Output: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
