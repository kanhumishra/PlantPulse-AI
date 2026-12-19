
from app.ingestion.text_cleaner import TextCleaner
from app.ingestion.document_loader import PageDocument


pages = [
    PageDocument(
        text="""DENISON HYDRAULICS
PV/PVT SERIES
Operating Pressure: 250 bar
Maximum Pressure: 280 bar
WARNING: HIGH PRESSURE
Page 1""",
        metadata={"page_number": 1}
    ),

    PageDocument(
        text="""DENISON HYDRAULICS
PV/PVT SERIES
Displacement: 45 cm³/rev
Maximum Pressure: 280 bar
WARNING: HIGH PRESSURE
Page 2""",
        metadata={"page_number": 2}
    ),

    PageDocument(
        text="""DENISON HYDRAULICS
PV/PVT SERIES
Model: PV6 / PV10
Operating Speed: 1500 RPM
WARNING: HIGH PRESSURE
Page 3""",
        metadata={"page_number": 3}
    )
]


cleaner = TextCleaner()

cleaned_pages = cleaner.clean_pages(pages)

final_pages = cleaner.remove_repeated_headers_footers(
    cleaned_pages,
    threshold=0.6,
    boundary_lines=2
)

for page in final_pages:
    print(f"\nPage {page.metadata['page_number']}")
    print(page.text)
