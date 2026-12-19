
from pathlib import Path

from app.ingestion.document_loader import PDFLoader
from app.ingestion.text_cleaner import TextCleaner


class IngestionPipeline:

    def __init__(self):
        self.loader = PDFLoader()
        self.cleaner = TextCleaner()

    def process_pdf(self, file_path: str):

        # Step 1: Load PDF
        result = self.loader.load(file_path)

        # Step 2: Clean individual pages
        cleaned_pages = self.cleaner.clean_pages(
            result.pages
        )

        # Step 3: Remove repeated headers and footers
        final_pages = self.cleaner.remove_repeated_headers_footers(
            cleaned_pages
        )

        # Step 4: Return cleaned ingestion result
        result.pages = final_pages

        return result
