"""announcements 公告的測試（STS 4.3 TC-ANN-01～TC-ANN-06）。

公告的子網址依實作決定（STS 4.3.9），因此以 reverse() 搭配 module-list.md 的 view 名稱
（命名空間 announcements）取得網址，網址參數為 course_id、announcement_id。
測試資料依 STS 4.0、4.3.4，使用 conftest.py 的 fixture（T1、S1、C1、C2、
c1_announcement、c2_announcement）。
"""
from datetime import datetime
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

import pytest
from django.urls import reverse

from announcements.models import Announcement

TITLE = "期末考時間"  # STS 4.3.5
BODY = "12/20 上課時間考試"  # STS 4.3.5
ORIGINAL_TITLE = "公告"  # conftest.py 建立公告時的標題
ORIGINAL_BODY = "公告內容"  # conftest.py 建立公告時的內容
EDITED_TITLE = "期末考時間異動"
EDITED_BODY = "12/27 上課時間考試"
TAIPEI = ZoneInfo("Asia/Taipei")


def _course_page(course):
    return f"/courses/{course.pk}/"


def _create_url(course):
    return reverse("announcements:create_announcement",
                   kwargs={"course_id": course.pk})


def _edit_url(course, announcement):
    return reverse("announcements:edit_announcement",
                   kwargs={"course_id": course.pk,
                           "announcement_id": announcement.pk})


def _delete_url(course, announcement):
    return reverse("announcements:delete_announcement",
                   kwargs={"course_id": course.pk,
                           "announcement_id": announcement.pk})


def _content(response):
    return response.content.decode("utf-8")


def _assert_redirects_to(response, url):
    # STS 4.0：回應為重新導向，且目的網址正確
    assert response.status_code in (301, 302, 303, 307, 308)
    assert response["Location"] == url


def _assert_unchanged(announcement):
    # STS 4.0：「拒絕」也要檢查資料庫沒有被修改
    assert Announcement.objects.filter(pk=announcement.pk).exists()
    announcement.refresh_from_db()
    assert announcement.title == ORIGINAL_TITLE
    assert announcement.body == ORIGINAL_BODY


class _FormInspectParser(HTMLParser):
    """解析 HTML 中的表單、送出按鈕與欄位初始值。"""

    def __init__(self):
        super().__init__()
        self.forms = []
        self.submit_labels = []
        self.input_values = {}
        self.textarea_values = {}
        self._in_submit_button = False
        self._button_text = []
        self._textarea_name = None
        self._textarea_text = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        if tag == "form":
            self.forms.append(attr_map)
        elif tag == "button":
            btn_type = (attr_map.get("type") or "submit").lower()
            if btn_type == "submit":
                self._in_submit_button = True
                self._button_text = []
        elif tag == "input":
            input_type = (attr_map.get("type") or "text").lower()
            if input_type == "submit" and "value" in attr_map:
                self.submit_labels.append(attr_map["value"].strip())
            if "name" in attr_map:
                self.input_values[attr_map["name"]] = attr_map.get("value", "")
        elif tag == "textarea" and "name" in attr_map:
            self._textarea_name = attr_map["name"]
            self._textarea_text = []

    def handle_data(self, data):
        if self._in_submit_button:
            self._button_text.append(data)
        if self._textarea_name is not None:
            self._textarea_text.append(data)

    def handle_endtag(self, tag):
        if tag == "button" and self._in_submit_button:
            self.submit_labels.append("".join(self._button_text).strip())
            self._in_submit_button = False
        elif tag == "textarea" and self._textarea_name is not None:
            self.textarea_values[self._textarea_name] = (
                "".join(self._textarea_text).strip()
            )
            self._textarea_name = None


def _parse_html(html):
    parser = _FormInspectParser()
    parser.feed(html)
    return parser


def _assert_submit_button(html, label):
    """確認頁面有指定文字的送出按鈕（不是頁面其他地方的文字）。"""
    parser = _parse_html(html)
    assert label in parser.submit_labels


def _assert_delete_form_has_confirm(html, delete_url):
    """確認指向 delete_url 的刪除表單有非空的 data-confirm 說明文字（EIR-12.1）。"""
    parser = _parse_html(html)
    matching_forms = [
        f for f in parser.forms if f.get("action") == delete_url
    ]
    assert matching_forms
    assert any((f.get("data-confirm") or "").strip() for f in matching_forms)


