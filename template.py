
from pathlib import Path

PROJECT_NAME = "PlantPulse-AI"
ROOT = Path(__file__).parent / PROJECT_NAME

PROJECT_STRUCTURE = {
    "app/ingestion/__init__.py": "",
    "app/ingestion/document_loader.py": "",
    "app/ingestion/text_cleaner.py": "",
    "app/ingestion/chunker.py": "",

    "app/embeddings/__init__.py": "",
    "app/embeddings/embedding_service.py": "",

    "app/retrieval/__init__.py": "",
    "app/retrieval/vector_store.py": "",

    "app/generation/answer_generator.py": "",

    "app/config.py": "",

    "data/raw/.gitkeep": "",
    "data/processed/.gitkeep": "",

    "scripts/ingest.py": "",

    "tests/.gitkeep": "",

    "docker-compose.yml": "",
    "requirements.txt": "",
    ".env": "",
    ".env.example": "",

    
}


def create_project():
    ROOT.mkdir(parents=True, exist_ok=True)

    for relative_path, content in PROJECT_STRUCTURE.items():
        file_path = ROOT / relative_path

        file_path.parent.mkdir(parents=True, exist_ok=True)

        if file_path.exists():
            print(f"[EXISTS]  {relative_path}")
            continue

        file_path.write_text(content, encoding="utf-8")
        print(f"[CREATED] {relative_path}")

    print("\nPlantPulse-AI project structure created!")
    print(f"Location: {ROOT.resolve()}")


if __name__ == "__main__":
    create_project()
