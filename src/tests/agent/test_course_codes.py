"""HW5 Part B 審查建議 #11 的單元測試（FR-3.5）。"""
import re

import courses.codes as codes
from courses.codes import generate_course_code, random_digits


def test_collision_regenerates_code():
    # 第一次產生的課碼已存在 → 必須重新產生，回傳第二個
    seq = iter(["1111111", "0000002"])
    code = generate_course_code(
        "CS", lambda c: c == "CS1111111", lambda: next(seq))
    assert code == "CS0000002"


def test_code_format_is_dept_code_plus_7_digits():
    # 類別圖：courseCode = deptCode + 7 位數字
    code = generate_course_code("IM", lambda c: False)
    assert re.fullmatch(r"IM\d{7}", code)


def test_random_digits_pads_with_leading_zeros(monkeypatch):
    # 亂數很小時也要補滿 7 位，否則課碼長度會錯
    monkeypatch.setattr(codes.secrets, "randbelow", lambda n: 42)
    assert random_digits() == "0000042"
