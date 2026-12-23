"""權限檢查：身分、課程成員資格、課程教師、留言作者（NFR-SEC-02，SDS 4.6）。

登入檢查不在這裡，由 LoginRequiredMiddleware 負責（FR-2.5）。
「課程成員」的定義在 Course.is_taught_by / Course.has_member（SDS 4.2.1），
這裡只呼叫，不自行查詢 Enrollment。

權限不符時直接導回，不顯示錯誤頁也不顯示訊息（DD-9）：
不是課程成員導回課程列表，是課程成員但沒有權限導回該課程的課程頁。
"""
from functools import wraps

from django.shortcuts import redirect

from accounts.models import Role
from announcements.models import Announcement
from assignments.models import Assignment, Submission
from board.models import Message
from courses.models import Course

# 網址依 architecture.md 3.1 節
COURSE_LIST_URL = "/"


def _course_page_url(course):
    return f"/courses/{course.pk}/"


# ---------- 權限檢查函式（SDS 4.6.3） ----------

def is_teacher(user):
    """身分是否為教師（SDS 4.6.3）。"""
    return user.role == Role.TEACHER


def is_course_teacher(user, course):
    """是否為該課程的教師（SDS 4.6.3）。"""
    return course.is_taught_by(user)


def is_member(user, course):
    """是否為該課程的成員：該課程的教師，或已加入的學生（SDS 4.6.3）。"""
    return course.has_member(user)


# ---------- 不需課程的裝飾器：只檢查身分（SDS 4.6.2 第 1、3 項） ----------

def teacher_required(view):
    """身分為教師才能進入，否則導回課程列表（FR-3.1）。"""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if not is_teacher(request.user):
            return redirect(COURSE_LIST_URL)
        return view(request, *args, **kwargs)
    return wrapper


def student_required(view):
    """身分為學生才能進入，否則導回課程列表（FR-4.1、FR-8.4）。"""
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.user.role != Role.STUDENT:
            return redirect(COURSE_LIST_URL)
        return view(request, *args, **kwargs)
    return wrapper


# ---------- 需課程的裝飾器（SDS 4.6.2 第 1～4 項） ----------

# 網址參數名稱與對應的 model（module-list.md）
_RESOURCES = (
    ("announcement_id", Announcement),
    ("message_id", Message),
    ("assignment_id", Assignment),
    ("submission_id", Submission),
)


def _load(url_params):
    """第 2 項：讀取網址中的課程與資料。有任何一個不存在時回傳 None。"""
    course = Course.objects.filter(pk=url_params["course_id"]).first()
    if course is None:
        return None
    resources = {}
    for param, model in _RESOURCES:
        if param in url_params:
            resource = model.objects.filter(pk=url_params[param]).first()
            if resource is None:
                return None
            resources[param] = resource
    return course, resources


def _belongs_to_course(course, resources):
    """第 4 項：公告、留言、作業屬於網址中的課程；繳交屬於網址中的作業。"""
    for param in ("announcement_id", "message_id", "assignment_id"):
        resource = resources.get(param)
        if resource is not None and resource.course_id != course.pk:
            return False
    submission = resources.get("submission_id")
    if submission is not None:
        # 繳交的網址一定在作業之下；作業已在上面確認屬於課程
        assignment = resources.get("assignment_id")
        if assignment is None or submission.assignment_id != assignment.pk:
            return False
    return True


def _course_decorator(view, has_permission):
    """依 SDS 4.6.2 的順序檢查，遇到第一個不符合的項目就導回。

    has_permission(user, course, resources) 是各裝飾器在「是課程成員」之後的額外條件。
    """
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        # 第 2 項：課程與資料存在
        loaded = _load(kwargs)
        if loaded is None:
            return redirect(COURSE_LIST_URL)
        course, resources = loaded
        # 第 3 項：不是課程成員導回課程列表；是成員但沒有權限導回課程頁
        if not is_member(request.user, course):
            return redirect(COURSE_LIST_URL)
        if not has_permission(request.user, course, resources):
            return redirect(_course_page_url(course))
        # 第 4 項：資料屬於網址中的課程（防止修改網址中的編號，NFR-SEC-02）
        if not _belongs_to_course(course, resources):
            return redirect(_course_page_url(course))
        return view(request, *args, **kwargs)
    return wrapper


def _is_message_author(user, resources):
    return resources["message_id"].author_id == user.pk


def member_required(view):
    """該課程的成員才能進入（FR-4.7）。"""
    return _course_decorator(view, lambda user, course, resources: True)


def course_teacher_required(view):
    """該課程的教師才能進入（FR-3.6～FR-3.8、FR-5.3、FR-6.x、FR-7.5、FR-8.x）。"""
    return _course_decorator(
        view, lambda user, course, resources: is_course_teacher(user, course))


def message_author_required(view):
    """留言作者才能進入（FR-7.4）；網址須包含 message_id。"""
    return _course_decorator(
        view, lambda user, course, resources: _is_message_author(user, resources))


def message_author_or_course_teacher_required(view):
    """留言作者或該課程的教師，其一即可（FR-7.4、FR-7.5）；網址須包含 message_id。"""
    return _course_decorator(
        view,
        lambda user, course, resources: (
            _is_message_author(user, resources) or is_course_teacher(user, course)))
