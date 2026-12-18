"""common 權限函式、裝飾器與 handler404 的測試（STS 4.6 TC-COM-03～TC-COM-11）。

common.permissions 尚未實作，因此在測試函式內才匯入（原因見 conftest.py）。
"""
import pytest
from django.http import HttpResponse
from django.test import RequestFactory

COURSE_LIST = "/"
MISSING_ID = 999999  # 不存在的編號


def _course_page(course):
    return f"/courses/{course.pk}/"


def _ok_view(request, **kwargs):
    return HttpResponse("ok")


def _call(decorator, user, **url_params):
    """以 user 的身分呼叫套用 decorator 的測試用 view；url_params 為網址參數。"""
    path = f"/courses/{url_params['course_id']}/" if url_params else "/"
    request = RequestFactory().get(path)
    request.user = user
    return decorator(_ok_view)(request, **url_params)


def _assert_ok(response):
    assert response.status_code == 200


def _assert_redirects_to(response, url):
    # STS 4.0：回應為重新導向，且目的網址正確
    assert response.status_code in (301, 302, 303, 307, 308)
    assert response["Location"] == url


def test_com03_permission_functions(t1, t2, s1, s2, c1, c2):
    """TC-COM-03"""
    from common.permissions import is_course_teacher, is_member, is_teacher

    assert is_teacher(t1) is True
    assert is_teacher(t2) is True
    assert is_teacher(s1) is False
    assert is_teacher(s2) is False

    assert is_course_teacher(t1, c1) is True
    assert is_course_teacher(t2, c1) is False
    assert is_course_teacher(s1, c1) is False
    assert is_course_teacher(s2, c1) is False

    assert is_member(t1, c1) is True
    assert is_member(s1, c1) is True
    assert is_member(t2, c1) is False
    assert is_member(s2, c1) is False
    # S1 只加入 C1：is_member 必須依課程篩選
    assert is_member(s1, c2) is False


def test_com04_teacher_required(t1, s1):
    """TC-COM-04"""
    from common.permissions import teacher_required

    _assert_ok(_call(teacher_required, t1))
    _assert_redirects_to(_call(teacher_required, s1), COURSE_LIST)


def test_com05_student_required(s1, t1):
    """TC-COM-05"""
    from common.permissions import student_required

    _assert_ok(_call(student_required, s1))
    _assert_redirects_to(_call(student_required, t1), COURSE_LIST)


def test_com06_member_required(t1, s1, t2, s2, c1):
    """TC-COM-06"""
    from common.permissions import member_required

    for member in (t1, s1):
        _assert_ok(_call(member_required, member, course_id=c1.pk))
    for outsider in (t2, s2):
        _assert_redirects_to(
            _call(member_required, outsider, course_id=c1.pk), COURSE_LIST)

    # 課程不存在
    _assert_redirects_to(
        _call(member_required, t1, course_id=MISSING_ID), COURSE_LIST)


def test_com07_course_teacher_required(t1, s1, t2, c1):
    """TC-COM-07"""
    from common.permissions import course_teacher_required

    _assert_ok(_call(course_teacher_required, t1, course_id=c1.pk))
    # 成員但不是教師
    _assert_redirects_to(
        _call(course_teacher_required, s1, course_id=c1.pk), _course_page(c1))
    # 不是成員
    _assert_redirects_to(
        _call(course_teacher_required, t2, course_id=c1.pk), COURSE_LIST)

    # 課程不存在
    _assert_redirects_to(
        _call(course_teacher_required, t1, course_id=MISSING_ID), COURSE_LIST)


@pytest.mark.usefixtures("m3")
def test_com08_message_author_required(s1, s3, t1, c1, m1):
    """TC-COM-08"""
    from common.permissions import message_author_required

    url = {"course_id": c1.pk, "message_id": m1.pk}
    _assert_ok(_call(message_author_required, s1, **url))
    for non_author in (s3, t1):
        _assert_redirects_to(
            _call(message_author_required, non_author, **url), _course_page(c1))

    # 課程不存在（S1 是 M1 的作者）
    _assert_redirects_to(
        _call(message_author_required, s1,
              course_id=MISSING_ID, message_id=m1.pk),
        COURSE_LIST)


