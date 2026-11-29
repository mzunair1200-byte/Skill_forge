"""Upload validation (SRDS Table 5.16).

Rule 1  type: extension .pdf/.docx AND a real file signature (%PDF- / zip with word/document.xml) -> 415
Rule 2  size: larger than MAX_UPLOAD_MB -> 413
Rule 3  the file can't be opened (corrupt, encrypted, no pages) -> 422
Rule 4  too little readable text -> checked at analysis time (422), see service.py
Rule 5  otherwise accepted
"""

import io
import zipfile
from dataclasses import dataclass
from pathlib import PurePath


@dataclass
class UploadRejected(Exception):
    status_code: int
    message: str


SUPPORTED = {".pdf": "pdf", ".docx": "docx"}


def validate_upload(file_name: str, data: bytes, max_bytes: int) -> str:
    """Return "pdf" or "docx", or raise UploadRejected with a plain-language message."""
    ext = PurePath(file_name or "").suffix.lower()
    if ext not in SUPPORTED:
        raise UploadRejected(415, "Please upload your resume as a PDF or Word (.docx) file.")
    file_type = SUPPORTED[ext]

    if len(data) > max_bytes:
        limit_mb = max_bytes // (1024 * 1024)
        raise UploadRejected(413, f"This file is larger than {limit_mb} MB. Please upload a smaller file.")
    if not data:
        raise UploadRejected(422, "This file is empty. Please choose your resume file again.")

    if file_type == "pdf" and not data.startswith(b"%PDF-"):
        raise UploadRejected(415, "This file is not a real PDF. Please export your resume as PDF and try again.")
    if file_type == "docx" and not _is_docx_zip(data):
        raise UploadRejected(415, "This file is not a real Word (.docx) document. Please save it as .docx and try again.")

    _check_opens(file_type, data)
    return file_type


def _is_docx_zip(data: bytes) -> bool:
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as zf:
            return "word/document.xml" in zf.namelist()
    except zipfile.BadZipFile:
        return False


def _check_opens(file_type: str, data: bytes) -> None:
    unreadable = UploadRejected(422, "We couldn't open this file. It may be damaged. Please export it again and retry.")
    if file_type == "pdf":
        import pymupdf

        try:
            doc = pymupdf.open(stream=data, filetype="pdf")
        except Exception as exc:  # noqa: BLE001  (any parser failure means unreadable)
            raise unreadable from exc
        with doc:
            if doc.needs_pass or doc.is_encrypted:
                raise UploadRejected(
                    422, "This PDF is password-protected. Please remove the password and upload it again."
                )
            if doc.page_count == 0:
                raise unreadable
    else:
        import docx

        try:
            docx.Document(io.BytesIO(data))
        except Exception as exc:  # noqa: BLE001
            raise unreadable from exc
