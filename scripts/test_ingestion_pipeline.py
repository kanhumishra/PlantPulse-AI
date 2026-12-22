
from app.ingestion.ingestion_pipeline import DocumentIngestionPipeline

PDF_PATH = "data/raw/SINAMICS_G120P_Cabinet_en-US.pdf"

pipeline = DocumentIngestionPipeline()

result = pipeline.ingest(PDF_PATH)
print("\nSELECTED PAGE TEXT")

for page_number in [1, 2, 3, 4, 5, 17, 18, 19, 526]:
    page = result.pages[page_number - 1]

    print(f"\n{'=' * 40}")
    print(f"PAGE: {page_number}")
    print(f"{'=' * 40}")
    print(page.text[:1500])
print("=" * 50)
print("DOCUMENT INGESTION RESULT")
print("=" * 50)

print("Document ID:", result.document_id)
print("Total pages:", result.total_pages)
print("Total text pages:", len(result.pages))
print("Total tables:", len(result.tables))
print("Warnings:", result.warnings)

print("\nFIRST PAGE TEXT:")
print(result.pages[0].text[:500])

print("\nFIRST TABLE:")
if result.tables:
    table = result.tables[0]

    print("Page:", table.page_number)
    print("Table:", table.table_number)
    print("Dimensions:", table.row_count, "x", table.column_count)

    for row in table.rows[:3]:
        print(row)
