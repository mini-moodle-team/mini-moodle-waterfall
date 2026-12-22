import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile


def test_com02_validate_pdf():
    """TC-COM-02: FR-8.12, FR-8.13, EIR-12.4, NFR-COM-02."""
    from common import validate_pdf

    max_size = 10 * 1024 * 1024

    validate_pdf(SimpleUploadedFile("a.pdf", b"x"))
    validate_pdf(SimpleUploadedFile("a.PDF", b"x"))
    validate_pdf(SimpleUploadedFile("a.pdf", b"x" * max_size))

    with pytest.raises(ValidationError, match="只接受 PDF 檔案"):
        validate_pdf(SimpleUploadedFile("a.docx", b"x"))

    with pytest.raises(ValidationError, match="只接受 PDF 檔案"):
        validate_pdf(SimpleUploadedFile("a.pdf.exe", b"x"))

    with pytest.raises(ValidationError, match="檔案不可超過 10 MB"):
        validate_pdf(SimpleUploadedFile("a.pdf", b"x" * (max_size + 1)))