def test_ann01_teacher_posts_announcement(client, t1, c1):
    """TC-ANN-01：教師發布公告（FR-6.1、EIR-7.2）。"""
    client.force_login(t1)
    create_url = _create_url(c1)

    # 開啟發布公告表單：有標題、內容欄位與「發布」送出按鈕（EIR-7.2）
    get_res = client.get(create_url)
    assert get_res.status_code == 200
    form_html = _content(get_res)
    assert 'name="title"' in form_html
    assert 'name="body"' in form_html
    _assert_submit_button(form_html, "發布")

    # 送出標題與內容：建立一則屬於 C1 的公告並導回課程頁
    post_res = client.post(create_url, {"title": TITLE, "body": BODY})
    _assert_redirects_to(post_res, _course_page(c1))

    announcements = list(Announcement.objects.filter(course=c1))
    assert len(announcements) == 1
    assert announcements[0].title == TITLE
    assert announcements[0].body == BODY


def test_ann02_teacher_edits_and_deletes(client, t1, c1, c1_announcement):
    """TC-ANN-02：教師編輯與刪除公告（FR-6.2、EIR-7.2、EIR-12.1）。"""
    other_announcement = Announcement.objects.create(
        course=c1, title="另一則公告", body="保留的內容")

    client.force_login(t1)
    edit_url = _edit_url(c1, c1_announcement)
    delete_url = _delete_url(c1, c1_announcement)

    # 教師的課程頁中，刪除公告的表單有非空的 data-confirm 說明文字（EIR-12.1）
    course_res = client.get(_course_page(c1))
    assert course_res.status_code == 200
    _assert_delete_form_has_confirm(_content(course_res), delete_url)

    # 開啟編輯表單：有「儲存」送出按鈕，且表單帶有原公告的標題與內容（EIR-7.2、SDS 4.3.3）
    get_res = client.get(edit_url)
    assert get_res.status_code == 200
    edit_html = _content(get_res)
    _assert_submit_button(edit_html, "儲存")
    parsed_edit = _parse_html(edit_html)
    assert parsed_edit.input_values.get("title") == ORIGINAL_TITLE
    assert parsed_edit.textarea_values.get("body") == ORIGINAL_BODY

    # 儲存新內容：內容已更新並導回課程頁
    post_res = client.post(
        edit_url, {"title": EDITED_TITLE, "body": EDITED_BODY})
    _assert_redirects_to(post_res, _course_page(c1))
    c1_announcement.refresh_from_db()
    assert c1_announcement.title == EDITED_TITLE
    assert c1_announcement.body == EDITED_BODY

    # 以 GET 開啟刪除網址不會刪除（architecture.md 3.1、EIR-12.1）
    client.get(delete_url)
    assert Announcement.objects.filter(pk=c1_announcement.pk).exists()

    # 以 POST 刪除：目標公告不存在、另一則公告仍存在，並導回課程頁
    del_res = client.post(delete_url)
    _assert_redirects_to(del_res, _course_page(c1))
    assert not Announcement.objects.filter(pk=c1_announcement.pk).exists()
    assert Announcement.objects.filter(pk=other_announcement.pk).exists()


