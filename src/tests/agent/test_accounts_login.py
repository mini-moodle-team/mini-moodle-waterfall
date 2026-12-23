"""accounts 登入、登出與登入狀態的測試（STS 4.1 TC-ACC-09～TC-ACC-14）。

SRS、SDS、STS 未規定、經負責人確認的約定：template context 以 form 提供表單；登入失敗的訊息放在
表單的 non-field errors；切換顯示／隱藏的按鈕為文字含「顯示」的 <button type="button">。
"""
import re
from urllib.parse import urlsplit

from django.conf import settings
from django.contrib.auth import SESSION_KEY
from django.core.exceptions import NON_FIELD_ERRORS

from tests.agent.conftest import PASSWORD

COURSE_LIST = "/"
LOGIN_URL = "/login/"
LOGOUT_URL = "/logout/"
ACCOUNT_URL = "/account/"
REGISTER_URL = "/register/"
LOGIN_ERROR = "帳號或密碼錯誤"


def _course_page(course):
    return f"/courses/{course.pk}/"


def _html(response):
    return response.content.decode("utf-8")


def _buttons(html):
    """所有 button 的 (屬性, 文字)。"""
    return re.findall(r"<button\b([^>]*)>(.*?)</button>", html, re.DOTALL)


def _assert_redirects_to_path(response, path):
    # 只比對路徑：LoginRequiredMiddleware 導向登入頁時會帶 ?next=（STS 審查紀錄 #16）
    assert response.status_code in (301, 302, 303, 307, 308)
    assert urlsplit(response["Location"]).path == path


def _assert_logged_in_as(client, user):
    assert client.session.get(SESSION_KEY) == str(user.pk)


def test_acc09_login_with_account_and_password(client, s1):
    """TC-ACC-09：以帳號與密碼登入，不使用 Email（FR-2.1、EIR-2.1）。"""
    response = client.get(LOGIN_URL)
    assert response.status_code == 200
    assert response.context is not None and "form" in response.context
    # 只有帳號與密碼欄位，沒有 Email 欄位
    assert set(response.context["form"].fields) == {"account", "password"}

    html = _html(response)
    inputs = re.findall(r"<input\b[^>]*>", html)
    assert any('name="account"' in tag for tag in inputs)
    assert not any(
        'type="email"' in tag or 'name="email"' in tag for tag in inputs)
    # 密碼欄位預設遮蔽，並有一個切換按鈕
    password_inputs = [tag for tag in inputs if 'name="password"' in tag]
    assert len(password_inputs) == 1
    assert 'type="password"' in password_inputs[0]
    toggles = [text for attrs, text in _buttons(html)
               if 'type="button"' in attrs and "顯示" in text]
    assert len(toggles) == 1

    client.post(LOGIN_URL, {"account": s1.account, "password": PASSWORD})
    _assert_logged_in_as(client, s1)


def test_acc10_login_failure_message(client, s1):
    """TC-ACC-10：登入失敗只顯示「帳號或密碼錯誤」（FR-2.2、EIR-2.2、NFR-SEC-03、EIR-12.4、NFR-COM-02）。"""
    all_errors = []
    for data in (
        {"account": "nobody", "password": PASSWORD},  # 不存在的帳號
        {"account": s1.account, "password": "wrong1234"},  # 帳號存在、密碼錯誤
    ):
        response = client.post(LOGIN_URL, data)
        # 沒有登入，且留在登入頁
        assert SESSION_KEY not in client.session
        assert response.status_code == 200
        assert response.context is not None and "form" in response.context
        errors = response.context["form"].errors
        # 只有這一個錯誤，帳號與密碼欄位都沒有個別的錯誤
        assert errors == {NON_FIELD_ERRORS: [LOGIN_ERROR]}
        assert _html(response).count(LOGIN_ERROR) == 1
        all_errors.append(errors)

    # 兩種失敗的錯誤完全相同，無法判斷帳號是否存在
    assert all_errors[0] == all_errors[1]


def test_acc11_login_redirects_to_course_list(client, s1):
    """TC-ACC-11：登入成功後導向課程列表（FR-2.3、EIR-2.4）。"""
    response = client.post(
        LOGIN_URL, {"account": s1.account, "password": PASSWORD})

    # 先確認真的登入：網址不存在時 handler404 也會導向 /，只檢查導向會誤判為通過
    _assert_logged_in_as(client, s1)
    _assert_redirects_to_path(response, COURSE_LIST)


def test_acc12_account_page_and_logout(client, s1):
    """TC-ACC-12：帳號資訊頁與登出（FR-2.4、EIR-2.3、EIR-15.2）。"""
    # fixture 的帳號與姓名都是 S1：改用較獨特且不同的值，避免碰巧出現在 CSRF token 中，
    # 或頁面只顯示姓名時誤判為通過
    s1.account = "s7654321"
    s1.name = "測試學生"
    s1.save()

    client.force_login(s1)
    response = client.get(ACCOUNT_URL)
    assert response.status_code == 200
    # 顯示本人的帳號資訊（SDS 4.1.2、EIR-2.3）
    assert s1.account in _html(response)

    # 登出按鈕在以 POST 送到 /logout/ 的表單中（SDS 4.1.3）
    logout_forms = [
        body for attrs, body in re.findall(
            r"<form\b([^>]*)>(.*?)</form>", _html(response), re.DOTALL)
        if f'action="{LOGOUT_URL}"' in attrs and 'method="post"' in attrs.lower()
    ]
    assert len(logout_forms) == 1
    assert any("登出" in text for _, text in _buttons(logout_forms[0]))

    # 登出只接受 POST（SDS 4.1.3）；文件未規定 GET 的回應，只檢查仍為登入狀態
    client.get(LOGOUT_URL)
    _assert_logged_in_as(client, s1)

    client.post(LOGOUT_URL)
    _assert_redirects_to_path(client.get(COURSE_LIST), LOGIN_URL)


def test_acc13_anonymous_redirected_to_login(client, c1):
    """TC-ACC-13：未登入時導向登入頁，註冊頁與登入頁除外（FR-2.5）。"""
    for url in (COURSE_LIST, ACCOUNT_URL, "/courses/new/", _course_page(c1)):
        _assert_redirects_to_path(client.get(url), LOGIN_URL)

    for url in (REGISTER_URL, LOGIN_URL):
        assert client.get(url).status_code == 200


def test_acc14_session_persists(client, s1, c1):
    """TC-ACC-14：登入狀態的維持與逾期設定（EIR-15.2）。"""
    # 兩週（DD-6 沿用 Django 預設）
    assert settings.SESSION_COOKIE_AGE == 1209600

    client.force_login(s1)
    for url in (COURSE_LIST, _course_page(c1), ACCOUNT_URL):
        assert client.get(url).status_code == 200
