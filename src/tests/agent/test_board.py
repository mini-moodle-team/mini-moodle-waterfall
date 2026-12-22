"""board 留言板的測試（STS 4.4 TC-BRD-01～TC-BRD-09）。

留言板的子網址依實作決定（STS 4.4.9），因此以 reverse() 搭配 module-list.md 的 view 名稱
（命名空間 board）取得網址，網址參數為 course_id、message_id。
測試資料依 STS 4.0、4.4.4，使用 conftest.py 的 fixture（T1、T2、S1、S2、S3、C1、C2、M1、M3）。
"""
from datetime import datetime
from zoneinfo import ZoneInfo

import pytest
from django.urls import reverse
from django.utils import formats, timezone

from board.models import Message
from courses.models import Enrollment

BODY = "請問作業一的截止時間？"  # STS 4.4.5
EDITED_BODY = "已解決，謝謝"  # STS 4.4.5
ORIGINAL_BODY = "留言內容"  # conftest.py 建立 M1、M3 時的內容
COURSE_LIST = "/"
TAIPEI = ZoneInfo("Asia/Taipei")


def _course_page(course):
    return f"/courses/{course.pk}/"


def _board_url(course):
    return reverse("board:board_page", kwargs={"course_id": course.pk})


def _post_url(course):
    return reverse("board:post_message", kwargs={"course_id": course.pk})


def _edit_url(course, message):
    return reverse("board:edit_message",
                   kwargs={"course_id": course.pk, "message_id": message.pk})


def _delete_url(course, message):
    return reverse("board:delete_message",
                   kwargs={"course_id": course.pk, "message_id": message.pk})


def _content(response):
    return response.content.decode()


def _assert_redirects_to(response, url):
    # STS 4.0：回應為重新導向，且目的網址正確
    assert response.status_code in (301, 302, 303, 307, 308)
    assert response["Location"] == url


def _assert_unchanged(message):
    # STS 4.0：「拒絕」也要檢查資料庫沒有被修改
    assert Message.objects.filter(pk=message.pk).exists()
    message.refresh_from_db()
    assert message.body == ORIGINAL_BODY


def _shown_time(message):
    """發表時間在頁面上的文字。

    文件沒有規定時間格式；這裡採用 Django 範本直接輸出 DateTimeField 時的格式
    （台灣時間，依 LANGUAGE_CODE 的 DATETIME_FORMAT）。
    """
    return formats.localize(timezone.localtime(message.created_at))


def test_brd01_course_has_board(client, s1, c1):
    """TC-BRD-01"""
    board_url = _board_url(c1)
    client.force_login(s1)

    response = client.get(_course_page(c1))
    assert response.status_code == 200
    # 課程頁有留言板入口：頁面包含留言板的網址（不檢查連結文字）
    assert board_url in _content(response)

    assert client.get(board_url).status_code == 200


def test_brd02_member_posts_message(client, s1, t1, c1):
    """TC-BRD-02"""
    # 只送出內容，作者由伺服器以登入帳號指定
    client.force_login(s1)
    client.post(_post_url(c1), {"body": BODY})
    client.force_login(t1)
    client.post(_post_url(c1), {"body": BODY})

    messages = list(Message.objects.filter(course=c1).order_by("pk"))
    assert len(messages) == 2
    assert [m.author for m in messages] == [s1, t1]
    assert all(m.body == BODY for m in messages)

    response = client.get(_board_url(c1))
    assert response.status_code == 200
    content = _content(response)
    for message in messages:
        assert message.author.name in content
        assert _shown_time(message) in content
    # 輸入欄位與「送出」按鈕（EIR-8.4）
    assert 'name="body"' in content
    assert "送出" in content


@pytest.mark.usefixtures("m1", "m3")
def test_brd03_messages_flat_oldest_first(client, s1, t2, c1, c2):
    """TC-BRD-03"""
    # 每門課程有自己的留言板（FR-7.1）：C2 的留言不出現在 C1 的留言板
    other_body = "其他課程的留言"
    Message.objects.create(course=c2, author=t2, body=other_body)

    oldest = datetime(2026, 12, 2, 9, 0, tzinfo=TAIPEI)
    middle = datetime(2026, 12, 2, 10, 0, tzinfo=TAIPEI)
    newest = datetime(2026, 12, 2, 11, 0, tzinfo=TAIPEI)
    # 建立順序與時間順序不同，確認排序依 created_at 而不是建立順序
    for body, created_at in (("第三則留言", newest),
                             ("第一則留言", oldest),
                             ("第二則留言", middle)):
        Message.objects.create(
            course=c1, author=s1, body=body, created_at=created_at)

    client.force_login(s1)
    response = client.get(_board_url(c1))
    assert response.status_code == 200
    content = _content(response)

    positions = [content.find(body)
                 for body in ("第一則留言", "第二則留言", "第三則留言")]
    assert -1 not in positions
    assert positions == sorted(positions)
    assert other_body not in content
    # 沒有回覆特定留言的控制項（EIR-8.1）
    assert "回覆" not in content


