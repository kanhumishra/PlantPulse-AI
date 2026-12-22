
from dataclasses import dataclass, field
from typing import Any
import pymupdf


@dataclass
class TableDocument:
    document_id: str
    page_number: int
    table_number: int
    row_count: int
    column_count: int
    rows: list[list[str | None]]
    bbox: tuple[float, float, float, float]
    metadata: dict[str, Any] = field(default_factory=dict)


class TableExtractor:

    def extract_tables(self, pdf_path: str, document_id: str) -> list[TableDocument]:

        extracted_tables = []
        try: 
            with pymupdf.open(pdf_path) as pdf:

                for page_index, page in enumerate(pdf):

                    table_finder = page.find_tables()

                    for table_index, table in enumerate(
                        table_finder.tables
                    ):

                        rows = table.extract()

                        table_document = TableDocument(
                            document_id=document_id,
                            page_number=page_index + 1,
                            table_number=table_index + 1,
                            row_count=table.row_count,
                            column_count=table.col_count,
                            rows=rows,
                            bbox=tuple(table.bbox),
                            metadata={
                                "source": pdf_path,
                            }
                        )

                        extracted_tables.append(table_document)
        except Exception as e:
            raise RuntimeError(
                f"Failed to extract tables from {pdf_path}: {e}"
            ) from e
        return extracted_tables
