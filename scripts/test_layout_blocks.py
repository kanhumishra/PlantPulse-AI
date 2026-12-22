from collections import Counter

from app.ingestion.document_loader import PDFLoader

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

loader = PDFLoader()
result = loader.load(PDF_PATH)

counts = Counter()

for page_index, page in enumerate(result.pages):

    for block in page.blocks:

        text = " ".join(block.text.split()).lower()

        if "back to content" in text:
            counts[text] += 1
            print(
                f"Page {page_index + 1}: "
                f"{repr(block.text)}"
            )

print("\nOCCURRENCE COUNTS:")
print(counts)