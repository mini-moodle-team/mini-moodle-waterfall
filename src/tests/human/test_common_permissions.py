from django.http import HttpResponse
from django.test import RequestFactory

rf = RequestFactory()


def _ok_view(request, **kwargs):
    return HttpResponse("ok")


def _make_request(user, path="/"):
    req = rf.get(path)
    req.user = user
    return req


def _assert_redirect(response, target="/", msg=""):
    assert response.status_code in (301, 302, 303, 307, 308), msg
    assert response.url == target, msg


def test_com03_permission_functions(t1, t2, s1, s2, c1, c2):
    """TC-COM-03: NFR-SEC-02, FR-4.7."""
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
    assert is_member(t2, c1) is False
    assert is_member(s1, c1) is True
    assert is_member(s2, c1) is False
    assert is_member(s1, c2) is False


def test_com04_teacher_required(t1, s1):
    """TC-COM-04: FR-3.1, NFR-SEC-02."""
    from common.permissions import teacher_required

    view = teacher_required(_ok_view)

    assert view(_make_request(t1)).status_code == 200
    _assert_redirect(view(_make_request(s1)), "/")


def test_com05_student_required(t1, s1):
    """TC-COM-05: FR-4.1, NFR-SEC-02."""
    from common.permissions import student_required

    view = student_required(_ok_view)

    assert view(_make_request(s1)).status_code == 200
    _assert_redirect(view(_make_request(t1)), "/")


def test_com06_member_required(t1, t2, s1, s2, c1):
    """TC-COM-06: FR-4.7, NFR-SEC-02."""
    from common.permissions import member_required

    view = member_required(_ok_view)
    path = f"/courses/{c1.id}/"

    assert view(_make_request(t1, path), course_id=c1.id).status_code == 200
    assert view(_make_request(s1, path), course_id=c1.id).status_code == 200
    _assert_redirect(view(_make_request(t2, path), course_id=c1.id), "/")
    _assert_redirect(view(_make_request(s2, path), course_id=c1.id), "/")
    # auto-increment PKs start at 1, so 0 is guaranteed not to exist
    _assert_redirect(view(_make_request(t1, "/courses/0/"), course_id=0), "/")


def test_com07_course_teacher_required(t1, t2, s1, c1):
    """TC-COM-07: NFR-SEC-02; DD-9."""
    from common.permissions import course_teacher_required

    view = course_teacher_required(_ok_view)
    course_url = f"/courses/{c1.id}/"

    assert view(_make_request(t1, course_url), course_id=c1.id).status_code == 200
    _assert_redirect(view(_make_request(s1, course_url), course_id=c1.id), course_url)
    _assert_redirect(view(_make_request(t2, course_url), course_id=c1.id), "/")
    _assert_redirect(view(_make_request(t1, "/courses/0/"), course_id=0), "/")


def test_com08_message_author_required(t1, s1, s3, c1, m1):
    """TC-COM-08: FR-7.4, NFR-SEC-02."""
    from common.permissions import message_author_required

    view = message_author_required(_ok_view)
    course_url = f"/courses/{c1.id}/"
    path = f"{course_url}board/{m1.id}/edit/"
    kwargs = {"course_id": c1.id, "message_id": m1.id}

    assert view(_make_request(s1, path), **kwargs).status_code == 200
    _assert_redirect(view(_make_request(s3, path), **kwargs), course_url)
    _assert_redirect(view(_make_request(t1, path), **kwargs), course_url)
    _assert_redirect(
        view(
            _make_request(s1, f"/courses/0/board/{m1.id}/edit/"),
            course_id=0,
            message_id=m1.id,
        ),
        "/",
    )


def test_com09_author_or_course_teacher_required(t1, s1, s3, c1, m1):
    """TC-COM-09: FR-7.4, FR-7.5, NFR-SEC-02."""
    from common.permissions import message_author_or_course_teacher_required

    view = message_author_or_course_teacher_required(_ok_view)
    course_url = f"/courses/{c1.id}/"
    path = f"{course_url}board/{m1.id}/delete/"
    kwargs = {"course_id": c1.id, "message_id": m1.id}

    assert view(_make_request(s1, path), **kwargs).status_code == 200
    assert view(_make_request(t1, path), **kwargs).status_code == 200
    _assert_redirect(view(_make_request(s3, path), **kwargs), course_url)
    _assert_redirect(
        view(
            _make_request(s1, f"/courses/0/board/{m1.id}/delete/"),
            course_id=0,
            message_id=m1.id,
        ),
        "/",
    )


def test_com10_resource_must_belong_to_course(
    t1,
    t2,
    s1,
    c1,
    m1,
    c1_announcement,
    c1_assignment,
    c1_submission,
    c1_submission2,
    c2_announcement,
    c2_message,
    c2_s1_message,
    c2_assignment,
):
    """TC-COM-10: NFR-SEC-02."""
    from common.permissions import (
        course_teacher_required,
        member_required,
        message_author_or_course_teacher_required,
        message_author_required,
    )

    course_url = f"/courses/{c1.id}/"

    # target=None expects 200 (passing controls)
    cases = [
        (t1, {"course_id": c1.id, "announcement_id": c1_announcement.id}, None),
        (t1, {"course_id": c1.id, "message_id": m1.id}, None),
        (t1, {"course_id": c1.id, "assignment_id": c1_assignment.id}, None),
        (
            t1,
            {
                "course_id": c1.id,
                "assignment_id": c1_assignment.id,
                "submission_id": c1_submission.id,
            },
            None,
        ),
        (t1, {"course_id": c1.id, "announcement_id": c2_announcement.id}, course_url),
        (t1, {"course_id": c1.id, "message_id": c2_message.id}, course_url),
        (t1, {"course_id": c1.id, "assignment_id": c2_assignment.id}, course_url),
        (
            t1,
            {
                "course_id": c1.id,
                "assignment_id": c1_assignment.id,
                "submission_id": c1_submission2.id,
            },
            course_url,
        ),
        (t1, {"course_id": c1.id, "announcement_id": 0}, "/"),
        (t1, {"course_id": c1.id, "message_id": 0}, "/"),
        (t1, {"course_id": c1.id, "assignment_id": 0}, "/"),
        (
            t1,
            {"course_id": c1.id, "assignment_id": c1_assignment.id, "submission_id": 0},
            "/",
        ),
        (t2, {"course_id": c1.id, "announcement_id": c2_announcement.id}, "/"),
    ]

    for decorator in (member_required, course_teacher_required):
        view = decorator(_ok_view)
        for user, kwargs, target in cases:
            resp = view(_make_request(user, course_url), **kwargs)
            msg = f"{decorator.__name__}, user={user.account}, kwargs={kwargs}"
            if target is None:
                assert resp.status_code == 200, msg
            else:
                _assert_redirect(resp, target, msg)

    # s1 is a c1 member and the author, so only the course mismatch should block
    author_kwargs = {"course_id": c1.id, "message_id": c2_s1_message.id}
    for decorator in (message_author_required, message_author_or_course_teacher_required):
        view = decorator(_ok_view)
        resp = view(_make_request(s1, course_url), **author_kwargs)
        msg = f"{decorator.__name__}, user={s1.account}, kwargs={author_kwargs}"
        _assert_redirect(resp, course_url, msg)


def test_com11_unknown_url_redirects_to_course_list(client, settings, t1):
    """TC-COM-11: NFR-SEC-02, DD-9."""
    settings.DEBUG = False
    client.force_login(t1)

    _assert_redirect(client.get("/no-such-url/"), "/")