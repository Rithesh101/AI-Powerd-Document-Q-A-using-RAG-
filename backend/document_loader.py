from pathlib import Path

from docx import Document
from pypdf import PdfReader


def load_document_pages(file_path):
    path = Path(file_path)
    suffix = path.suffix.lower()

    if suffix == ".txt":
        return [
            {
                "text": path.read_text(encoding="utf-8", errors="ignore"),
                "page_number": None,
            }
        ]
    if suffix == ".pdf":
        return _load_pdf(path)
    if suffix == ".docx":
        return [{"text": _load_docx(path), "page_number": None}]

    raise ValueError(f"Unsupported file type: {suffix}")


def load_document_text(file_path):
    return "\n".join(page["text"] for page in load_document_pages(file_path))


def _load_pdf(path):
    reader = PdfReader(str(path))
    pages = []
    for index, page in enumerate(reader.pages, start=1):
        pages.append(
            {
                "text": page.extract_text() or "",
                "page_number": index,
            }
        )
    return pages


def _load_docx(path):
    document = Document(str(path))
    return "\n".join(paragraph.text for paragraph in document.paragraphs)
