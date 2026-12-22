
import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

with pymupdf.open(PDF_PATH) as pdf:

    total_tables = 0

    for page_index, page in enumerate(pdf):

        result = page.find_tables()
        tables = result.tables

        if tables:
            print(f"\nPage {page_index + 1}")
            print("Tables found:", len(tables))

            for table_index, table in enumerate(tables, start=1):
                print(
                    f"  Table {table_index}: "
                    f"{table.row_count} rows x "
                    f"{table.col_count} columns"
                )

                total_tables += 1

    print("\n-------------------------")
    print("Total pages:", len(pdf))
    print("Total tables detected:", total_tables)
