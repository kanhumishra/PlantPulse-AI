
import pymupdf

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[3]

    tables = page.find_tables().tables
    print("Tables found:", len(tables))

    table = tables[1]
    print("Table bbox:", table.bbox)

    drawings = page.get_drawings()
    print("Total drawings:", len(drawings))

    line_count = 0

    for drawing in drawings:
        for item in drawing["items"]:

            if item[0] == "l":
                p1, p2 = item[1], item[2]

                if abs(p1.y - p2.y) < 1:
                    line_count += 1
                    print(
                        f"Horizontal line: "
                        f"Y={p1.y:.2f}, "
                        f"X={p1.x:.2f} to {p2.x:.2f}"
                    )

            elif item[0] == "re":
                rect = item[1]
                print("Rectangle:", rect)

    print("Horizontal lines found:", line_count)
