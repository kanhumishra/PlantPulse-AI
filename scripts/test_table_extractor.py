from app.ingestion.table_extractor import TableExtractor

PDF_PATH = "data/raw/1-AM-0009-PV-PVT.pdf"
DOCUMENT_ID = "fbc719f51e978c9b"

extractor = TableExtractor()

tables = extractor.extract_tables(
    pdf_path=PDF_PATH,
    document_id=DOCUMENT_ID
)

print("Total tables:", len(tables))

for table in tables:
    print("\n" + "=" * 50)
    print(f"Page: {table.page_number}")
    print(f"Table: {table.table_number}")
    print(f"Dimensions: {table.row_count} x {table.column_count}")
    print(f"Bounding box: {table.bbox}")

    for row in table.rows[:3]:
        print(row)