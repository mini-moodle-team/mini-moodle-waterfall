"""assignments 作業管理與權限的測試（STS 4.5 TC-ASG-01～05、16～18）。

作業的子網址依實作決定（STS 4.5.9），因此以 reverse() 搭配 module-list.md 的 view 名稱
（命名空間 assignments）取得網址，網址參數為 course_id、assignment_id、submission_id。
測試資料依 STS 4.0、4.5.4，使用 conftest.py 的 fixture，上傳檔案改存於 tmp_path，
不寫入 src/uploads/。
"""
from datetime import datetime
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import formats, timezone

from assignments.models import Assignment, Submission

TAIPEI = ZoneInfo("Asia/Taipei")
DUE_AT = datetime(2026, 12, 31, 23, 59, tzinfo=TAIPEI)
DUE_AT_INPUT = "2026-12-31T23:59"
ATTACHMENT_BYTES = b"%PDF-1.4\n% test attachment\n"
SUBMISSION_BYTES = b"%PDF-1.4\n% test submission\n"


def _course_page(course):
    return f"/courses/{course.pk}/"


def _list_url(course):
    return reverse("assignments:assignment_list", kwargs={"course_id": course.pk})


def _detail_url(course, assignment):
    return reverse(
        "assignments:assignment_detail",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _create_url(course):
    return reverse("assignments:create_assignment", kwargs={"course_id": course.pk})


def _edit_url(course, assignment):
    return reverse(
        "assignments:edit_assignment",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _delete_url(course, assignment):
    return reverse(
        "assignments:delete_assignment",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _download_attachment_url(course, assignment):
    return reverse(
        "assignments:download_attachment",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _submit_url(course, assignment):
    return reverse(
        "assignments:submit",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _status_table_url(course, assignment):
    return reverse(
        "assignments:status_table",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _grade_url(course, assignment, submission):
    return reverse(
        "assignments:grade",
        kwargs={
            "course_id": course.pk,
            "assignment_id": assignment.pk,
            "submission_id": submission.pk,
        },
    )


def _content(response):
    return response.content.decode("utf-8")


def _response_bytes(response):
    if getattr(response, "streaming", False):
        return b"".join(response.streaming_content)
    return response.content


def _assert_redirects(response):
    assert response.status_code in (301, 302, 303, 307, 308)


def _assert_redirects_to(response, url):
    # STS 4.0：回應為重新導向，且目的網址正確
    _assert_redirects(response)
    assert response["Location"] == url


def _shown_time(dt):
    """截止時間在頁面上的文字（沿用 Django zh-hant 預設格式，台灣時間）。"""
    return formats.localize(timezone.localtime(dt))


def _make_a1(
    course,
    tmp_path,
    *,
    title="作業一",
    description="請完成第一份作業",
    stored_name=None,
):
    stored_name = stored_name or f"a1-{course.pk}-stored.pdf"
    (tmp_path / stored_name).write_bytes(ATTACHMENT_BYTES)
    return Assignment.objects.create(
        course=course,
        title=title,
        description=description,
        due_at=DUE_AT,
        max_score=100,
        attachment_original_name="hw1.pdf",
        attachment_stored_name=stored_name,
        grades_published=False,
    )


def _make_submission(assignment, student, tmp_path, *, stored_name, score=None, comment=""):
    (tmp_path / stored_name).write_bytes(SUBMISSION_BYTES)
    return Submission.objects.create(
        assignment=assignment,
        student=student,
        original_name="hw1.pdf",
        stored_name=stored_name,
        submitted_at=datetime(2026, 12, 20, 12, 0, tzinfo=TAIPEI),
        score=score,
        comment=comment,
    )


class _FormInspectParser(HTMLParser):
    """解析 HTML 中的表單、送出按鈕、欄位初始值與可見文字。"""

    def __init__(self):
        super().__init__()
        self.forms = []
        self.submit_labels = []
        self.input_values = {}
        self._visible_chunks = []
        self._in_submit_button = False
        self._button_text = []

    @property
    def visible_text(self):
        return " ".join("".join(self._visible_chunks).split())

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

    def handle_data(self, data):
        self._visible_chunks.append(data)
        if self._in_submit_button:
            self._button_text.append(data)

    def handle_endtag(self, tag):
        if tag == "button" and self._in_submit_button:
            self.submit_labels.append("".join(self._button_text).strip())
            self._in_submit_button = False


def _parse_html(html):
    parser = _FormInspectParser()
    parser.feed(html)
    return parser


def _assert_submit_button(html, label):
    parser = _parse_html(html)
    assert label in parser.submit_labels


def test_asg01_teacher_creates_assignment(client, t1, c1, settings, tmp_path):
    """TC-ASG-01：教師建立作業（FR-8.1、EIR-9.3）。"""
    settings.MEDIA_ROOT = tmp_path
    client.force_login(t1)
    create_url = _create_url(c1)

    # 表單有標題、說明、截止時間、滿分、附件欄位與「建立作業」按鈕（EIR-9.3），
    # 且為 POST + multipart/form-data 才能上傳檔案
    get_res = client.get(create_url)
    assert get_res.status_code == 200
    form_html = _content(get_res)
    for field in ("title", "description", "due_at", "max_score", "attachment"):
        assert f'name="{field}"' in form_html
    parsed_form = _parse_html(form_html)
    assert any(
        (f.get("method") or "").lower() == "post"
        and (f.get("enctype") or "").lower() == "multipart/form-data"
        for f in parsed_form.forms
    )
    _assert_submit_button(form_html, "建立作業")

    # 送出合法資料與 PDF 附件：建立屬於 C1 的作業並儲存附件與截止時間（台灣時間）
    pdf = SimpleUploadedFile("hw1.pdf", ATTACHMENT_BYTES, content_type="application/pdf")
    post_res = client.post(
        create_url,
        {
            "title": "作業一",
            "description": "請繳交 PDF",
            "due_at": DUE_AT_INPUT,
            "max_score": 100,
            "attachment": pdf,
        },
    )
    _assert_redirects(post_res)

    assignments = list(Assignment.objects.filter(course=c1))
    assert len(assignments) == 1
    created = assignments[0]
    assert created.title == "作業一"
    assert created.description == "請繳交 PDF"
    assert created.due_at == DUE_AT
    assert created.max_score == 100
    assert created.attachment_original_name == "hw1.pdf"
    assert created.attachment_stored_name
    assert created.attachment_stored_name != "hw1.pdf"
    assert (tmp_path / created.attachment_stored_name).read_bytes() == ATTACHMENT_BYTES


def test_asg02_attachment_optional(client, t1, s1, c1, settings, tmp_path):
    """TC-ASG-02：附件為選填（FR-8.1、FR-8.3、EIR-9.2、DD-4）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_a1(c1, tmp_path)

    # T1 建立不附附件的作業
    client.force_login(t1)
    post_res = client.post(
        _create_url(c1),
        {
            "title": "無附件作業",
            "description": "題目直接寫在說明中",
            "due_at": DUE_AT_INPUT,
            "max_score": 100,
        },
    )
    _assert_redirects(post_res)
    no_attach = Assignment.objects.get(course=c1, title="無附件作業")
    assert no_attach.attachment_original_name == ""
    assert no_attach.attachment_stored_name == ""

    # S1 開啟沒有附件的作業不顯示下載按鈕，開啟 A1 顯示下載按鈕（DD-4）
    client.force_login(s1)
    no_attach_res = client.get(_detail_url(c1, no_attach))
    assert no_attach_res.status_code == 200
    assert _download_attachment_url(c1, no_attach) not in _content(no_attach_res)

    a1_res = client.get(_detail_url(c1, a1))
    assert a1_res.status_code == 200
    assert _download_attachment_url(c1, a1) in _content(a1_res)


def test_asg03_teacher_edits_and_deletes(client, t1, c1, settings, tmp_path):
    """TC-ASG-03：教師編輯與刪除作業（FR-8.2、EIR-9.3、EIR-12.1）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_a1(c1, tmp_path)
    other_a = _make_a1(
        c1,
        tmp_path,
        title="另一份作業",
        description="不應被刪除",
        stored_name="other-a-stored.pdf",
    )

    client.force_login(t1)
    edit_url = _edit_url(c1, a1)
    delete_url = _delete_url(c1, a1)

    # 編輯表單有「儲存」按鈕，並帶入原標題
    get_res = client.get(edit_url)
    assert get_res.status_code == 200
    edit_html = _content(get_res)
    _assert_submit_button(edit_html, "儲存")
    assert _parse_html(edit_html).input_values.get("title") == a1.title

    # 儲存新標題
    post_res = client.post(
        edit_url,
        {
            "title": "作業一（已更新）",
            "description": a1.description,
            "due_at": DUE_AT_INPUT,
            "max_score": a1.max_score,
        },
    )
    _assert_redirects(post_res)
    a1.refresh_from_db()
    assert a1.title == "作業一（已更新）"

    # 以 GET 開啟刪除網址不刪除作業（EIR-12.1）
    client.get(delete_url)
    assert Assignment.objects.filter(pk=a1.pk).exists()

    # 以 POST 刪除作業：A1 與其附件被刪除，另一份作業仍存在
    attachment_path = tmp_path / a1.attachment_stored_name
    del_res = client.post(delete_url)
    _assert_redirects(del_res)
    assert not Assignment.objects.filter(pk=a1.pk).exists()
    assert not attachment_path.exists()
    assert Assignment.objects.filter(pk=other_a.pk).exists()


def test_asg04_max_score_not_below_given_scores(client, t1, s1, c1, settings, tmp_path):
    """TC-ASG-04：滿分不得低於已給的最高分（FR-8.2、FR-8.9、DD-10）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_a1(c1, tmp_path)
    _make_submission(a1, s1, tmp_path, stored_name="s1-sub.pdf", score=85)

    client.force_login(t1)
    edit_url = _edit_url(c1, a1)

    # 改為 80（低於已給的 85）：拒絕儲存，滿分欄旁有錯誤原因，滿分仍為 100
    reject_res = client.post(
        edit_url,
        {
            "title": a1.title,
            "description": a1.description,
            "due_at": DUE_AT_INPUT,
            "max_score": 80,
        },
    )
    assert reject_res.status_code == 200
    assert "max_score" in reject_res.context["form"].errors
    a1.refresh_from_db()
    assert a1.max_score == 100

    # 改為 85（等於已給最高分）：儲存成功
    ok_res = client.post(
        edit_url,
        {
            "title": a1.title,
            "description": a1.description,
            "due_at": DUE_AT_INPUT,
            "max_score": 85,
        },
    )
    _assert_redirects(ok_res)
    a1.refresh_from_db()
    assert a1.max_score == 85


def test_asg05_member_views_and_downloads(client, s1, c1, c2, settings, tmp_path):
    """TC-ASG-05：課程成員查看作業與下載附件（FR-8.3、EIR-9.1、EIR-9.2、EIR-14.2、EIR-15.3）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_a1(c1, tmp_path, title="期末作業", description="請附上說明文件")
    other_course_a = _make_a1(c2, tmp_path, title="其他課程的作業")

    client.force_login(s1)

    # 作業列表顯示 A1 的標題與截止時間，不顯示其他課程的作業
    list_res = client.get(_list_url(c1))
    assert list_res.status_code == 200
    list_html = _content(list_res)
    assert a1.title in list_html
    assert _shown_time(a1.due_at) in list_html
    assert other_course_a.title not in list_html

    # 作業內容頁顯示說明、滿分與下載附件按鈕（滿分在可見文字中比對，避免誤中 CSRF token）
    detail_res = client.get(_detail_url(c1, a1))
    assert detail_res.status_code == 200
    detail_html = _content(detail_res)
    detail_text = _parse_html(detail_html).visible_text
    assert a1.description in detail_text
    assert str(a1.max_score) in detail_text
    assert _download_attachment_url(c1, a1) in detail_html

    # 下載附件：逐位元組與上傳內容相同，並以原始檔名下載
    dl_res = client.get(_download_attachment_url(c1, a1))
    assert dl_res.status_code == 200
    assert _response_bytes(dl_res) == ATTACHMENT_BYTES
    assert "hw1.pdf" in dl_res.get("Content-Disposition", "")


def test_asg16_delete_removes_submissions(client, t1, s1, s3, c1, settings, tmp_path):
    """TC-ASG-16：刪除作業一併刪除繳交（FR-8.15）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_a1(c1, tmp_path)
    sub_s1 = _make_submission(
        a1, s1, tmp_path, stored_name="sub-s1.pdf", score=85, comment="很好"
    )
    sub_s3 = _make_submission(a1, s3, tmp_path, stored_name="sub-s3.pdf")
    a1_pk = a1.pk

    client.force_login(t1)
    del_res = client.post(_delete_url(c1, a1))
    _assert_redirects(del_res)

    assert not Assignment.objects.filter(pk=a1_pk).exists()
    assert Submission.objects.filter(assignment_id=a1_pk).count() == 0
    assert not (tmp_path / a1.attachment_stored_name).exists()
    assert not (tmp_path / sub_s1.stored_name).exists()
    assert not (tmp_path / sub_s3.stored_name).exists()


def test_asg17_assignment_permissions(client, t1, s1, s2, c1, c2, settings, tmp_path):
    """TC-ASG-17：作業相關操作的權限（EIR-9.3、NFR-SEC-02）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_a1(c1, tmp_path)
    a2 = _make_a1(c2, tmp_path, title="C2 的作業")
    sub_s1 = _make_submission(a1, s1, tmp_path, stored_name="sub-s1.pdf", score=70)

    create_url = _create_url(c1)
    edit_url = _edit_url(c1, a1)
    delete_url = _delete_url(c1, a1)
    status_url = _status_table_url(c1, a1)
    grade_url = _grade_url(c1, a1, sub_s1)

    # 對照：教師看得到建立、編輯、刪除控制項（EIR-9.3）
    client.force_login(t1)
    assert create_url in _content(client.get(_list_url(c1)))
    t1_detail_html = _content(client.get(_detail_url(c1, a1)))
    assert edit_url in t1_detail_html
    assert delete_url in t1_detail_html

    # S1 看不到建立、編輯、刪除控制項
    client.force_login(s1)
    assert create_url not in _content(client.get(_list_url(c1)))
    s1_detail_html = _content(client.get(_detail_url(c1, a1)))
    assert edit_url not in s1_detail_html
    assert delete_url not in s1_detail_html

    # S1 開啟教師限定網址皆導回 C1 課程頁且資料不變
    count_before = Assignment.objects.filter(course=c1).count()
    _assert_redirects_to(client.get(create_url), _course_page(c1))
    _assert_redirects_to(
        client.post(
            create_url,
            {
                "title": "學生不應建立",
                "description": "",
                "due_at": DUE_AT_INPUT,
                "max_score": 100,
            },
        ),
        _course_page(c1),
    )
    assert Assignment.objects.filter(course=c1).count() == count_before

    _assert_redirects_to(client.get(edit_url), _course_page(c1))
    _assert_redirects_to(
        client.post(
            edit_url,
            {
                "title": "學生不應修改",
                "description": a1.description,
                "due_at": DUE_AT_INPUT,
                "max_score": 100,
            },
        ),
        _course_page(c1),
    )
    a1.refresh_from_db()
    assert a1.title == "作業一"

    _assert_redirects_to(client.post(delete_url), _course_page(c1))
    assert Assignment.objects.filter(pk=a1.pk).exists()

    _assert_redirects_to(client.get(status_url), _course_page(c1))

    _assert_redirects_to(
        client.post(grade_url, {"score": 100, "comment": "自評"}),
        _course_page(c1),
    )
    sub_s1.refresh_from_db()
    assert sub_s1.score == 70

    # T1（課程教師）不能繳交作業：導回 / 且不建立繳交（FR-8.4）
    client.force_login(t1)
    teacher_pdf = SimpleUploadedFile(
        "hw1.pdf", SUBMISSION_BYTES, content_type="application/pdf"
    )
    _assert_redirects_to(client.post(_submit_url(c1, a1), {"file": teacher_pdf}), "/")
    assert not Submission.objects.filter(assignment=a1, student=t1).exists()

    # T1 以 C1 網址、C2 作業編號開啟作業頁：導回 C1 課程頁
    _assert_redirects_to(client.get(_detail_url(c1, a2)), _course_page(c1))

    # 非課程成員 S2 下載附件：導回 /（NFR-SEC-02）
    client.force_login(s2)
    _assert_redirects_to(client.get(_download_attachment_url(c1, a1)), "/")

    # S1 以 C1 網址、C2 作業編號繳交：導回 C1 課程頁且不建立繳交
    client.force_login(s1)
    pdf = SimpleUploadedFile("hw1.pdf", SUBMISSION_BYTES, content_type="application/pdf")
    _assert_redirects_to(
        client.post(_submit_url(c1, a2), {"file": pdf}),
        _course_page(c1),
    )
    assert not Submission.objects.filter(assignment=a2, student=s1).exists()


def test_asg18_confirmation_texts(client, t1, s1, c1, settings, tmp_path):
    """TC-ASG-18：刪除作業與重新繳交的確認說明（FR-8.2、FR-8.6、FR-8.15、EIR-12.1、EIR-12.2）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_a1(c1, tmp_path)
    _make_submission(a1, s1, tmp_path, stored_name="sub-s1.pdf")

    # T1 的作業頁包含刪除作業的確認說明（說明所有繳交檔案、分數與評語將一併刪除）
    client.force_login(t1)
    t1_res = client.get(_detail_url(c1, a1))
    assert t1_res.status_code == 200
    t1_forms = _parse_html(_content(t1_res)).forms
    delete_forms = [f for f in t1_forms if f.get("action") == _delete_url(c1, a1)]
    assert delete_forms
    delete_confirm = (delete_forms[0].get("data-confirm") or "").strip()
    assert delete_confirm
    assert "繳交" in delete_confirm
    assert "分數" in delete_confirm
    assert "評語" in delete_confirm

    # S1 繳交後開啟作業頁包含重新繳交（覆蓋已繳交檔案）的確認說明
    client.force_login(s1)
    s1_res = client.get(_detail_url(c1, a1))
    assert s1_res.status_code == 200
    s1_forms = _parse_html(_content(s1_res)).forms
    submit_forms = [f for f in s1_forms if f.get("action") == _submit_url(c1, a1)]
    assert submit_forms
    resubmit_confirm = (submit_forms[0].get("data-confirm") or "").strip()
    assert resubmit_confirm
    assert "覆蓋" in resubmit_confirm
