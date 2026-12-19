
from dataclasses import dataclass
from pathlib import Path
from typing import List
import hashlib

import pymupdf


@dataclass
class PageDocument:
    text: str
    metadata: dict


@dataclass
class IngestionResult:
    pages: List[PageDocument]
    document_id: str
    total_pages: int
    warnings: List[str]


class PDFLoader:

    MAX_FILE_SIZE_MB = 50
    MAX_PAGES = 2000
    OCR_THRESHOLD = 30

    def load(self, file_path: str) -> IngestionResult:

        path = Path(file_path)

        # 1. Validate file existence
        if not path.exists() or not path.is_file():
            raise FileNotFoundError(
                f"PDF file not found: {path}"
            )

        # 2. Validate file extension
        if path.suffix.lower() != ".pdf":
            raise ValueError("Only PDF files are supported.")

        # 3. Validate file size
        file_size = path.stat().st_size

        if file_size == 0:
            raise ValueError("PDF file is empty.")

        if file_size > self.MAX_FILE_SIZE_MB * 1024 * 1024:
            raise ValueError("PDF exceeds maximum allowed size.")

        # 4. Validate PDF signature
        with open(path, "rb") as file:
            signature = file.read(5)

        if signature != b"%PDF-":
            raise ValueError("Invalid PDF file signature.")

        # 5. Generate document hash
        file_hash = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        document_id = file_hash[:16]

        pages = []
        warnings = []

        # 6. Open and extract PDF
        try:
            with pymupdf.open(str(path)) as pdf:

                if pdf.needs_pass:
                    raise ValueError(
                        "Password-protected PDF detected."
                    )

                total_pages = len(pdf)

                if total_pages == 0:
                    raise ValueError("PDF contains no pages.")

                if total_pages > self.MAX_PAGES:
                    raise ValueError("PDF exceeds maximum page limit.")

                for page_index, page in enumerate(pdf):

                    # Extract text while preserving reading order
                    text = page.get_text(
                        "text",
                        sort=True
                    ).strip()

                    page_number = page_index + 1

                    # Detect pages that may require OCR
                    if len(text) < self.OCR_THRESHOLD:
                        extraction_status = "needs_ocr"

                        warnings.append(
                            f"Page {page_number}: "
                            "Insufficient extractable text; OCR may be required."
                        )
                    else:
                        extraction_status = "text_extracted"

                    # Create structured page document
                    page_document = PageDocument(
                        text=text,
                        metadata={
                            "document_id": document_id,
                            "file_hash": file_hash,
                            "source": path.name,
                            "page_number": page_number,
                            "total_pages": total_pages,
                            "document_type": "unknown",
                            "extraction_status": extraction_status
                        }
                    )

                    pages.append(page_document)

        except ValueError:
            raise

        except Exception as error:
            raise RuntimeError(
                f"Failed to process PDF: {error}"
            ) from error

        return IngestionResult(
            pages=pages,
            document_id=document_id,
            total_pages=total_pages,
            warnings=warnings
        )
