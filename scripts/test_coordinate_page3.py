
import pymupdf
from collections import defaultdict

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[3]

    table = page.find_tables().tables[1]
    words = page.get_text("words", sort=True)

    print("Table dimensions:", table.row_count, "x", table.col_count)

    for row_index, row in enumerate(table.rows):
        reconstructed_row = []

        for cell in row.cells:
            if cell is None:
                reconstructed_row.append("")
                continue

            x0, y0, x1, y1 = cell

            cell_words = []

            for word in words:
                wx0, wy0, wx1, wy1, text = word[:5]

                center_x = (wx0 + wx1) / 2
                center_y = (wy0 + wy1) / 2

                if (
                    x0 <= center_x <= x1
                    and y0 <= center_y <= y1
                ):
                    cell_words.append(word)

            lines = defaultdict(list)

            for word in cell_words:
                lines[round(word[1], 1)].append(word)

            cell_lines = []

            for line_y in sorted(lines):
                line_words = sorted(
                    lines[line_y],
                    key=lambda word: word[0]
                )

                cell_lines.append(
                    " ".join(word[4] for word in line_words)
                )

            reconstructed_row.append("\n".join(cell_lines))

        print(f"\nRow {row_index}:")
        print(reconstructed_row)
