import pymupdf
from collections import defaultdict

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[24]
    table = page.find_tables().tables[0]

    words = page.get_text("words")

    print("RECONSTRUCTED TABLE")
    print("=" * 80)

    for row_index, row in enumerate(table.rows):
        print(f"\nROW {row_index}")

        for col_index, cell in enumerate(row.cells):
            if cell is None:
                continue

            x0, y0, x1, y1 = cell

            cell_words = []

            for word in words:
                wx0, wy0, wx1, wy1 = word[:4]

                center_x = (wx0 + wx1) / 2
                center_y = (wy0 + wy1) / 2

                if (
                    x0 <= center_x <= x1
                    and y0 <= center_y <= y1
                ):
                    cell_words.append(word)

            # Group words into lines
            lines = defaultdict(list)

            for word in cell_words:
                center_y = (word[1] + word[3]) / 2
                lines[round(center_y, 1)].append(word)

            cell_text = []

            for y in sorted(lines):
                line_words = sorted(
                    lines[y],
                    key=lambda w: w[0]
                )

                cell_text.append(
                    " ".join(word[4] for word in line_words)
                )

            print(
                f"Column {col_index}: "
                f"{' | '.join(cell_text)}"
            )