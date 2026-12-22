import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[23]
    table = page.find_tables().tables[0]

    words = page.get_text("words", sort=True)

    for row_index in [1, 2]:
        cells = table.rows[row_index].cells

        row_y0 = min(cell[1] for cell in cells if cell)
        row_y1 = max(cell[3] for cell in cells if cell)

        print(f"\nROW {row_index}")
        print("-" * 80)

        row_words = [
            word for word in words
            if word[3] > row_y0
            and word[1] < row_y1
            and word[0] >= table.bbox[0]
            and word[2] <= table.bbox[2]
        ]

        for word in sorted(row_words, key=lambda w: (round(w[1], 1), w[0])):
            x0, y0, x1, y1, text = word[:5]

            print(
                f"Text: {text:<12} "
                f"X: {x0:.2f}-{x1:.2f} "
                f"Y: {y0:.2f}-{y1:.2f}"
            )