
from typing import Optional
from io import BytesIO
from pypdf import PdfReader

def read_text_from_pdf(file_bytes: bytes) -> str:
    reader = PdfReader(BytesIO(file_bytes))
    texts = []
    for page in reader.pages:
        try:
            texts.append(page.extract_text() or "")
        except Exception:
            # Try to be resilient
            pass
    return "\n".join(texts).strip()

def read_text_from_txt(file_bytes: bytes) -> str:
    # Try utf-8 first, then latin-1 fallback
    for enc in ("utf-8", "latin-1"):
        try:
            return file_bytes.decode(enc)
        except Exception:
            continue
    return file_bytes.decode("utf-8", errors="ignore")
