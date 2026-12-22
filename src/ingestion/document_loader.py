from pathlib import Path
import pymupdf
from docx import Document


def clean_text(text: str) -> str:
    """Remove BOM characters and normalize whitespace."""

    text = text.replace("\ufeff", "")
    text = text.replace("\x00", "")
    return "\n".join(
        line.strip()
        for line in text.splitlines()
        if line.strip()
    )


def load_document(file_path: str) -> list[dict]:
    """
    Extract clean text from PDF, DOCX, or TXT files.

    Returns a list of dictionaries containing text and metadata.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    extension = path.suffix.lower()
    documents = []

    if extension == ".pdf":
        with pymupdf.open(path) as pdf:
            for page_number, page in enumerate(pdf, start=1):
                text = clean_text(page.get_text("text"))

                if text:
                    documents.append({
                        "text": text,
                        "metadata": {
                            "source": path.name,
                            "file_type": "pdf",
                            "page": page_number
                        }
                    })

    elif extension == ".docx":
        doc = Document(path)

        text = "\n".join(
            paragraph.text
            for paragraph in doc.paragraphs
        )

        text = clean_text(text)

        if text:
            documents.append({
                "text": text,
                "metadata": {
                    "source": path.name,
                    "file_type": "docx",
                    "page": None
                }
            })

    elif extension == ".txt":
        text = path.read_text(
            encoding="utf-8-sig"
        )

        text = clean_text(text)

        if text:
            documents.append({
                "text": text,
                "metadata": {
                    "source": path.name,
                    "file_type": "txt",
                    "page": None
                }
            })

    else:
        raise ValueError(
            f"Unsupported file format: {extension}. "
            "Supported formats: PDF, DOCX, TXT."
        )

    if not documents:
        raise ValueError(
            f"No readable text found in: {path.name}"
        )

    return documents
