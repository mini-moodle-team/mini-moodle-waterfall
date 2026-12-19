"""common 密碼規則的測試（STS 4.6 TC-COM-01）。"""
import pytest
from django.core.exceptions import ValidationError


def test_com01_password_rule():
    """TC-COM-01"""
    from common import validate_password_rule

    # 7 個字元、只有英文、只有數字
    for password in ("abc1234", "abcdefgh", "12345678"):
        with pytest.raises(ValidationError):
            validate_password_rule(password)

    # 都在 Django 的常見密碼清單中，但符合 NFR-SEC-01（DD-5）；不拋出錯誤即通過
    for password in ("abcd1234", "password1"):
        validate_password_rule(password)
