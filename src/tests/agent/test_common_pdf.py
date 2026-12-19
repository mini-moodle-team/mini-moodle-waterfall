"""common PDF 檢查的測試（STS 4.6 TC-COM-02）。"""
import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile

TEN_MB = 10 * 1024 * 1024  # 10,485,760 bytes（STS 4.6.9）
PDF_HEADER = b"%PDF-1.4\n"


def _upload(name, size=len(PDF_HEADER)):
    # 內容與 content type 都固定為 PDF，只有檔名與大小不同（DD-8：以副檔名判斷）
    return SimpleUploadedFile(
        name, PDF_HEADER.ljust(size, b"0"), content_type="application/pdf")


def test_com02_validate_pdf(settings, tmp_path):
    """TC-COM-02"""
    from common import validate_pdf

    settings.MEDIA_ROOT = tmp_path  # 不寫入 src/uploads/（STS 4.0）

    # 不拋出錯誤即通過
    validate_pdf(_upload("a.pdf"))
    validate_pdf(_upload("a.PDF"))
    validate_pdf(_upload("a.pdf", size=TEN_MB))

    for name in ("a.docx", "a.pdf.exe"):
        with pytest.raises(ValidationError) as error:
            validate_pdf(_upload(name))
        assert error.value.messages == ["只接受 PDF 檔案"], name

    with pytest.raises(ValidationError) as error:
        validate_pdf(_upload("a.pdf", size=TEN_MB + 1))
    assert error.value.messages == ["檔案不可超過 10 MB"]
