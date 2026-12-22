
import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

COLUMN_BOUNDARIES = [
    58.20, 75.14, 118.67, 125.04,
    215.80, 284.81, 370.20, 456.39, 508.95
]

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[3]

    # Detect horizontal separators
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

    words = page.get_text("words")

    print("TABLE RECONSTRUCTION")
    print("=" * 70)

    # Process each logical group exactly once
    for group_index in range(len(separator_ys) - 1):

        top = separator_ys[group_index]
        bottom = separator_ys[group_index + 1]

        group_words = [
            word for word in words
            if top < (word[1] + word[3]) / 2 < bottom
            and 58 <= (word[0] + word[2]) / 2 <= 509
        ]

        # Sort words by vertical center
        group_words.sort(
            key=lambda word: (word[1] + word[3]) / 2
        )

        # Cluster words into horizontal lines
        text_lines = []

        for word in group_words:
            y_center = (word[1] + word[3]) / 2

            matching_line = None

            for line in text_lines:
                if abs(line["y"] - y_center) <= 3:
                    matching_line = line
                    break

            if matching_line is None:
                text_lines.append({
                    "y": y_center,
                    "words": [word]
                })
            else:
                matching_line["words"].append(word)

        print(
            f"\nGROUP {group_index + 1}: "
            f"Y={top} to {bottom}"
        )

        for line in text_lines:
            line_words = sorted(
                line["words"],
                key=lambda word: word[0]
            )

            print(f"\n  Y={line['y']:.2f}")

            for col_index in range(
                len(COLUMN_BOUNDARIES) - 1
            ):
                x_start = COLUMN_BOUNDARIES[col_index]
                x_end = COLUMN_BOUNDARIES[col_index + 1]

                column_text = [
                    word[4]
                    for word in line_words
                    if (
                        x_start
                        <= (word[0] + word[2]) / 2
                        < x_end
                    )
                ]

                if column_text:
                    print(
                        f"    Column {col_index}: "
                        f"{' '.join(column_text)}"
                    )
