"""Text extraction from PDF (PyMuPDF) and DOCX (python-docx), plus cleanup (SRDS 5.6.1).

Cleanup: unify bullet glyphs, join words broken by a hyphen at a line end, collapse spaces,
drop lines repeated on every page (running headers/footers) and page numbers.
"""

import io
import re
from collections import Counter
from dataclasses import dataclass, field

# Symbol-font bullets that PDFs often extract as private-use characters.
_ODD_BULLETS = str.maketrans({"": "•", "": "•", "": "•", "": "•", "●": "•", "▪": "•"})
_SPACES = re.compile("[ 	  ​]+")
_PAGE_NUMBER = re.compile(r"^(page\s*)?\d{1,3}(\s*(of|/)\s*\d{1,3})?$", re.IGNORECASE)
_HYPHEN_BREAK = re.compile(r"([A-Za-z])-\n([a-z])")


@dataclass
class ExtractedDoc:
    file_type: str
    text: str
    pages: list[str] = field(default_factory=list)

    @property
    def word_count(self) -> int:
        return len(self.text.split())

    @property
    def page_word_counts(self) -> list[int]:
        return [len(p.split()) for p in self.pages]


class ExtractionError(Exception):
    pass


def extract(file_type: str, data: bytes) -> ExtractedDoc:
    pages = _pdf_pages(data) if file_type == "pdf" else [_docx_text(data)]
    pages = _drop_repeated_lines([_clean_lines(p) for p in pages])
    cleaned_pages = [_finish(p) for p in pages]
    text = "\n\n".join(p for p in cleaned_pages if p)
    return ExtractedDoc(file_type=file_type, text=text, pages=cleaned_pages)


# ---------- readers ----------

def _pdf_pages(data: bytes) -> list[str]:
    import pymupdf

    try:
        with pymupdf.open(stream=data, filetype="pdf") as doc:
            return [page.get_text("text", sort=True) for page in doc]
    except Exception as exc:  # noqa: BLE001
        raise ExtractionError("We couldn't read the text in this PDF.") from exc


def _docx_text(data: bytes) -> str:
    import docx
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    try:
        document = docx.Document(io.BytesIO(data))
    except Exception as exc:  # noqa: BLE001
        raise ExtractionError("We couldn't read the text in this Word document.") from exc

    lines: list[str] = []
    # Contact details are sometimes placed in the page header.
    for section in document.sections[:1]:
        lines.extend(p.text for p in section.header.paragraphs if p.text.strip())

    for child in document.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            para = Paragraph(child, document)
            text = para.text
            style = (para.style.name if para.style is not None else "") or ""
            is_list = "List" in style or child.find(".//{*}numPr") is not None
            lines.append(f"• {text}" if is_list and text.strip() else text)
        elif tag == "tbl":
            for row in Table(child, document).rows:
                cells: list[str] = []
                for cell in row.cells:
                    value = cell.text.strip()
                    if value and value not in cells:  # merged cells repeat their text
                        cells.append(value)
                if cells:
                    lines.append(" | ".join(cells))
    return "\n".join(lines)


# ---------- cleanup ----------

def _clean_lines(page: str) -> list[str]:
    page = page.translate(_ODD_BULLETS).replace("\r\n", "\n").replace("\r", "\n")
    page = _HYPHEN_BREAK.sub(r"\1\2", page)
    return [_SPACES.sub(" ", line).strip() for line in page.split("\n")]


def _drop_repeated_lines(pages: list[list[str]]) -> list[list[str]]:
    """Remove page numbers, and lines that appear on every page of a multi-page document."""
    repeated: set[str] = set()
    if len(pages) >= 2:
        counts = Counter(line for lines in pages for line in {ln for ln in lines if ln})
        repeated = {line for line, n in counts.items() if n >= len(pages)}
    return [[ln for ln in lines if ln not in repeated and not _PAGE_NUMBER.match(ln)] for lines in pages]


def _finish(lines: list[str]) -> str:
    out: list[str] = []
    for line in lines:
        if not line and (not out or not out[-1]):
            continue  # at most one blank line in a row
        out.append(line)
    return "\n".join(out).strip()
