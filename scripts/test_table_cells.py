import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[23]  # Page 24

    result = page.find_tables()
    table = result.tables[0]

    print(f"Table dimensions: {table.row_count} x {table.col_count}")
    print("-" * 80)

    for row_index, row in enumerate(table.rows):
        for col_index, cell in enumerate(row.cells):
            if cell is None:
                continue

            text = table.extract()[row_index][col_index]

            print(
                f"Row: {row_index}, "
                f"Column: {col_index}, "
                f"Text: {repr(text)}, "
                f"BBox: {cell}"
            )
        print("-" * 80)