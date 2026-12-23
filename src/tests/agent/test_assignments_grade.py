"""assignments 批改、分數範圍、發布成績與繳交狀況總表的測試（STS 4.5 TC-ASG-10～13、15）。

作業的子網址依實作決定（STS 4.5.9），以 reverse() 搭配命名空間 assignments 取得網址。
"""
from datetime import datetime
from html.parser import HTMLParser
from zoneinfo import ZoneInfo

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse

from accounts.models import Role, User
from assignments.models import Assignment, Submission
from courses.models import Enrollment

TAIPEI = ZoneInfo("Asia/Taipei")
DUE_AT = datetime(2026, 12, 31, 23, 59, tzinfo=TAIPEI)


def _course_page(course):
    return f"/courses/{course.pk}/"


def _detail_url(course, assignment):
    return reverse(
        "assignments:assignment_detail",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _status_table_url(course, assignment):
    return reverse(
        "assignments:status_table",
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


def _grade_url(course, assignment, submission):
    return reverse(
        "assignments:grade",
        kwargs={
            "course_id": course.pk,
            "assignment_id": assignment.pk,
            "submission_id": submission.pk,
        },
    )


def _publish_url(course, assignment):
    return reverse(
        "assignments:publish_grades",
        kwargs={"course_id": course.pk, "assignment_id": assignment.pk},
    )


def _content(response):
    return response.content.decode("utf-8")


def _assert_redirects(response):
    assert response.status_code in (301, 302, 303, 307, 308)


def _assert_redirects_to(response, url):
    _assert_redirects(response)
    assert response["Location"] == url


def _make_assignment(course, *, title="作業一", max_score=100, grades_published=False):
    return Assignment.objects.create(
        course=course,
        title=title,
        description="作業說明",
        due_at=DUE_AT,
        max_score=max_score,
        grades_published=grades_published,
    )


def _make_submission(assignment, student, *, score=None, comment=""):
    return Submission.objects.create(
        assignment=assignment,
        student=student,
        original_name="hw1.pdf",
        stored_name=f"stored-{assignment.pk}-{student.pk}.pdf",
        submitted_at=datetime(2026, 12, 20, 12, 0, tzinfo=TAIPEI),
        score=score,
        comment=comment,
    )


class _FormInspectParser(HTMLParser):
    """解析 HTML 中的表單、送出按鈕與表格列（排除隱藏欄位，避免比對到 CSRF token）。"""

    def __init__(self):
        super().__init__()
        self.forms = []
        self.submit_labels = []
        self.rows = []
        self._in_submit_button = False
        self._button_text = []
        self._current_row = None

    def handle_starttag(self, tag, attrs):
        attr_map = dict(attrs)
        if tag == "form":
            self.forms.append(attr_map)
        elif tag == "tr":
            self._current_row = {"text": [], "links": [], "input_values": {}}
        elif tag == "a" and self._current_row is not None:
            href = attr_map.get("href")
            if href:
                self._current_row["links"].append(href)
        elif tag == "button":
            btn_type = (attr_map.get("type") or "submit").lower()
            if btn_type == "submit":
                self._in_submit_button = True
                self._button_text = []
        elif tag == "input":
            input_type = (attr_map.get("type") or "text").lower()
            if input_type == "submit" and "value" in attr_map:
                self.submit_labels.append(attr_map["value"].strip())
            if (
                self._current_row is not None
                and input_type != "hidden"
                and "name" in attr_map
            ):
                self._current_row["input_values"][attr_map["name"]] = attr_map.get(
                    "value", ""
                )

    def handle_data(self, data):
        if self._in_submit_button:
            self._button_text.append(data)
        if self._current_row is not None:
            self._current_row["text"].append(data)

    def handle_endtag(self, tag):
        if tag == "button" and self._in_submit_button:
            self.submit_labels.append("".join(self._button_text).strip())
            self._in_submit_button = False
        elif tag == "tr" and self._current_row is not None:
            self.rows.append(
                {
                    "text": " ".join("".join(self._current_row["text"]).split()),
                    "links": self._current_row["links"],
                    "input_values": self._current_row["input_values"],
                }
            )
            self._current_row = None


def _parse_html(html):
    parser = _FormInspectParser()
    parser.feed(html)
    return parser


def _assert_score_error_displayed(response):
    """確認 score 欄位有表單錯誤，且錯誤原因文字顯示在頁面上（EIR-11.3）。"""
    errors = response.context["form"].errors.get("score")
    assert errors
    html = _content(response)
    assert any(str(err) in html for err in errors)


def test_asg10_teacher_grades(client, t1, s1, s3, c1):
    """TC-ASG-10：教師給分數與評語（FR-8.8、EIR-11.2）。"""
    a1 = _make_assignment(c1)
    sub_s1 = _make_submission(a1, s1)
    sub_s3 = _make_submission(a1, s3, score=60, comment="保留原評語")
    grade_url = _grade_url(c1, a1, sub_s1)

    client.force_login(t1)

    # 繳交狀況總表提供批改表單與「儲存」按鈕（EIR-11.2）
    table_res = client.get(_status_table_url(c1, a1))
    assert table_res.status_code == 200
    table_html = _content(table_res)
    parsed = _parse_html(table_html)
    assert any(f.get("action") == grade_url for f in parsed.forms)
    assert "儲存" in parsed.submit_labels

    # 送出分數 85 與評語「寫得很好」：目標繳交更新，同作業其他學生的分數與評語不變
    post_res = client.post(grade_url, {"score": 85, "comment": "寫得很好"})
    _assert_redirects(post_res)
    sub_s1.refresh_from_db()
    assert sub_s1.score == 85
    assert sub_s1.comment == "寫得很好"

    sub_s3.refresh_from_db()
    assert sub_s3.score == 60
    assert sub_s3.comment == "保留原評語"


def test_asg11_score_out_of_range_rejected(client, t1, s1, c1):
    """TC-ASG-11：分數超出範圍時拒絕儲存（FR-8.9、EIR-11.3）。"""
    a1 = _make_assignment(c1, max_score=100)
    sub = _make_submission(a1, s1, score=50, comment="原評語")
    grade_url = _grade_url(c1, a1, sub)

    # Model 方法 Submission.record_grade 也應拒絕超出範圍的分數（SDS 4.5.2）
    for bad_score in (-1, 101):
        with pytest.raises(ValidationError):
            sub.record_grade(bad_score, "不合法")
        assert sub.score == 50

    client.force_login(t1)

    # -1 與 101 皆拒絕儲存，分數欄旁有錯誤原因並顯示於頁面，資料庫分數不變
    for bad_score in (-1, 101):
        res = client.post(grade_url, {"score": bad_score, "comment": "不合法"})
        assert res.status_code == 200
        _assert_score_error_displayed(res)
        sub.refresh_from_db()
        assert sub.score == 50

    # 0 與 100 皆儲存成功
    for valid_score in (0, 100):
        res = client.post(grade_url, {"score": valid_score, "comment": f"給 {valid_score} 分"})
        _assert_redirects(res)
        sub.refresh_from_db()
        assert sub.score == valid_score

    # 滿分不是 100 的作業（滿分 50）：超過該作業滿分的 51 應拒絕，50 應接受（FR-8.9）
    a_50 = _make_assignment(c1, title="滿分五十的作業", max_score=50)
    sub_50 = _make_submission(a_50, s1, score=30, comment="原評語")
    grade_url_50 = _grade_url(c1, a_50, sub_50)

    with pytest.raises(ValidationError):
        sub_50.record_grade(51, "超過滿分")
    assert sub_50.score == 30

    reject_51 = client.post(grade_url_50, {"score": 51, "comment": "超過滿分"})
    assert reject_51.status_code == 200
    _assert_score_error_displayed(reject_51)
    sub_50.refresh_from_db()
    assert sub_50.score == 30

    accept_50 = client.post(grade_url_50, {"score": 50, "comment": "滿分"})
    _assert_redirects(accept_50)
    sub_50.refresh_from_db()
    assert sub_50.score == 50


def test_asg12_grades_visible_after_publish(client, t1, s1, c1):
    """TC-ASG-12：發布成績後學生才看到分數與評語（FR-8.10、EIR-10.3、EIR-11.4、EIR-12.1）。"""
    a1 = _make_assignment(c1, max_score=100, grades_published=False)
    other_a = _make_assignment(c1, title="另一份作業", max_score=100, grades_published=False)
    sub = _make_submission(a1, s1, score=85, comment="寫得很好")
    detail_url = _detail_url(c1, a1)
    publish_url = _publish_url(c1, a1)

    # 發布前：published_grade() 回傳 None（architecture.md 第 4 章）
    assert sub.published_grade() is None

    # 發布前：S1 看到「成績尚未發布」、看不到分數與評語，且沒有「發布成績」按鈕
    client.force_login(s1)
    s1_before = _content(client.get(detail_url))
    assert "成績尚未發布" in s1_before
    assert "85 / 100" not in s1_before
    assert "寫得很好" not in s1_before
    assert publish_url not in s1_before
    assert "發布成績" not in s1_before

    # S1 送出發布成績請求：導回 C1 課程頁，發布狀態不變
    _assert_redirects_to(client.post(publish_url), _course_page(c1))
    a1.refresh_from_db()
    assert a1.grades_published is False

    # T1 的作業頁有「發布成績」按鈕與非空 data-confirm（EIR-11.4、EIR-12.1）
    client.force_login(t1)
    t1_html = _content(client.get(detail_url))
    parsed = _parse_html(t1_html)
    publish_forms = [f for f in parsed.forms if f.get("action") == publish_url]
    assert publish_forms
    assert (publish_forms[0].get("data-confirm") or "").strip()
    assert "發布成績" in parsed.submit_labels

    # T1 以 GET 開啟發布成績網址：不發布（EIR-12.1）
    client.get(publish_url)
    a1.refresh_from_db()
    assert a1.grades_published is False

    # T1 以 POST 發布成績：目標作業已發布，同課程其他作業的發布狀態不變
    _assert_redirects(client.post(publish_url))
    a1.refresh_from_db()
    other_a.refresh_from_db()
    assert a1.grades_published is True
    assert other_a.grades_published is False

    # 發布後：published_grade() 回傳分數與評語
    refreshed_sub = Submission.objects.select_related("assignment").get(pk=sub.pk)
    assert refreshed_sub.published_grade() == (85, "寫得很好")

    # 發布後：S1 看到「85 / 100」與評語，不再看到「成績尚未發布」
    client.force_login(s1)
    s1_after = _content(client.get(detail_url))
    assert "85 / 100" in s1_after
    assert "寫得很好" in s1_after
    assert "成績尚未發布" not in s1_after


def test_asg13_status_table(client, t1, s1, s3, c1):
    """TC-ASG-13：繳交狀況總表（FR-8.11、EIR-11.1、EIR-11.2、DD-3）。"""
    # 設定明確區隔的姓名與含連字號的帳號（避免短英數字串與 CSRF token 碰撞）
    s1.name = "陳大明"
    s1.save()
    s3.name = "林小華"
    s3.save()
    s4 = User.objects.create_user(
        account="student-withdrawn-4", password="abcd1234", name="張已退", role=Role.STUDENT
    )
    Enrollment.objects.create(student=s4, course=c1)
    s5 = User.objects.create_user(
        account="student-ungraded-5", password="abcd1234", name="王未評", role=Role.STUDENT
    )
    Enrollment.objects.create(student=s5, course=c1)

    a1 = _make_assignment(c1, max_score=100)
    sub_s1 = _make_submission(a1, s1, score=85)
    sub_s5 = _make_submission(a1, s5, score=None)
    _make_submission(a1, s4, score=92)
    # S4 退出課程（DD-3：總表不列出已退出的學生）
    Enrollment.objects.filter(student=s4, course=c1).delete()

    client.force_login(t1)
    res = client.get(_status_table_url(c1, a1))
    assert res.status_code == 200
    html = _content(res)
    parsed = _parse_html(html)

    def _row_for(name):
        matches = [r for r in parsed.rows if name in r["text"]]
        assert len(matches) == 1, f"預期找到唯一一列包含 {name}"
        return matches[0]

    # S1：已繳交、分數 85、有該繳交的下載連結（EIR-11.1、EIR-11.2）
    s1_row = _row_for("陳大明")
    assert "已繳交" in s1_row["text"]
    assert "85" in s1_row["text"] or s1_row["input_values"].get("score") == "85"
    assert _download_submission_url(c1, a1, sub_s1) in s1_row["links"]

    # S3：未繳交、沒有下載連結
    s3_row = _row_for("林小華")
    assert "未繳交" in s3_row["text"]
    assert not s3_row["links"]

    # S5：已繳交但未評分，顯示「未評分」且有下載連結（EIR-11.1、EIR-11.2）
    s5_row = _row_for("王未評")
    assert "已繳交" in s5_row["text"]
    assert "未評分" in s5_row["text"]
    assert _download_submission_url(c1, a1, sub_s5) in s5_row["links"]

    # S4：已退出，不應出現在總表（使用含連字號帳號避免與 CSRF token 碰撞）
    assert "張已退" not in html
    assert "student-withdrawn-4" not in html


def test_asg15_edit_after_publish(client, t1, s1, c1):
    """TC-ASG-15：發布後修改分數立即生效（FR-8.14、EIR-10.3、EIR-11.2）。"""
    a1 = _make_assignment(c1, max_score=100, grades_published=True)
    sub = _make_submission(a1, s1, score=85, comment="原評語")

    # T1 在成績發布後修改分數與評語，不再次呼叫 publish_grades
    client.force_login(t1)
    post_res = client.post(
        _grade_url(c1, a1, sub),
        {"score": 90, "comment": "已更正"},
    )
    _assert_redirects(post_res)

    # S1 立即看到「90 / 100」與新評語
    client.force_login(s1)
    s1_html = _content(client.get(_detail_url(c1, a1)))
    assert "90 / 100" in s1_html
    assert "已更正" in s1_html
    assert "85 / 100" not in s1_html
    assert "原評語" not in s1_html

    # 滿分不是 100 的作業（滿分 50）：學生頁應顯示該作業的滿分「45 / 50」（EIR-10.3）
    a_50 = _make_assignment(c1, title="滿分五十的作業", max_score=50, grades_published=True)
    sub_50 = _make_submission(a_50, s1, score=40, comment="初評")

    client.force_login(t1)
    _assert_redirects(
        client.post(
            _grade_url(c1, a_50, sub_50),
            {"score": 45, "comment": "更新評語"},
        )
    )

    client.force_login(s1)
    s1_html_50 = _content(client.get(_detail_url(c1, a_50)))
    assert "45 / 50" in s1_html_50
    assert "更新評語" in s1_html_50
    assert "40 / 50" not in s1_html_50
