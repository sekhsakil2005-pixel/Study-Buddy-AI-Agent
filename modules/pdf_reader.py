"""
Tool: Read PDF
Extracts clean text from uploaded PDFs (and plain .txt/.md notes),
and chunks it for downstream tools.
"""
import io
import pdfplumber
from langchain_text_splitters import RecursiveCharacterTextSplitter


def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract text from a PDF file's raw bytes."""
    text_parts = []
    with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text_parts.append(page_text)
    return "\n\n".join(text_parts).strip()


def extract_text_from_upload(uploaded_file) -> str:
    """Handle a Streamlit UploadedFile of type pdf, txt, or md."""
    name = uploaded_file.name.lower()
    raw = uploaded_file.read()
    if name.endswith(".pdf"):
        return extract_text_from_pdf(raw)
    else:  # txt / md
        return raw.decode("utf-8", errors="ignore")


def chunk_text(text: str, chunk_size: int = 1800, chunk_overlap: int = 200):
    """Split long notes into overlapping chunks for context-aware tools."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    return splitter.split_text(text)
