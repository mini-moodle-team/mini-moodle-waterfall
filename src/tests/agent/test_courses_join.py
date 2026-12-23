"""courses 加入與退出課程的測試（STS 4.2 TC-CRS-13～TC-CRS-18、TC-CRS-20、TC-CRS-25）。"""
import re

from django.contrib.messages import constants as message_levels

from assignments.models import Submission
from board.models import Message
from courses.models import Enrollment

COURSE_LIST = "/"
MANAGE_URL = "/courses/manage/"
JOIN_URL = "/courses/manage/join/"


def _withdraw_url(course):
    return f"/courses/{course.pk}/withdraw/"


def _assert_redirects_to(response, url):
    # STS 4.0：回應為重新導向，且目的網址正確
    assert response.status_code in (301, 302, 303, 307, 308)
    assert response["Location"] == url


def test_crs13_join_with_valid_code(client, s2, c1):
    """TC-CRS-13：以正確課碼加入課程（FR-4.1、FR-4.2、EIR-3.6）。"""
    client.force_login(s2)
    response = client.post(JOIN_URL, {"course_code": c1.course_code})

    _assert_redirects_to(response, MANAGE_URL)
    assert Enrollment.objects.filter(student=s2, course=c1).exists()

    manage_res = client.get(MANAGE_URL)
    assert manage_res.status_code == 200
    manage_html = manage_res.content.decode("utf-8")
    # 用退出網址確認 C1 列在已加入課程中，避免課程名稱僅出現在成功訊息裡而誤判
    assert _withdraw_url(c1) in manage_html

    # STS 4.2.9：成功訊息文字未規定，檢查頁面有成功訊息（使用 Django messages）
    messages = list(manage_res.context["messages"])
    success_messages = [m for m in messages if m.level == message_levels.SUCCESS]
    assert len(success_messages) > 0
    assert str(success_messages[0]) in manage_html


def test_crs14_join_code_not_found(client, s2, c1):
    """TC-CRS-14：課碼不存在（FR-4.3、EIR-3.5、EIR-12.4、NFR-COM-02）。"""
    client.force_login(s2)
    response = client.post(JOIN_URL, {"course_code": "ZZ9999999"})

    assert response.status_code == 200
    assert not Enrollment.objects.filter(student=s2).exists()
    assert response.context is not None and "form" in response.context
    assert "查無此課程" in response.context["form"].errors["course_code"]
    assert "查無此課程" in response.content.decode("utf-8")


def test_crs15_join_suspended_code(client, s2, c1):
    """TC-CRS-15：課碼已暫停（FR-4.4、EIR-3.5、EIR-12.4、NFR-COM-02）。"""
    c1.code_suspended = True
    c1.save()

    client.force_login(s2)
    response = client.post(JOIN_URL, {"course_code": c1.course_code})

    assert response.status_code == 200
    assert not Enrollment.objects.filter(student=s2, course=c1).exists()
    assert response.context is not None and "form" in response.context
    assert "此課碼目前無法使用" in response.context["form"].errors["course_code"]
    assert "此課碼目前無法使用" in response.content.decode("utf-8")


def test_crs16_join_already_member(client, s1, c1):
    """TC-CRS-16：學生已在課程中（FR-4.5、EIR-3.5、EIR-12.4、NFR-COM-02）。"""
    client.force_login(s1)

    # 課碼未暫停時加入
    res1 = client.post(JOIN_URL, {"course_code": c1.course_code})
    assert res1.status_code == 200
    assert res1.context is not None and "form" in res1.context
    assert "你已在此課程中" in res1.context["form"].errors["course_code"]
    assert "你已在此課程中" in res1.content.decode("utf-8")
    assert Enrollment.objects.filter(student=s1, course=c1).count() == 1

    # 課碼暫停後再加入：已加入的檢查在暫停之前（SDS 4.2.2）
    c1.code_suspended = True
    c1.save()
    res2 = client.post(JOIN_URL, {"course_code": c1.course_code})
    assert res2.status_code == 200
    assert res2.context is not None and "form" in res2.context
    assert "你已在此課程中" in res2.context["form"].errors["course_code"]
    assert "你已在此課程中" in res2.content.decode("utf-8")
    assert Enrollment.objects.filter(student=s1, course=c1).count() == 1


def test_crs17_teacher_cannot_join_by_code(client, t2, c1):
    """TC-CRS-17：教師不能以課碼加入課程（FR-4.1、NFR-SEC-02）。"""
    client.force_login(t2)
    response = client.post(JOIN_URL, {"course_code": c1.course_code})

    _assert_redirects_to(response, COURSE_LIST)
    assert not Enrollment.objects.filter(student=t2, course=c1).exists()


def test_crs18_student_withdraws(client, s1, c1, c1_assignment, create_submission):
    """TC-CRS-18：學生退出課程（FR-4.6、EIR-12.1）。"""
    # S1 在 C1 有一份已評分的繳交，仍可隨時退出
    submission = create_submission(c1_assignment, s1)
    submission.score = 85
    submission.comment = "做得很好"
    submission.save()

    client.force_login(s1)

    # GET 不刪除 Enrollment
    client.get(_withdraw_url(c1))
    assert Enrollment.objects.filter(student=s1, course=c1).exists()

    # POST 刪除 Enrollment 並回到 /courses/manage/
    post_res = client.post(_withdraw_url(c1))
    _assert_redirects_to(post_res, MANAGE_URL)
    assert not Enrollment.objects.filter(student=s1, course=c1).exists()


def test_crs20_withdraw_keeps_submissions_and_messages(
    client, s1, c1, m1, c1_assignment, create_submission
):
    """TC-CRS-20：退出課程後保留繳交與留言（FR-4.8）。"""
    submission = create_submission(c1_assignment, s1)

    client.force_login(s1)
    response = client.post(_withdraw_url(c1))

    _assert_redirects_to(response, MANAGE_URL)
    assert not Enrollment.objects.filter(student=s1, course=c1).exists()
    assert Submission.objects.filter(pk=submission.pk).exists()
    assert Message.objects.filter(pk=m1.pk).exists()


def test_crs25_withdraw_confirmation_text(client, s1, c1):
    """TC-CRS-25：退出課程的確認說明（FR-4.6、FR-4.8、EIR-12.1、EIR-12.2）。"""
    client.force_login(s1)
    response = client.get(MANAGE_URL)

    assert response.status_code == 200
    html = response.content.decode("utf-8")

    # SDS 2.1、STS 4.2.9：確認對話框說明文字寫在 HTML（data-confirm 屬性）
    confirm_texts = re.findall(r'data-confirm="([^"]+)"', html)
    assert any(
        "作業" in text and "留言" in text and "保留" in text
        for text in confirm_texts
    )
