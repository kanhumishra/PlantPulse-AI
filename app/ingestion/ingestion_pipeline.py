from app.ingestion.document_loader import PDFLoader
from app.ingestion.table_extractor import TableExtractor
from app.ingestion.text_cleaner import TextCleaner


class DocumentIngestionPipeline:

    def __init__(self):
        self.pdf_loader = PDFLoader()
        self.table_extractor = TableExtractor()
        self.text_cleaner = TextCleaner()

    def ingest(self, pdf_path: str):

        # Step 1: Extract text and page blocks
        result = self.pdf_loader.load(pdf_path)

        # Step 2: Normalize extracted page text
        pages = self.text_cleaner.clean_pages(
            result.pages
        )

        # Step 3: Remove repeated layout blocks
        pages = self.text_cleaner.remove_repeated_layout_blocks(
            pages
        )

        # Step 4: Extract tables independently
        tables = self.table_extractor.extract_tables(
            pdf_path=pdf_path,
            document_id=result.document_id
        )

        # Step 5: Combine outputs
        result.pages = pages
        result.tables = tables

        return result