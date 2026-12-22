
import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

print("PyMuPDF version:", pymupdf.VersionBind)

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[2]  # Page 3 of the PDF

    if not hasattr(page, "find_tables"):
        print("Table detection is not supported in this PyMuPDF version.")
    else:
        result = page.find_tables()

        print("Tables found:", len(result.tables))

        for index, table in enumerate(result.tables, start=1):
            print(f"\n--- Table {index} ---")
            print("Rows:", table.row_count)
            print("Columns:", table.col_count)

            extracted_data = table.extract()

            for row in extracted_data:
                print(row)