@pytest.mark.usefixtures("m3")
def test_brd04_author_edits_and_deletes_own(client, s1, c1, m1):
    """TC-BRD-04"""
    client.force_login(s1)

    response = client.get(_edit_url(c1, m1))
    assert response.status_code == 200
    assert "儲存" in _content(response)

    client.post(_edit_url(c1, m1), {"body": EDITED_BODY})
    m1.refresh_from_db()
    assert m1.body == EDITED_BODY

    # 以 GET 開啟刪除網址不會刪除（architecture.md 3.1、EIR-12.1）
    client.get(_delete_url(c1, m1))
    assert Message.objects.filter(pk=m1.pk).exists()

    client.post(_delete_url(c1, m1))
    assert not Message.objects.filter(pk=m1.pk).exists()


def test_brd05_student_cannot_modify_others(client, s3, c1, m1):
    """TC-BRD-05"""
    client.force_login(s3)

    response = client.post(_edit_url(c1, m1), {"body": EDITED_BODY})
    _assert_redirects_to(response, _course_page(c1))
    _assert_unchanged(m1)

    response = client.post(_delete_url(c1, m1))
    _assert_redirects_to(response, _course_page(c1))
    _assert_unchanged(m1)


@pytest.mark.usefixtures("m3")
def test_brd06_teacher_deletes_but_cannot_edit_others(client, t1, c1, m1):
    """TC-BRD-06"""
    client.force_login(t1)

    response = client.post(_edit_url(c1, m1), {"body": EDITED_BODY})
    _assert_redirects_to(response, _course_page(c1))
    _assert_unchanged(m1)

    client.post(_delete_url(c1, m1))
    assert not Message.objects.filter(pk=m1.pk).exists()


def test_brd07_control_visibility(client, s1, s3, t1, c1, m1, m3):
    """TC-BRD-07"""
    # 以頁面是否包含該則留言的編輯網址、刪除網址判斷是否看到控制項
    controls = {
        "edit_m1": _edit_url(c1, m1),
        "delete_m1": _delete_url(c1, m1),
        "edit_m3": _edit_url(c1, m3),
        "delete_m3": _delete_url(c1, m3),
    }
    expected = {
        s1: {"edit_m1", "delete_m1"},
        s3: {"edit_m3", "delete_m3"},
        t1: {"delete_m1", "delete_m3"},
    }
    for user, visible in expected.items():
        client.force_login(user)
        response = client.get(_board_url(c1))
        assert response.status_code == 200
        content = _content(response)
        shown = {name for name, url in controls.items() if url in content}
        assert shown == visible, user.account


@pytest.mark.usefixtures("m3")
def test_brd08_withdrawn_author_cannot_modify(client, s1, c1, m1):
    """TC-BRD-08"""
    # 退出課程：直接刪除 S1 在 C1 的 Enrollment（STS 4.4.2）
    Enrollment.objects.filter(student=s1, course=c1).delete()
    client.force_login(s1)

    response = client.post(_edit_url(c1, m1), {"body": EDITED_BODY})
    _assert_redirects_to(response, COURSE_LIST)
    _assert_unchanged(m1)

    response = client.post(_delete_url(c1, m1))
    _assert_redirects_to(response, COURSE_LIST)
    _assert_unchanged(m1)

    # 退出後不能進入課程（FR-4.7）：不能開啟留言板，也不能發表留言
    _assert_redirects_to(client.get(_board_url(c1)), COURSE_LIST)

    count = Message.objects.filter(course=c1).count()
    response = client.post(_post_url(c1), {"body": BODY})
    _assert_redirects_to(response, COURSE_LIST)
    assert Message.objects.filter(course=c1).count() == count


@pytest.mark.usefixtures("m1", "m3")
def test_brd09_message_must_belong_to_course(client, t1, c1, c2_message):
    """TC-BRD-09"""
    client.force_login(t1)

    # C1 的網址、C2 留言的編號
    response = client.post(_delete_url(c1, c2_message))
    _assert_redirects_to(response, _course_page(c1))
    assert Message.objects.filter(pk=c2_message.pk).exists()
