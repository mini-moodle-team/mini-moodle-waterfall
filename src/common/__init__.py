"""共用模組：權限檢查、PDF 檢查、密碼規則（NFR-SEC-01、NFR-SEC-02、FR-8.12、FR-8.13）。

介面見 SDS 4.6、docs/module-list.md。權限檢查在 common/permissions.py；
這裡只放兩個驗證函式，不合法時拋出 ValidationError，由呼叫的 form 顯示在欄位旁（SDS 4.6.3）。
"""
import os
import string

from django.core.exceptions import ValidationError

# 10 MB = 10 × 1024 × 1024 bytes（STS 4.6.9，PR #16 審查決定）
MAX_UPLOAD_SIZE = 10 * 1024 * 1024
PASSWORD_MIN_LENGTH = 8


def validate_password_rule(password):
    """NFR-SEC-01：至少 8 個字元，且同時包含英文字母與數字（DD-5：不套用 Django 其他規則）。"""
    if len(password) < PASSWORD_MIN_LENGTH:
        raise ValidationError("密碼至少需要 8 個字元")
    # 只算 ASCII 英文字母與數字：str.isalpha()／isdigit() 會把中文字、全形數字也算進去
    has_letter = any(c in string.ascii_letters for c in password)
    has_digit = any(c in string.digits for c in password)
    if not (has_letter and has_digit):
        raise ValidationError("密碼需同時包含英文字母與數字")


def validate_pdf(file):
    """FR-8.12、FR-8.13：副檔名須為 .pdf（不分大小寫，DD-8），大小不可超過 10 MB。"""
    extension = os.path.splitext(file.name)[1].lower()
    if extension != ".pdf":
        raise ValidationError("只接受 PDF 檔案")
    if file.size > MAX_UPLOAD_SIZE:
        raise ValidationError("檔案不可超過 10 MB")
