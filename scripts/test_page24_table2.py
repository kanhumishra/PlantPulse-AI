import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[24]

    table = page.find_tables().tables[0]

    print("TABLE:", table.row_count, "x", table.col_count)

    for row_index, row in enumerate(table.rows):
        print(f"\nROW {row_index}")

        for col_index, cell in enumerate(row.cells):
            if cell is None:
                continue

            x0, y0, x1, y1 = cell

            print(
                f"Column {col_index}: "
                f"X={x0:.2f}-{x1:.2f}, "
                f"Y={y0:.2f}-{y1:.2f}"
            )