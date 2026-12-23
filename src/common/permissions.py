"""權限檢查：身分、課程成員資格、課程教師、留言作者（NFR-SEC-02，SDS 4.6）。

登入檢查不在這裡，由 LoginRequiredMiddleware 負責（FR-2.5）。
「課程成員」的定義在 Course.is_taught_by / Course.has_member（SDS 4.2.1），
這裡只呼叫，不自行查詢 Enrollment。
"""
from accounts.models import Role


def is_teacher(user):
    """身分是否為教師（SDS 4.6.3）。"""
    return user.role == Role.TEACHER


def is_course_teacher(user, course):
    """是否為該課程的教師（SDS 4.6.3）。"""
    return course.is_taught_by(user)


def is_member(user, course):
    """是否為該課程的成員：該課程的教師，或已加入的學生（SDS 4.6.3）。"""
    return course.has_member(user)
