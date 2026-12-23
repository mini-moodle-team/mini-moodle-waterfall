"""courses 建立與設定課程的測試（STS 4.2 TC-CRS-01～TC-CRS-08）。"""
import re

import pytest
from django.db import IntegrityError

from courses.models import Course

COURSE_LIST = "/"
CREATE_URL = "/courses/new/"
VALID_COURSE_DATA = {
    "name": "軟體工程",
    "description": "期末專案",
    "dept_code": "CS",
}


def _course_page(course):
    return f"/courses/{course.pk}/"


def _settings_url(course):
    return f"/courses/{course.pk}/settings/"


def _assert_redirects_to(response, url):
    # STS 4.0：回應為重新導向，且目的網址正確
    assert response.status_code in (301, 302, 303, 307, 308)
    assert response["Location"] == url


def test_crs01_only_teacher_can_create_course(client, t1, s1):
    """TC-CRS-01：只有教師能建立課程（FR-3.1、EIR-3.2、NFR-SEC-02）。"""
    # 教師的課程列表有「建立課程」按鈕，且可建立課程
    client.force_login(t1)
    list_res = client.get(COURSE_LIST)
    assert list_res.status_code == 200
    assert "建立課程" in list_res.content.decode("utf-8")

    before_count = Course.objects.count()
    client.post(CREATE_URL, VALID_COURSE_DATA)
    assert Course.objects.count() == before_count + 1
    assert Course.objects.filter(
        name=VALID_COURSE_DATA["name"],
        description=VALID_COURSE_DATA["description"],
        dept_code=VALID_COURSE_DATA["dept_code"],
        teacher=t1,
    ).exists()

    # 學生的課程列表沒有「建立課程」按鈕，且 GET / POST 建立課程都導回 /
    client.force_login(s1)
    student_list_res = client.get(COURSE_LIST)
    assert student_list_res.status_code == 200
    assert "建立課程" not in student_list_res.content.decode("utf-8")

    count_after_teacher = Course.objects.count()
    _assert_redirects_to(client.get(CREATE_URL), COURSE_LIST)
    _assert_redirects_to(client.post(CREATE_URL, VALID_COURSE_DATA), COURSE_LIST)
    assert Course.objects.count() == count_after_teacher


def test_crs02_create_course_form_fields(client, t1):
    """TC-CRS-02：建立課程表單的欄位（FR-3.2、EIR-4.1）。"""
    client.force_login(t1)
    response = client.get(CREATE_URL)

    assert response.status_code == 200
    assert response.context is not None and "form" in response.context
    form_fields = set(response.context["form"].fields.keys())
    assert form_fields == {"name", "description", "dept_code"}

    html = response.content.decode("utf-8")
    assert 'name="name"' in html
    assert 'name="description"' in html
    assert 'name="dept_code"' in html
    assert "建立課程" in html


def test_crs03_invalid_dept_code_rejected(client, t1):
    """TC-CRS-03：系所代碼格式錯誤時拒絕建立（FR-3.3、EIR-4.2）。"""
    client.force_login(t1)
    initial_count = Course.objects.count()

    for invalid_code in ("cs", "C", "CSE", "C1"):
        data = {**VALID_COURSE_DATA, "dept_code": invalid_code}
        response = client.post(CREATE_URL, data)
        assert response.status_code == 200
        assert Course.objects.count() == initial_count
        assert response.context is not None and "form" in response.context
        assert "dept_code" in response.context["form"].errors
        assert len(response.context["form"].errors["dept_code"]) > 0

    client.post(CREATE_URL, VALID_COURSE_DATA)
    assert Course.objects.count() == initial_count + 1
    assert Course.objects.filter(
        name=VALID_COURSE_DATA["name"], dept_code="CS", teacher=t1
    ).exists()


def test_crs04_course_code_generated_and_shown(client, t1):
    """TC-CRS-04：建立課程後產生並顯示課碼（FR-3.4、EIR-4.3）。"""
    client.force_login(t1)
    response = client.post(CREATE_URL, VALID_COURSE_DATA, follow=True)

    assert response.status_code == 200
    course = Course.objects.get(name=VALID_COURSE_DATA["name"], teacher=t1)
    assert re.fullmatch(r"CS\d{7}", course.course_code) is not None
    assert course.course_code in response.content.decode("utf-8")


