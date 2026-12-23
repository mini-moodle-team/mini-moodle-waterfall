"""assignments 學生繳交、遲交、重繳、下載與檔案驗證的測試（STS 4.5 TC-ASG-06～09、14）。

作業的子網址依實作決定（STS 4.5.9），以 reverse() 搭配命名空間 assignments 取得網址。
上傳檔案改存於 tmp_path，不寫入 src/uploads/。
"""
from datetime import datetime, timedelta
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse

from accounts.models import Role, User
from assignments.models import Assignment, Submission
from courses.models import Enrollment

TAIPEI = ZoneInfo("Asia/Taipei")
DUE_AT = datetime(2026, 12, 31, 23, 59, tzinfo=TAIPEI)
DUE_AT_INPUT = "2026-12-31T23:59"
MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10,485,760 bytes（STS 4.5.9）
PDF_BYTES_V1 = b"%PDF-1.4\n% submission v1\n"
PDF_BYTES_V2 = b"%PDF-1.4\n% submission v2\n"


def _course_page(course):
    return f"/courses/{course.pk}/"


def _detail_url(course, assignment):
    return reverse(
        "assignments:assignment_detail",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _create_url(course):
    return reverse("assignments:create_assignment", kwargs={"course_id": course.pk})


def _submit_url(course, assignment):
    return reverse(
        "assignments:submit",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _download_submission_url(course, assignment, submission):
    return reverse(
        "assignments:download_submission",
        kwargs={
            "course_id": course.pk,
            "assignment_id": assignment.pk,
            "submission_id": submission.pk,
        },
    )


def _status_table_url(course, assignment):
    return reverse(
        "assignments:status_table",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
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
    _assert_redirects(response)
    assert response["Location"] == url


def _make_assignment(course, *, due_at=DUE_AT):
    return Assignment.objects.create(
        course=course,
        title="作業一",
        description="作業說明",
        due_at=due_at,
        max_score=100,
        grades_published=False,
    )


class _SubmitFormParser(HTMLParser):
    """解析繳交表單的屬性、檔案上傳控制項與送出按鈕。"""

    def __init__(self):
        super().__init__()
        self.forms = []
        self.file_inputs = []
        self.submit_labels = []
        self._in_submit_button = False
        self._button_text = []

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        if tag == "form":
            self.forms.append(attr_map)
        elif tag == "input":
            input_type = (attr_map.get("type") or "text").lower()
            if input_type == "file":
                self.file_inputs.append(attr_map)
            elif input_type == "submit" and "value" in attr_map:
                self.submit_labels.append(attr_map["value"].strip())
        elif tag == "button":
            btn_type = (attr_map.get("type") or "submit").lower()
            if btn_type == "submit":
                self._in_submit_button = True
                self._button_text = []

    def handle_data(self, data):
        if self._in_submit_button:
            self._button_text.append(data)

    def handle_endtag(self, tag):
        if tag == "button" and self._in_submit_button:
            self.submit_labels.append("".join(self._button_text).strip())
            self._in_submit_button = False


def _assert_field_error_displayed(response, field_name):
    """確認指定欄位有表單錯誤，且錯誤原因文字顯示在頁面上（EIR-9.4）。"""
    errors = response.context["form"].errors.get(field_name)
    assert errors
    html = _content(response)
    assert any(str(err) in html for err in errors)


def test_asg06_student_submits_pdf(client, s1, c1, settings, tmp_path):
    """TC-ASG-06：學生上傳檔案繳交作業（FR-8.4、EIR-10.1、EIR-15.3）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_assignment(c1)

    client.force_login(s1)

    # 學生的作業頁有檔案上傳控制項、繳交按鈕，且表單為 POST + multipart/form-data（EIR-10.1）
    submit_url = _submit_url(c1, a1)
    detail_res = client.get(_detail_url(c1, a1))
    assert detail_res.status_code == 200
    detail_html = _content(detail_res)
    parser = _SubmitFormParser()
    parser.feed(detail_html)
    assert any(
        f.get("action") == submit_url
        and (f.get("method") or "").lower() == "post"
        and (f.get("enctype") or "").lower() == "multipart/form-data"
        for f in parser.forms
    )
    assert any(inp.get("name") == "file" for inp in parser.file_inputs)
    assert any("繳交" in label for label in parser.submit_labels)

    # 上傳合法 PDF 繳交
    pdf = SimpleUploadedFile("hw1.pdf", PDF_BYTES_V1, content_type="application/pdf")
    post_res = client.post(submit_url, {"file": pdf})
    _assert_redirects(post_res)

    submissions = list(Submission.objects.filter(assignment=a1, student=s1))
    assert len(submissions) == 1
    sub = submissions[0]
    assert sub.original_name == "hw1.pdf"
    assert sub.stored_name
    assert sub.stored_name != "hw1.pdf"
    assert (tmp_path / sub.stored_name).exists()
    assert (tmp_path / sub.stored_name).read_bytes() == PDF_BYTES_V1


def test_asg07_late_submission(client, t1, s1, s3, c1, settings, tmp_path):
    """TC-ASG-07：遲交的判斷與標記（FR-8.5、FR-8.2、EIR-10.2、DD-2）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_assignment(c1, due_at=DUE_AT)

    # 另建學生 S4 加入 C1，以三位學生分別代表「晚於」「等於」「早於」截止時間
    s4 = User.objects.create_user(
        account="student-early-4", password="abcd1234", name="林早交", role=Role.STUDENT
    )
    Enrollment.objects.create(student=s4, course=c1)

    sub_late = Submission.objects.create(
        assignment=a1,
        student=s1,
        original_name="late.pdf",
        stored_name="late.pdf",
        submitted_at=DUE_AT + timedelta(minutes=1),
    )
    sub_equal = Submission.objects.create(
        assignment=a1,
        student=s3,
        original_name="equal.pdf",
        stored_name="equal.pdf",
        submitted_at=DUE_AT,
    )
    sub_early = Submission.objects.create(
        assignment=a1,
        student=s4,
        original_name="early.pdf",
        stored_name="early.pdf",
        submitted_at=DUE_AT - timedelta(hours=1),
    )

    # 單元層級：晚於為遲交，等於與早於不是遲交（DD-2）
    assert sub_late.is_late is True
    assert sub_equal.is_late is False
    assert sub_early.is_late is False

    # 學生端：S1 看到「遲交」，S3、S4 不顯示「遲交」
    client.force_login(s1)
    assert "遲交" in _content(client.get(_detail_url(c1, a1)))
    client.force_login(s3)
    assert "遲交" not in _content(client.get(_detail_url(c1, a1)))
    client.force_login(s4)
    assert "遲交" not in _content(client.get(_detail_url(c1, a1)))

    # 教師端：繳交狀況總表顯示「遲交」
    client.force_login(t1)
    assert "遲交" in _content(client.get(_status_table_url(c1, a1)))

    # 把截止時間延後到最晚的繳交之後：原本遲交的繳交不再顯示「遲交」（DD-2）
    a1.due_at = DUE_AT + timedelta(days=1)
    a1.save()
    sub_late.refresh_from_db()
    assert sub_late.is_late is False

    client.force_login(s1)
    assert "遲交" not in _content(client.get(_detail_url(c1, a1)))
    client.force_login(t1)
    assert "遲交" not in _content(client.get(_status_table_url(c1, a1)))


def test_asg08_resubmit_overwrites(client, s1, c1, settings, tmp_path):
    """TC-ASG-08：重新繳交覆蓋舊檔案（FR-8.6、DD-1）。"""
    settings.MEDIA_ROOT = tmp_path
    # 截止時間設在過去，使重新繳交發生於截止時間之後
    past_due = datetime(2020, 1, 1, 12, 0, tzinfo=TAIPEI)
    a1 = _make_assignment(c1, due_at=past_due)

    old_stored = "old-sub-s1.pdf"
    (tmp_path / old_stored).write_bytes(PDF_BYTES_V1)
    old_submitted_at = past_due - timedelta(hours=2)
    sub = Submission.objects.create(
        assignment=a1,
        student=s1,
        original_name="old.pdf",
        stored_name=old_stored,
        submitted_at=old_submitted_at,
        score=85,
        comment="原評語",
    )
    original_pk = sub.pk

    client.force_login(s1)
    new_pdf = SimpleUploadedFile("new.pdf", PDF_BYTES_V2, content_type="application/pdf")
    post_res = client.post(_submit_url(c1, a1), {"file": new_pdf})
    _assert_redirects(post_res)

    # 仍只有一筆 Submission（更新原紀錄），檔案與時間更新，舊檔刪除，分數保留（DD-1）
    assert Submission.objects.filter(assignment=a1, student=s1).count() == 1
    sub.refresh_from_db()
    assert sub.pk == original_pk
    assert sub.original_name == "new.pdf"
    assert sub.stored_name != old_stored
    assert (tmp_path / sub.stored_name).read_bytes() == PDF_BYTES_V2
    assert not (tmp_path / old_stored).exists()
    assert sub.submitted_at > old_submitted_at
    assert sub.is_late is True
    assert sub.score == 85
    assert sub.comment == "原評語"

    # 新的繳交顯示「遲交」
    assert "遲交" in _content(client.get(_detail_url(c1, a1)))


def test_asg09_teacher_downloads_submission(client, t1, s1, s3, c1, settings, tmp_path):
    """TC-ASG-09：教師下載繳交檔案（FR-8.7、EIR-11.2、EIR-14.2、EIR-15.3）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_assignment(c1)

    stored_name = "sub-s1-download.pdf"
    (tmp_path / stored_name).write_bytes(PDF_BYTES_V1)
    sub = Submission.objects.create(
        assignment=a1,
        student=s1,
        original_name="hw1.pdf",
        stored_name=stored_name,
    )
    dl_url = _download_submission_url(c1, a1, sub)

    # T1 下載的內容與 S1 上傳的逐位元組相同，並以原始檔名下載
    client.force_login(t1)
    t1_res = client.get(dl_url)
    assert t1_res.status_code == 200
    assert _response_bytes(t1_res) == PDF_BYTES_V1
    assert "hw1.pdf" in t1_res.get("Content-Disposition", "")

    # S3 開啟同一個下載網址導回 C1 課程頁
    client.force_login(s3)
    _assert_redirects_to(client.get(dl_url), _course_page(c1))


def test_asg14_upload_rejects_non_pdf_or_too_large(client, t1, s1, c1, settings, tmp_path):
    """TC-ASG-14：上傳的檔案不是 PDF 或超過 10 MB（FR-8.12、FR-8.13、EIR-9.4）。"""
    settings.MEDIA_ROOT = tmp_path
    a1 = _make_assignment(c1)
    oversized_bytes = b"0" * (MAX_UPLOAD_BYTES + 1)

    # 檢查上傳控制項標示只接受單一 PDF、上限 10 MB（EIR-9.4）
    client.force_login(t1)
    create_html = _content(client.get(_create_url(c1)))
    assert "PDF" in create_html
    assert "10 MB" in create_html

    # T1 以非 PDF 建立作業：拒絕，不建立作業，附件欄旁有錯誤原因並顯示於頁面
    count_before = Assignment.objects.filter(course=c1).count()
    res_docx = client.post(
        _create_url(c1),
        {
            "title": "不合法附件作業",
            "description": "",
            "due_at": DUE_AT_INPUT,
            "max_score": 100,
            "attachment": SimpleUploadedFile("hw1.docx", b"not a pdf"),
        },
    )
    assert res_docx.status_code == 200
    _assert_field_error_displayed(res_docx, "attachment")
    assert Assignment.objects.filter(course=c1).count() == count_before

    # T1 以超過 10 MB 的 PDF 建立作業：拒絕，不建立作業，附件欄旁有錯誤原因並顯示於頁面
    res_big = client.post(
        _create_url(c1),
        {
            "title": "過大附件作業",
            "description": "",
            "due_at": DUE_AT_INPUT,
            "max_score": 100,
            "attachment": SimpleUploadedFile(
                "big.pdf", oversized_bytes, content_type="application/pdf"
            ),
        },
    )
    assert res_big.status_code == 200
    _assert_field_error_displayed(res_big, "attachment")
    assert Assignment.objects.filter(course=c1).count() == count_before

    # S1 開啟作業頁：上傳控制項標示只接受單一 PDF、上限 10 MB（EIR-9.4）
    client.force_login(s1)
    detail_html = _content(client.get(_detail_url(c1, a1)))
    assert "PDF" in detail_html
    assert "10 MB" in detail_html

    # S1 以非 PDF 繳交：拒絕，不建立 Submission，檔案欄旁有錯誤原因並顯示於頁面
    sub_docx = client.post(
        _submit_url(c1, a1),
        {"file": SimpleUploadedFile("hw1.docx", b"not a pdf")},
    )
    assert sub_docx.status_code == 200
    _assert_field_error_displayed(sub_docx, "file")
    assert not Submission.objects.filter(assignment=a1, student=s1).exists()

    # S1 以超過 10 MB 的 PDF 繳交：拒絕，不建立 Submission，檔案欄旁有錯誤原因並顯示於頁面
    sub_big = client.post(
        _submit_url(c1, a1),
        {
            "file": SimpleUploadedFile(
                "big.pdf", oversized_bytes, content_type="application/pdf"
            )
        },
    )
    assert sub_big.status_code == 200
    _assert_field_error_displayed(sub_big, "file")
    assert not Submission.objects.filter(assignment=a1, student=s1).exists()

    # 已有繳交時上傳不合法檔案：不修改既有 Submission
    existing_stored = "existing-s1.pdf"
    (tmp_path / existing_stored).write_bytes(PDF_BYTES_V1)
    existing = Submission.objects.create(
        assignment=a1,
        student=s1,
        original_name="hw1.pdf",
        stored_name=existing_stored,
    )
    res_invalid_resubmit = client.post(
        _submit_url(c1, a1),
        {"file": SimpleUploadedFile("hw1.docx", b"not a pdf")},
    )
    assert res_invalid_resubmit.status_code == 200
    _assert_field_error_displayed(res_invalid_resubmit, "file")
    existing.refresh_from_db()
    assert existing.original_name == "hw1.pdf"
    assert existing.stored_name == existing_stored
    assert (tmp_path / existing_stored).read_bytes() == PDF_BYTES_V1
