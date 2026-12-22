
import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

# PDF page number (1-based), table index (1-based)
TEST_CASES = [
    (3, 1, "Actual data table"),
    (7, 1, "Layout / paragraph"),
    (8, 2, "Actual data table"),
]


def inspect_table(page_number, table_number, expected_type):
    with pymupdf.open(PDF_PATH) as pdf:
        page = pdf[page_number - 1]

        tables = page.find_tables().tables
        table = tables[table_number - 1]
        row_count = table.row_count
        col_count = table.col_count
        extracted_data = table.extract()
        if page_number == 7:
            print("\nPAGE 7 EXTRACTED ROW CONTENT")

            for index, row in enumerate(extracted_data):
                print(f"\nRow {index}:")

                for col_index, cell in enumerate(row):
                    if cell and cell.strip():
                        print(f"  Column {col_index}: {cell.strip()}")
        print("\nROW-WISE CELL DISTRIBUTION")

        for index, row in enumerate(extracted_data):
            filled_cells = [
                cell for cell in row
                if cell and cell.strip()
            ]

            print(
                f"Row {index}: "
                f"{len(filled_cells)} / {col_count} populated cells"
            )
        row_count = table.row_count
        col_count = table.col_count

        non_empty_cells = 0
        rows_with_multiple_cells = 0

        for row in extracted_data:
            filled_cells = [
                cell for cell in row
                if cell and cell.strip()
            ]

            non_empty_cells += len(filled_cells)

            if len(filled_cells) > 1:
                rows_with_multiple_cells += 1

        print("\n" + "=" * 55)
        print(f"PAGE: {page_number}")
        print(f"TABLE: {table_number}")
        print(f"EXPECTED TYPE: {expected_type}")
        print("=" * 55)

        print(f"Rows: {row_count}")
        print(f"Columns: {col_count}")
        print(f"Non-empty cells: {non_empty_cells}")
        print(
            f"Rows with multiple non-empty cells: "
            f"{rows_with_multiple_cells}"
        )


if __name__ == "__main__":
    for page_number, table_number, expected_type in TEST_CASES:
        inspect_table(page_number, table_number, expected_type)
