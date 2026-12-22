
import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

with pymupdf.open(PDF_PATH) as pdf:
    

    for page_index, page in enumerate(pdf):

        result = page.find_tables()

        for table_index, table in enumerate(
            result.tables, start=1
        ):

            print("\n" + "=" * 60)
            print(f"PAGE: {page_index + 1}")
            print(f"TABLE: {table_index}")
            print(
                f"SIZE: {table.row_count} x "
                f"{table.col_count}"
            )

            extracted = table.extract()

            for row_index, row in enumerate(extracted):
                print(f"Row {row_index}: {row}")
