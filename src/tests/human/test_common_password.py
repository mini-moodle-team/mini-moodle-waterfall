import pytest
from django.core.exceptions import ValidationError

def test_com01_password_rule():
    """TC-COM-01: NFR-SEC-01, FR-1.4; DD-5 (allows password1)."""
    from common import validate_password_rule
    
    with pytest.raises(ValidationError):
        validate_password_rule("abc1234")

    with pytest.raises(ValidationError):
        validate_password_rule("abcdefgh")

    with pytest.raises(ValidationError):
        validate_password_rule("12345678")

    validate_password_rule("abcd1234")

    validate_password_rule("password1")