"""Agent 版測試的共同資料（STS 4.0、4.6.4）。

除了 User，其他 Model 尚未建立，因此在 fixture 內才匯入：若寫在檔案開頭，收集測試時就會
ImportError，pytest 會中斷整次執行，連不相關的測試也跑不到。
欄位名稱依 docs/module-list.md。
"""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest

from accounts.models import Role, User

PASSWORD = "abcd1234"  # 符合 NFR-SEC-01
CREATED_AT = datetime(2026, 12, 1, 12, 0, tzinfo=ZoneInfo("Asia/Taipei"))
DUE_AT = datetime(2026, 12, 31, 23, 59, tzinfo=ZoneInfo("Asia/Taipei"))


def _create_user(account, role):
    return User.objects.create_user(
        account=account, password=PASSWORD, name=account, role=role)


def _create_course(teacher, name, dept_code, course_code):
    from courses.models import Course

    return Course.objects.create(
        name=name, description="課程說明", dept_code=dept_code,
        course_code=course_code, code_suspended=False, teacher=teacher)


def _enroll(student, course):
    from courses.models import Enrollment

    Enrollment.objects.create(
        student=student, course=course, joined_at=CREATED_AT)


def _create_announcement(course):
    from announcements.models import Announcement

    return Announcement.objects.create(
        course=course, title="公告", body="公告內容", created_at=CREATED_AT)


def _create_message(course, author):
    from board.models import Message

    return Message.objects.create(
        course=course, author=author, body="留言內容", created_at=CREATED_AT)


@pytest.fixture
def create_assignment():
    def create(course):
        from assignments.models import Assignment

        # 附件為選填（DD-4），不建立附件
        return Assignment.objects.create(
            course=course, title="作業", description="作業說明",
            due_at=DUE_AT, max_score=100, grades_published=False)
    return create


@pytest.fixture
def create_submission():
    def create(assignment, student):
        from assignments.models import Submission

        # 只建立資料庫紀錄，不寫入檔案；score 可為空，不指定
        return Submission.objects.create(
            assignment=assignment, student=student, original_name="a.pdf",
            stored_name=f"stored-{assignment.pk}-{student.pk}.pdf",
            submitted_at=CREATED_AT, comment="")
    return create


# --- STS 4.0 ---

@pytest.fixture
def t1(db):
    """教師；C1 的教師。"""
    return _create_user("T1", Role.TEACHER)


@pytest.fixture
def t2(db):
    """教師；C2 的教師，不是 C1 的成員。"""
    return _create_user("T2", Role.TEACHER)


@pytest.fixture
def s1(db):
    """學生；由 c1 fixture 加入 C1。"""
    return _create_user("S1", Role.STUDENT)


@pytest.fixture
def s2(db):
    """學生；沒有加入任何課程。"""
    return _create_user("S2", Role.STUDENT)


@pytest.fixture
def c1(t1, s1):
    """T1 的課程；S1 已加入。"""
    course = _create_course(t1, "C1", "CS", "CS0000001")
    _enroll(s1, course)
    return course


@pytest.fixture
def c2(t2):
    """T2 的課程。"""
    return _create_course(t2, "C2", "CS", "CS0000002")


# --- STS 4.6.4 ---

@pytest.fixture
def s3(c1):
    """學生；C1 的成員。"""
    student = _create_user("S3", Role.STUDENT)
    _enroll(student, c1)
    return student


@pytest.fixture
def m1(c1, s1):
    """S1 在 C1 的留言。"""
    return _create_message(c1, s1)


@pytest.fixture
def m3(c1, s3):
    """S3 在 C1 的留言。"""
    return _create_message(c1, s3)


@pytest.fixture
def c1_announcement(c1):
    return _create_announcement(c1)


@pytest.fixture
def c1_assignment(c1, create_assignment):
    return create_assignment(c1)


@pytest.fixture
def c2_announcement(c2):
    return _create_announcement(c2)


@pytest.fixture
def c2_message(c2, t2):
    return _create_message(c2, t2)


@pytest.fixture
def c2_message_by_s1(c2, c1, s1):
    """S1（C1 的成員）在 C2 的留言；Message 連到 User、不連到 Enrollment（DD-C）。"""
    return _create_message(c2, s1)


@pytest.fixture
def c2_assignment(c2, create_assignment):
    return create_assignment(c2)


@pytest.fixture
def c2_submission(c2_assignment, s2, create_submission):
    """Submission 連到 User、不連到 Enrollment（DD-C），S2 不需加入 C2。"""
    return create_submission(c2_assignment, s2)
