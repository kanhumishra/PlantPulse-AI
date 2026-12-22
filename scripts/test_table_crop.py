
import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"
OUTPUT_PATH = "data/processed/page24_table1.png"

with pymupdf.open(PDF_PATH) as pdf:

    page = pdf[23]  # Page 24

    result = page.find_tables()
    table = result.tables[0]

    print("Table dimensions:", table.row_count, "x", table.col_count)
    print("Table bounding box:", table.bbox)

    clip = pymupdf.Rect(table.bbox)

    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(2, 2),
        clip=clip,
        alpha=False
    )

    pix.save(OUTPUT_PATH)

    print("Saved table image:", OUTPUT_PATH)
