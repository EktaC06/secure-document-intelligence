
from pathlib import Path

from app.services.text_extraction import TextExtractionService


extractor = TextExtractionService()

test_documents = [
    ("storage/fb5179d32d5d4c19ad0de0903b122edd.pdf", "pdf"),
    ("test_files/sample.docx", "docx"),
    ("test_files/sample.txt", "txt"),
    ("test_files/sample.md", "md"),
]

for file_path, file_type in test_documents:

    print(f"\nTesting {file_type.upper()} extraction")
    print("-" * 50)

    try:
        extracted_text = extractor.extract_text(
            file_path=Path(file_path),
            file_type=file_type
        )

        print("STATUS: SUCCESS")
        print(f"Characters extracted: {len(extracted_text)}")
        print(f"Preview: {extracted_text[:150]}")

    except Exception as error:
        print("STATUS: FAILED")
        print(f"Error: {error}")
