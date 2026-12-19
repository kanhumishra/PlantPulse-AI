from app.ingestion.document_loader import PDFLoader


def main():

    loader = PDFLoader()

    result = loader.load(
        "data/raw/1-AM-0009-PV-PVT.pdf"
    )

    print("\nDocument ID:", result.document_id)
    print("Total pages:", result.total_pages)

    print("\nExtracted pages:")

    for page in result.pages:

        print("\n---------------------------")

        print(
            "Page:",
            page.metadata["page_number"]
        )

        print(
            "Status:",
            page.metadata["extraction_status"]
        )

        print("Text:")
        print(page.text[:500])

    print("\nWarnings:")

    for warning in result.warnings:
        print(warning)


if __name__ == "__main__":
    main()