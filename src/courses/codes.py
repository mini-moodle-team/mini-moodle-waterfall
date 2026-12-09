"""課碼產生（FR-3.5）。

HW5 Part B 審查建議 #11：把亂數來源與「課碼是否已存在」的查詢改成參數傳入（SOLID-D），
這樣不需要資料庫，也能穩定重現「課碼重複 → 重新產生」的情況。
"""
import secrets
from typing import Callable


def random_digits() -> str:
    """產生 7 位數字字串，不足 7 位時前面補 0。"""
    return f"{secrets.randbelow(10**7):07d}"


def generate_course_code(
        dept_code: str,
        is_taken: Callable[[str], bool],
        digits: Callable[[], str] = random_digits) -> str:
    """回傳 deptCode + 7 位數字、且尚未被使用的課碼。

    is_taken：查詢課碼是否已存在。正式程式傳入
        lambda c: Course.objects.filter(course_code=c).exists()
    digits：產生 7 位數字的函式，測試時可換成固定序列。
    """
    while True:  # FR-3.5：與現有課碼相同就重新產生
        code = dept_code + digits()
        if not is_taken(code):
            return code
