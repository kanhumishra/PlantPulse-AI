
from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Any
import hashlib

import pymupdf


@dataclass
class TextBlock:
    text: str
    bbox: tuple[float, float, float, float]
    block_number: int
    block_type: int


@dataclass
class PageDocument:
    text: str
    metadata: dict
    blocks: list[TextBlock] = field(default_factory=list)


@dataclass
class IngestionResult:
    pages: List[PageDocument]
    document_id: str
    total_pages: int
    warnings: List[str]
    tables: list[Any] = field(default_factory=list)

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

                    # Extract complete page text
                    text = page.get_text(
                        "text",
                        sort=True
                    ).strip()

                    page_number = page_index + 1

                    # Extract individual text blocks and coordinates
                    blocks = []

                    for block in page.get_text(
                        "blocks",
                        sort=True
                    ):

                        if len(block) < 5:
                            continue

                        x0, y0, x1, y1, block_text = block[:5]

                        if not block_text.strip():
                            continue

                        blocks.append(
                            TextBlock(
                                text=block_text.strip(),
                                bbox=(x0, y0, x1, y1),
                                block_number=(
                                    block[5] if len(block) > 5 else -1
                                ),
                                block_type=(
                                    block[6] if len(block) > 6 else 0
                                )
                            )
                        )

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
                            "extraction_status": extraction_status,

                            # New page layout information
                            "page_width": page.rect.width,
                            "page_height": page.rect.height
                        },
                        blocks=blocks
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
