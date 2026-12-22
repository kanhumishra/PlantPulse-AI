
from app.ingestion.document_loader import PDFLoader
from collections import defaultdict
from app.ingestion.text_cleaner import TextCleaner
PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"

loader = PDFLoader()
result = loader.load(PDF_PATH)

# Store candidate blocks and the pages where they appear
candidates = defaultdict(list)

print("Document ID:", result.document_id)
print("Total pages:", result.total_pages)


# 1. Inspect the first page
page = result.pages[0]

print("\nPage dimensions:")
print("Width:", page.metadata["page_width"])
print("Height:", page.metadata["page_height"])

print("\nFirst 5 text blocks:")

for block in page.blocks[:5]:
    print("\nText:", block.text)
    print("Coordinates:", block.bbox)
    print("Block number:", block.block_number)
    print("Block type:", block.block_type)


# 2. Display extraction warnings
print("\nWarnings:")

for warning in result.warnings:
    print(warning)


# 3. Identify header/footer candidates across ALL pages
for page in result.pages:

    height = page.metadata["page_height"]
    page_number = page.metadata["page_number"]

    for block in page.blocks:

        y0 = block.bbox[1]
        y1 = block.bbox[3]

        if y1 <= height * 0.10:
            region = "TOP"

        elif y0 >= height * 0.90:
            region = "BOTTOM"

        else:
            continue

        # Normalize whitespace for consistent comparison
        text = " ".join(block.text.split())

        if text:
            candidates[(region, text)].append(page_number)


# 4. Display repeated candidates
print("\n\nREPEATED HEADER / FOOTER CANDIDATES")

for (region, text), page_numbers in sorted(candidates.items()):

    print("\nRegion:", region)
    print("Text:", text)
    print("Occurrences:", len(page_numbers))
    print("Pages:", page_numbers)

# 5. Test coordinate-aware cleaning

print("\n\nTESTING LAYOUT-AWARE CLEANING")

cleaner = TextCleaner()

cleaned_pages = cleaner.remove_repeated_layout_blocks(
    result.pages
)

print("Original pages:", len(result.pages))
print("Cleaned pages:", len(cleaned_pages))

# Compare original and cleaned blocks
original_block_count = sum(
    len(page.blocks) for page in result.pages
)

cleaned_block_count = sum(
    len(page.blocks) for page in cleaned_pages
)

print("Original blocks:", original_block_count)
print("Remaining blocks:", cleaned_block_count)
print("Removed blocks:", original_block_count - cleaned_block_count)


# Inspect selected pages
for page_number in [2, 3, 9]:

    original = result.pages[page_number - 1]
    cleaned = cleaned_pages[page_number - 1]

    print(f"\n--- Page {page_number} ---")

    print("Remaining blocks:")

    for block in cleaned.blocks:
        print(block.text.replace("\n", " | "))
print("\n\nTESTING TEXT SYNCHRONIZATION")

for page_number in [2, 3, 9]:

    page = cleaned_pages[page_number - 1]

    print(f"\n--- Page {page_number} ---")
    print(page.text[:1000])


print("\nTESTING CLEANER VALIDATION")

# Page 2: repeated layout content should be removed
page2 = cleaned_pages[1]
assert "June 1999" not in page2.text
assert "Back to Content" not in page2.text

# Page 3: technical specifications should remain
page3 = cleaned_pages[2]
assert "TYPICAL CHARACTERISTICS" in page3.text
assert "displacement" in page3.text.lower()
assert "pressure" in page3.text.lower()

# Page 9: safety information must remain
page9 = cleaned_pages[8]
assert "system relief valves are recommended" in page9.text.lower()

print("All cleaner validation checks passed!")