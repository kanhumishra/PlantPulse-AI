
from app.ingestion.pipeline import IngestionPipeline

pipeline = IngestionPipeline()

result = pipeline.process_pdf(
    "data/raw/1-AM-0009-PV-PVT.pdf"
)

print("Document ID:", result.document_id)
print("Total pages:", result.total_pages)

for page in result.pages:

    print("\n---------------------------")
    print("Page:", page.metadata["page_number"])
    print("Status:", page.metadata["extraction_status"])
    print("Text:")
    print(page.text)
