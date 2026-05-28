from dataclasses import dataclass, field
from typing import Optional, Any
import fitz  # PyMuPDF
import pikepdf
import hashlib


@dataclass
class PdfContext:
    file_path: str
    raw_bytes: bytes
    doc: fitz.Document
    pike: Optional[pikepdf.Pdf] = None
    page_images_200: list[bytes] = field(default_factory=list)  # PNG bytes per page
    page_count: int = 0
    sha256: str = ""
    extracted_data: Optional[dict[str, Any]] = None  # filled by Gemini
    claimed_bank: Optional[str] = None
    claimed_country: Optional[str] = None
    student_name: str = ""

    def close(self):
        try:
            if self.doc:
                self.doc.close()
        except Exception:
            pass
        try:
            if self.pike:
                self.pike.close()
        except Exception:
            pass


def load_pdf(file_path: str, claimed_bank: Optional[str] = None,
             claimed_country: Optional[str] = None, student_name: str = "") -> PdfContext:
    with open(file_path, "rb") as f:
        raw = f.read()
    sha = hashlib.sha256(raw).hexdigest()
    doc = fitz.open(stream=raw, filetype="pdf")
    try:
        pike = pikepdf.Pdf.open(file_path)
    except Exception:
        pike = None
    return PdfContext(
        file_path=file_path,
        raw_bytes=raw,
        doc=doc,
        pike=pike,
        page_count=doc.page_count,
        sha256=sha,
        claimed_bank=claimed_bank,
        claimed_country=claimed_country,
        student_name=student_name,
    )


def render_pages(ctx: PdfContext, dpi: int = 200) -> list[bytes]:
    out = []
    zoom = dpi / 72
    mat = fitz.Matrix(zoom, zoom)
    for page in ctx.doc:
        pix = page.get_pixmap(matrix=mat, alpha=False)
        out.append(pix.tobytes("png"))
    return out
