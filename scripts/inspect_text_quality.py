
from pathlib import Path

from app.ingestion.document_loader import PDFLoader
from app.ingestion.text_cleaner import TextCleaner


PDF_PATH = Path("data/raw/SINAMICS_G120P_Cabinet_en-US.pdf")

OUTPUT_PATH = Path(
    "data/processed/text_quality_samples.txt"
)

SELECTED_PAGES = [4, 17, 31, 75, 509]


def main():
    if not PDF_PATH.exists():
        raise FileNotFoundError(
            f"PDF not found: {PDF_PATH}"
        )

    # Step 1: Extract raw PDF content
    loader = PDFLoader()
    raw_result = loader.load(str(PDF_PATH))

    # Step 2: Apply the same cleaning stages
    # used in our ingestion pipeline
    cleaner = TextCleaner()

    cleaned_pages = cleaner.clean_pages(
        raw_result.pages
    )

    cleaned_pages = cleaner.remove_repeated_layout_blocks(
        cleaned_pages
    )

    # Step 3: Create output directory
    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    # Step 4: Save raw and cleaned text
    with open(
        OUTPUT_PATH,
        "w",
        encoding="utf-8"
    ) as file:

        for page_number in SELECTED_PAGES:

            index = page_number - 1

            if index >= len(raw_result.pages):
                print(
                    f"Page {page_number} does not exist."
                )
                continue

            raw_text = raw_result.pages[index].text
            cleaned_text = cleaned_pages[index].text

            file.write("\n")
            file.write("=" * 80 + "\n")
            file.write(f"PAGE {page_number}\n")
            file.write("=" * 80 + "\n")

            file.write("\n--- RAW EXTRACTED TEXT ---\n")
            file.write(raw_text or "[EMPTY PAGE]")

            file.write("\n\n--- CLEANED TEXT ---\n")
            file.write(cleaned_text or "[EMPTY PAGE]")

            file.write("\n\n")

    print("TEXT QUALITY INSPECTION COMPLETED")
    print(f"Output saved to: {OUTPUT_PATH}")


if __name__ == "__main__":
    main()