def test_ann03_announcements_newest_first(client, s1, c1, c2):
    """TC-ANN-03：課程頁依時間由新到舊顯示所有公告（FR-6.3、EIR-5.2、EIR-7.1）。"""
    # 每則公告屬於一門課程（FR-6.1）：C2 的公告不出現在 C1 課程頁
    other_title = "其他課程的公告"
    Announcement.objects.create(
        course=c2, title=other_title, body="不應出現在 C1")

    oldest = datetime(2026, 12, 2, 9, 0, tzinfo=TAIPEI)
    middle = datetime(2026, 12, 2, 10, 0, tzinfo=TAIPEI)
    newest = datetime(2026, 12, 2, 11, 0, tzinfo=TAIPEI)
    # 建立順序與時間順序不同，確認排序依 created_at 由新到舊（STS 4.3.9）
    for title, body, created_at in (
        ("第二則公告", "中間的內容", middle),
        ("第一則公告", "最舊的內容", oldest),
        ("第三則公告", "最新的內容", newest),
    ):
        Announcement.objects.create(
            course=c1, title=title, body=body, created_at=created_at)

    client.force_login(s1)
    response = client.get(_course_page(c1))
    assert response.status_code == 200
    content = _content(response)

    # 三則公告全部顯示，順序由新到舊
    positions = [content.find(t) for t in ("第三則公告", "第二則公告", "第一則公告")]
    assert -1 not in positions
    assert positions == sorted(positions)
    assert "最新的內容" in content
    assert "中間的內容" in content
    assert "最舊的內容" in content
    assert other_title not in content

    # 頁面有成員名單、留言板、作業的入口（EIR-5.2）
    assert f"/courses/{c1.pk}/members/" in content
    assert f"/courses/{c1.pk}/board/" in content
    assert f"/courses/{c1.pk}/assignments/" in content


def test_ann04_no_notification_sent(client, t1, c1, mailoutbox):
    """TC-ANN-04：發布公告不寄送任何通知（FR-6.3、EIR-15.5、EIR-14.4）。"""
    client.force_login(t1)
    client.post(_create_url(c1), {"title": TITLE, "body": BODY})

    # 確認公告確實發布成功，且沒有寄出任何電子郵件
    assert Announcement.objects.filter(course=c1, title=TITLE).exists()
    assert len(mailoutbox) == 0


def test_ann05_student_cannot_manage_announcements(
        client, t1, s1, c1, c1_announcement):
    """TC-ANN-05：學生不能發布、編輯、刪除公告（FR-6.4、EIR-7.2、NFR-SEC-02）。"""
    create_url = _create_url(c1)
    edit_url = _edit_url(c1, c1_announcement)
    delete_url = _delete_url(c1, c1_announcement)

    # 對照：該課程的教師在課程頁看得到發布、編輯、刪除控制項（EIR-7.2）
    client.force_login(t1)
    t1_res = client.get(_course_page(c1))
    assert t1_res.status_code == 200
    t1_html = _content(t1_res)
    assert create_url in t1_html
    assert edit_url in t1_html
    assert delete_url in t1_html

    # S1 在課程頁看不到發布、編輯、刪除控制項
    client.force_login(s1)
    s1_res = client.get(_course_page(c1))
    assert s1_res.status_code == 200
    s1_html = _content(s1_res)
    assert create_url not in s1_html
    assert edit_url not in s1_html
    assert delete_url not in s1_html

    # S1 送出發布、編輯、刪除公告的請求都導回 C1 課程頁，公告資料不變
    count = Announcement.objects.filter(course=c1).count()
    _assert_redirects_to(client.get(create_url), _course_page(c1))
    _assert_redirects_to(
        client.post(create_url, {"title": TITLE, "body": BODY}),
        _course_page(c1),
    )
    assert Announcement.objects.filter(course=c1).count() == count

    _assert_redirects_to(client.get(edit_url), _course_page(c1))
    _assert_redirects_to(
        client.post(edit_url, {"title": EDITED_TITLE, "body": EDITED_BODY}),
        _course_page(c1),
    )
    _assert_unchanged(c1_announcement)

    _assert_redirects_to(client.post(delete_url), _course_page(c1))
    _assert_unchanged(c1_announcement)


@pytest.mark.usefixtures("c1_announcement")
def test_ann06_announcement_must_belong_to_course(
        client, t1, c1, c2_announcement):
    """TC-ANN-06：不能透過其他課程的網址操作公告（NFR-SEC-02）。"""
    client.force_login(t1)

    # C1 的網址、C2 公告的編號
    edit_url = _edit_url(c1, c2_announcement)
    delete_url = _delete_url(c1, c2_announcement)

    _assert_redirects_to(client.get(edit_url), _course_page(c1))
    _assert_redirects_to(
        client.post(edit_url, {"title": EDITED_TITLE, "body": EDITED_BODY}),
        _course_page(c1),
    )
    _assert_unchanged(c2_announcement)

    _assert_redirects_to(client.post(delete_url), _course_page(c1))
    _assert_unchanged(c2_announcement)