def test_crs05_course_code_unique(t1, c1):
    """TC-CRS-05：課碼不重複（FR-3.5）。"""
    with pytest.raises(IntegrityError):
        Course.objects.create(
            name="重複課碼課程",
            description="",
            dept_code="CS",
            course_code=c1.course_code,
            teacher=t1,
        )


def test_crs06_course_has_single_teacher(client, t1, t2):
    """TC-CRS-06：每門課程只有一位教師（FR-3.6）。"""
    client.force_login(t1)
    client.post(CREATE_URL, VALID_COURSE_DATA)
    course = Course.objects.get(name=VALID_COURSE_DATA["name"], teacher=t1)
    assert course.teacher == t1

    client.force_login(t2)
    _assert_redirects_to(client.get(_settings_url(course)), COURSE_LIST)


def test_crs07_teacher_edits_course_info(client, t1, t2, s1, c1):
    """TC-CRS-07：教師編輯課程名稱與說明（FR-3.7、EIR-5.4、NFR-SEC-02）。"""
    original_dept = c1.dept_code
    original_code = c1.course_code

    # 檢查設定頁控制項
    client.force_login(t1)
    get_res = client.get(_settings_url(c1))
    assert get_res.status_code == 200
    html = get_res.content.decode("utf-8")
    assert 'name="name"' in html
    assert 'name="description"' in html
    assert "儲存" in html
    assert "暫停課碼" in html

    # T1 修改名稱與說明，同時嘗試竄改 dept_code
    post_res = client.post(
        _settings_url(c1),
        {"name": "軟體工程（更新）", "description": "新課程說明", "dept_code": "EE"},
    )
    _assert_redirects_to(post_res, _course_page(c1))
    c1.refresh_from_db()
    assert c1.name == "軟體工程（更新）"
    assert c1.description == "新課程說明"
    assert c1.dept_code == original_dept
    assert c1.course_code == original_code

    # S1（成員但非教師）導回 C1 課程頁，資料不變
    client.force_login(s1)
    s1_res = client.post(
        _settings_url(c1),
        {"name": "學生竄改", "description": "學生竄改", "dept_code": "EE"},
    )
    _assert_redirects_to(s1_res, _course_page(c1))
    c1.refresh_from_db()
    assert c1.name == "軟體工程（更新）"
    assert c1.description == "新課程說明"

    # T2（非成員）導回 /，資料不變
    client.force_login(t2)
    t2_res = client.post(
        _settings_url(c1),
        {"name": "其他教師竄改", "description": "其他教師竄改", "dept_code": "EE"},
    )
    _assert_redirects_to(t2_res, COURSE_LIST)
    c1.refresh_from_db()
    assert c1.name == "軟體工程（更新）"
    assert c1.description == "新課程說明"


def test_crs08_teacher_suspends_and_resumes_code(client, t1, s1, c1):
    """TC-CRS-08：教師暫停與恢復課碼（FR-3.8、EIR-5.4、EIR-12.1）。"""
    assert c1.code_suspended is False

    # GET 不改變課碼狀態
    client.force_login(t1)
    get_res = client.get(_settings_url(c1))
    assert get_res.status_code == 200
    c1.refresh_from_db()
    assert c1.code_suspended is False

    client.get(f"{_settings_url(c1)}?action=suspend")
    c1.refresh_from_db()
    assert c1.code_suspended is False

    # T1 暫停課碼
    suspend_res = client.post(_settings_url(c1), {"action": "suspend"})
    _assert_redirects_to(suspend_res, _course_page(c1))
    c1.refresh_from_db()
    assert c1.code_suspended is True

    # 暫停後設定頁顯示恢復課碼控制項
    settings_after_suspend = client.get(_settings_url(c1))
    assert settings_after_suspend.status_code == 200
    assert "恢復課碼" in settings_after_suspend.content.decode("utf-8")

    # T1 恢復課碼
    resume_res = client.post(_settings_url(c1), {"action": "resume"})
    _assert_redirects_to(resume_res, _course_page(c1))
    c1.refresh_from_db()
    assert c1.code_suspended is False

    # S1 送出暫停導回 C1 課程頁，狀態不變
    client.force_login(s1)
    s1_res = client.post(_settings_url(c1), {"action": "suspend"})
    _assert_redirects_to(s1_res, _course_page(c1))
    c1.refresh_from_db()
    assert c1.code_suspended is False
