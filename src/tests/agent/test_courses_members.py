"""courses 成員名單與手動加入學生的測試（STS 4.2 TC-CRS-21～TC-CRS-24）。"""
from courses.models import Enrollment


def _course_page(course):
    return f"/courses/{course.pk}/"


def _members_url(course):
    return f"/courses/{course.pk}/members/"


def _add_student_url(course):
    return f"/courses/{course.pk}/members/add/"


def _assert_redirects_to(response, url):
    # STS 4.0：回應為重新導向，且目的網址正確
    assert response.status_code in (301, 302, 303, 307, 308)
    assert response["Location"] == url


def test_crs21_member_list(client, t1, s1, c1):
    """TC-CRS-21：成員名單的內容（FR-5.1、FR-5.2、EIR-6.1）。"""
    # 讓姓名與帳號不同，且姓名不含「教師」「學生」，避免漏掉身分欄仍通過
    t1.name = "王小明"
    t1.save()
    s1.name = "林美華"
    s1.save()

    for user in (t1, s1):
        client.force_login(user)
        response = client.get(_members_url(c1))
        assert response.status_code == 200
        html = response.content.decode("utf-8")
        assert t1.name in html
        assert t1.account in html
        assert s1.name in html
        assert s1.account in html
        # 移除 T1 頁面的「新增學生」按鈕文字，避免身分「學生」被按鈕文字誤判
        html_without_add_btn = html.replace("新增學生", "")
        assert "教師" in html_without_add_btn
        assert "學生" in html_without_add_btn


def test_crs22_teacher_adds_student(client, t1, s1, s2, c1):
    """TC-CRS-22：教師手動加入學生（FR-5.3、EIR-6.2、NFR-SEC-02）。"""
    # T1 在成員名單看到「新增學生」按鈕，並可新增 S2
    client.force_login(t1)
    t1_list_res = client.get(_members_url(c1))
    assert t1_list_res.status_code == 200
    t1_list_html = t1_list_res.content.decode("utf-8")
    assert "新增學生" in t1_list_html
    assert _add_student_url(c1) in t1_list_html

    add_res = client.post(_add_student_url(c1), {"account": s2.account})
    _assert_redirects_to(add_res, _members_url(c1))
    assert Enrollment.objects.filter(student=s2, course=c1).exists()

    # S1 看不到「新增學生」按鈕，開啟新增網址時導回 C1 課程頁
    client.force_login(s1)
    s1_list_res = client.get(_members_url(c1))
    assert s1_list_res.status_code == 200
    s1_list_html = s1_list_res.content.decode("utf-8")
    assert "新增學生" not in s1_list_html
    assert _add_student_url(c1) not in s1_list_html

    _assert_redirects_to(client.get(_add_student_url(c1)), _course_page(c1))
    _assert_redirects_to(
        client.post(_add_student_url(c1), {"account": s2.account}),
        _course_page(c1),
    )


def test_crs23_add_student_invalid_account(client, t1, t2, c1):
    """TC-CRS-23：手動加入的帳號不存在或不是學生（FR-5.4、EIR-6.3）。"""
    client.force_login(t1)
    initial_count = Enrollment.objects.filter(course=c1).count()

    for invalid_account in ("NO_SUCH_USER", t2.account):
        response = client.post(_add_student_url(c1), {"account": invalid_account})
        assert response.status_code == 200
        assert Enrollment.objects.filter(course=c1).count() == initial_count
        assert response.context is not None and "form" in response.context
        assert "account" in response.context["form"].errors
        assert len(response.context["form"].errors["account"]) > 0


def test_crs24_add_student_already_member(client, t1, s1, c1):
    """TC-CRS-24：手動加入的學生已在課程中（FR-5.5、EIR-6.3、EIR-12.4、NFR-COM-02）。"""
    client.force_login(t1)
    response = client.post(_add_student_url(c1), {"account": s1.account})

    assert response.status_code == 200
    assert Enrollment.objects.filter(student=s1, course=c1).count() == 1
    assert response.context is not None and "form" in response.context
    assert "此學生已在課程中" in response.context["form"].errors["account"]
    assert "此學生已在課程中" in response.content.decode("utf-8")
