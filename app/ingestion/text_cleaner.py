
import re
from collections import Counter,defaultdict

from app.ingestion.document_loader import PageDocument


class TextCleaner:

    def clean_text(self, text: str) -> str:
        """Clean extracted text without removing technical information."""

        if not text:
            return ""

        text = text.replace("\r\n", "\n").replace("\r", "\n")

        lines = [line.strip() for line in text.split("\n")]

        cleaned_lines = []
        previous_blank = False

        for line in lines:
            if not line:
                if not previous_blank:
                    cleaned_lines.append("")
                previous_blank = True
            else:
                cleaned_lines.append(line)
                previous_blank = False

        text = "\n".join(cleaned_lines)

        text = re.sub(r"[ \t]+([,.;:])", r"\1", text)
        text = re.sub(r"[ \t]{2,}", " ", text)

        return text.strip()
    
    def is_page_number(self, line: str) -> bool:
        """Identify common standalone page-number formats."""

        patterns = [
            r"^\d+$",
            r"^page\s+\d+$",
            r"^page\s+\d+\s+of\s+\d+$",
            r"^\d+\s*/\s*\d+$",
        ]

        return any(
            re.fullmatch(pattern, line.strip(), re.IGNORECASE)
            for pattern in patterns
        )

    def clean_pages(
        self,
        pages: list[PageDocument]
    ) -> list[PageDocument]:
        """Clean individual pages while preserving metadata and blocks."""

        cleaned_pages = []

        for page_index, page in enumerate(pages):
            cleaned_text = self.clean_text(page.text)

            cleaned_pages.append(
                PageDocument(
                    text=cleaned_text,
                    metadata=page.metadata.copy(),
                    blocks=page.blocks.copy()
                )
            )

        return cleaned_pages
    
    def is_important_content(self, line: str) -> bool:
        """Protect safety-critical and technical information."""

        important_keywords = [
            "warning",
            "caution",
            "danger",
            "safety",
            "notice",
            "attention",
        ]

        return any(
            keyword in line.lower()
            for keyword in important_keywords
        )

    def remove_repeated_headers_footers(
        self,
        pages: list[PageDocument],
        threshold: float = 0.6,
        boundary_lines: int = 3
    ) -> list[PageDocument]:
        """
        Detect and remove repeated lines near page boundaries.

        A line is considered a potential header/footer if it
        appears near the top or bottom of at least `threshold`
        fraction of pages.
        """

        if not pages:
            return []

        if not 0 < threshold <= 1:
            raise ValueError("threshold must be between 0 and 1")

        if boundary_lines < 1:
            raise ValueError("boundary_lines must be at least 1")

        total_pages = len(pages)

        header_counts = Counter()
        footer_counts = Counter()

        # Step 1: Collect potential headers and footers
        for page in pages:

            lines = [
                line.strip()
                for line in page.text.splitlines()
                if line.strip()
            ]

            top_lines = lines[:boundary_lines]
            bottom_lines = lines[-boundary_lines:]

            # Count each line only once per page
            header_counts.update(set(top_lines))
            footer_counts.update(set(bottom_lines))

        # Step 2: Identify repeated lines
        minimum_occurrences = max(
            2,
            int(total_pages * threshold)
        )

        repeated_headers = {
            line
            for line, count in header_counts.items()
            if count >= minimum_occurrences
        }

        repeated_footers = {
            line
            for line, count in footer_counts.items()
            if count >= minimum_occurrences
        }

        # Step 3: Remove matching boundary lines
        cleaned_pages = []

        for page in pages:

            lines = page.text.splitlines()

            non_empty_indices = [
                index
                for index, line in enumerate(lines)
                if line.strip()
            ]

            header_indices = set(non_empty_indices[:boundary_lines])
            footer_indices = set(non_empty_indices[-boundary_lines:])

            cleaned_lines = []

            for index, line in enumerate(lines):

                normalized_line = line.strip()

                is_header = (
                    index in header_indices
                    and normalized_line in repeated_headers
                )

                is_footer = (
                    index in footer_indices
                    and (
                        normalized_line in repeated_footers
                        or self.is_page_number(normalized_line)
                    )
                )

                if is_header or is_footer:
                    if self.is_important_content(normalized_line):
                        cleaned_lines.append(line)
                    else:
                        continue
                else:
                    cleaned_lines.append(line)

            cleaned_text = self.clean_text(
                "\n".join(cleaned_lines)
            )

            cleaned_pages.append(
                PageDocument(
                    text=cleaned_text,
                    metadata=page.metadata.copy()
                )
            )

        return cleaned_pages
    def remove_repeated_layout_blocks(
    self,
    pages: list[PageDocument],
    min_occurrences: int = 3,
    boundary_ratio: float = 0.10
) -> list[PageDocument]:

        if not pages:
            return []

        candidates = defaultdict(set)

        # Step 1: Find repeated boundary blocks
        for page_index, page in enumerate(pages):

            height = page.metadata["page_height"]

            for block in page.blocks:

                y0 = block.bbox[1]
                y1 = block.bbox[3]

                if y1 <= height * boundary_ratio:
                    region = "top"

                elif y0 >= height * (1 - boundary_ratio):
                    region = "bottom"

                else:
                    continue

                text = " ".join(block.text.split())

                # Normalize leading page numbers
                text = re.sub(r"^\d+\s+", "", text)

                if text:
                    candidates[(region, text)].add(page_index)

        # Step 2: Identify safe removal candidates
        
        text_occurrences = defaultdict(set)

        # Combine page occurrences across top and bottom regions
        for (region, text), page_indexes in candidates.items():
            text_occurrences[text].update(page_indexes)

        removable = set()

        for (region, text), page_indexes in candidates.items():

            # Count occurrences regardless of region
            if len(text_occurrences[text]) < min_occurrences:
                continue

            normalized = text.lower()

            is_navigation = (
                "back to content" in normalized
                and "ordering code" in normalized
            )

            is_publication_date = normalized == "june 1999"

            if is_navigation or is_publication_date:
                removable.add((region, text))

        # Step 3: Remove matching blocks
        cleaned_pages = []

        for page in pages:

            height = page.metadata["page_height"]
            remaining_blocks = []

            for block in page.blocks:

                y0 = block.bbox[1]
                y1 = block.bbox[3]

                if y1 <= height * boundary_ratio:
                    region = "top"

                elif y0 >= height * (1 - boundary_ratio):
                    region = "bottom"

                else:
                    region = None

                text = " ".join(block.text.split())
                text = re.sub(r"^\d+\s+", "", text)

                if (region, text) in removable:

                

                    continue

                remaining_blocks.append(block)

            cleaned_text = self.clean_text(
                "\n".join(
                    block.text for block in remaining_blocks
                )
            )

            cleaned_pages.append(
                PageDocument(
                    text=cleaned_text,
                    metadata=page.metadata.copy(),
                    blocks=remaining_blocks
                )
            )

        return cleaned_pages