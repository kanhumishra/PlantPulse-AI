
import pymupdf
from collections import defaultdict

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[3]
    table = page.find_tables().tables[1]

    print("\nTABLE COLUMN COORDINATES")

    for col_index in range(table.col_count):
        cell = table.rows[2].cells[col_index]

        if cell:
            print(
                f"Column {col_index}: "
                f"X={cell[0]:.2f} to {cell[2]:.2f}"
            )
    # Detect horizontal separator lines
    separator_ys = []

    for drawing in page.get_drawings():
        for item in drawing["items"]:
            if item[0] == "l":
                p1, p2 = item[1], item[2]

                if (
                    abs(p1.y - p2.y) < 1
                    and abs(p2.x - p1.x) > 300
                    and 370 < p1.y < 760
                ):
                    separator_ys.append(round(p1.y, 2))

    separator_ys = sorted(set(separator_ys))

    print("Detected separators:", separator_ys)

    words = page.get_text("words", sort=True)

    # Header ends at the second separator.
    
# Use every detected separator
group_boundaries = separator_ys

print("\nLOGICAL TABLE GROUPS")
print("=" * 80)

for group_index in range(len(group_boundaries) - 1):
    top = group_boundaries[group_index]
    bottom = group_boundaries[group_index + 1]

    group_words = [
        word for word in words
        if top < (word[1] + word[3]) / 2 < bottom
        and 55 < word[0] < 550
    ]

    lines = defaultdict(list)

    for word in group_words:
        lines[round(word[1], 1)].append(word)

    print(f"\nGROUP {group_index + 1}: Y={top} to {bottom}")

    for line_y in sorted(lines):
        line_words = sorted(lines[line_y], key=lambda w: w[0])
        print(" ".join(word[4] for word in line_words))
