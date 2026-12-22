
import pymupdf
from pathlib import Path

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"
OUTPUT_PATH = "data/processed/page4_table_lines.png"

Path("data/processed").mkdir(parents=True, exist_ok=True)

with pymupdf.open(PDF_PATH) as pdf:
    page = pdf[3]

    drawings = page.get_drawings()

    for drawing in drawings:
        for item in drawing["items"]:
            if item[0] == "l":
                p1, p2 = item[1], item[2]

                if abs(p1.y - p2.y) < 1 and p1.x != p2.x:
                    shape = page.new_shape()
                    shape.draw_line(p1, p2)
                    shape.finish(
                        color=(1, 0, 0),
                        width=1.5
                    )
                    shape.commit()

    pix = page.get_pixmap(
        matrix=pymupdf.Matrix(2, 2),
        alpha=False
    )

    pix.save(OUTPUT_PATH)

    print("Saved:", OUTPUT_PATH)