@pytest.mark.usefixtures("m3")
def test_com09_author_or_course_teacher_required(s1, t1, s3, c1, m1):
    """TC-COM-09"""
    from common.permissions import message_author_or_course_teacher_required

    url = {"course_id": c1.pk, "message_id": m1.pk}
    for allowed in (s1, t1):
        _assert_ok(
            _call(message_author_or_course_teacher_required, allowed, **url))
    _assert_redirects_to(
        _call(message_author_or_course_teacher_required, s3, **url),
        _course_page(c1))

    # 課程不存在（S1 是 M1 的作者）
    _assert_redirects_to(
        _call(message_author_or_course_teacher_required, s1,
              course_id=MISSING_ID, message_id=m1.pk),
        COURSE_LIST)


def test_com10_resource_must_belong_to_course(
        t1, t2, s1, c1, m1, c1_announcement, c1_assignment,
        c2_announcement, c2_message, c2_message_by_s1, c2_assignment,
        c2_submission,
        create_assignment, create_submission):
    """TC-COM-10"""
    from common.permissions import (
        course_teacher_required, member_required,
        message_author_or_course_teacher_required, message_author_required)

    # STS 沒有指定測試用 view 的裝飾器；module-list.md 規定需課程的裝飾器都要檢查資料歸屬。
    # T1 是 C1 的教師，能通過下列裝飾器的身分檢查，導向與否只取決於資料歸屬。
    general = (member_required, course_teacher_required)
    c1_submission = create_submission(c1_assignment, s1)
    other_submission = create_submission(create_assignment(c1), s1)

    # （裝飾器、屬於 C1 的網址參數、不屬於 C1 或不屬於該作業的網址參數、不存在的網址參數）
    cases = [
        (general,
         {"announcement_id": c1_announcement.pk},
         [{"announcement_id": c2_announcement.pk}],
         {"announcement_id": MISSING_ID}),
        (general + (message_author_or_course_teacher_required,),
         {"message_id": m1.pk},
         [{"message_id": c2_message.pk}],
         {"message_id": MISSING_ID}),
        (general,
         {"assignment_id": c1_assignment.pk},
         [{"assignment_id": c2_assignment.pk}],
         {"assignment_id": MISSING_ID}),
        (general,
         {"assignment_id": c1_assignment.pk, "submission_id": c1_submission.pk},
         # 繳交屬於 C1 的另一份作業、繳交屬於 C2 的作業
         [{"assignment_id": c1_assignment.pk, "submission_id": other_submission.pk},
          {"assignment_id": c1_assignment.pk, "submission_id": c2_submission.pk}],
         {"assignment_id": c1_assignment.pk, "submission_id": MISSING_ID}),
    ]
    for decorators, own, foreign, missing in cases:
        for decorator in decorators:
            _assert_ok(_call(decorator, t1, course_id=c1.pk, **own))
            for params in foreign:
                _assert_redirects_to(
                    _call(decorator, t1, course_id=c1.pk, **params),
                    _course_page(c1))
                # T2 不是 C1 的成員
                _assert_redirects_to(
                    _call(decorator, t2, course_id=c1.pk, **params), COURSE_LIST)
            _assert_redirects_to(
                _call(decorator, t1, course_id=c1.pk, **missing), COURSE_LIST)

    # T1 不是 M1 的作者，message_author_required 沒有 T1 通過的情況，只測不通過。
    for user, message_id, target in (
            # T1 是 C1 成員但不是作者：導回 C1 課程頁（沒有檢查歸屬也會因不是作者而導回）
            (t1, c2_message.pk, _course_page(c1)),
            # T2 是作者但不是 C1 成員：導回課程列表，不能因為是作者就通過
            (t2, c2_message.pk, COURSE_LIST),
            # S1 是 C1 成員也是作者：只有「留言不屬於網址中的課程」會擋下，用來測出漏寫歸屬檢查
            (s1, c2_message_by_s1.pk, _course_page(c1)),
            # 留言不存在：導回課程列表
            (t1, MISSING_ID, COURSE_LIST)):
        _assert_redirects_to(
            _call(message_author_required, user,
                  course_id=c1.pk, message_id=message_id),
            target)


def test_com11_unknown_url_redirects_to_course_list(client, settings, t1):
    """TC-COM-11"""
    settings.DEBUG = False  # DEBUG = False 時才會使用 handler404（STS 4.6.9）
    client.force_login(t1)

    _assert_redirects_to(client.get("/no-such-page/"), COURSE_LIST)
