"""accounts 註冊與身分的測試（STS 4.1 TC-ACC-01～TC-ACC-08）。

SRS、SDS、STS 未規定、經負責人確認的約定：確認密碼的欄位名稱為 password_confirm；
template context 以 form 提供表單；切換顯示／隱藏的按鈕為文字含「顯示」的 <button type="button">，
每個密碼欄位各一個；身分沒有空白選項。
"""
import re
from urllib.parse import urlsplit

from accounts.models import Role, User

REGISTER_URL = "/register/"
ACCOUNT_URL = "/account/"
LOGIN_PATH = "/login/"
# STS 4.1.5 的合法註冊資料
VALID_DATA = {
    "account": "s1234567",
    "password": "abcd1234",
    "password_confirm": "abcd1234",
    "name": "測試學生",
    "role": "STUDENT",
}


def _html(response):
    return response.content.decode("utf-8")


def _password_inputs(html, name):
    """指定名稱且預設遮蔽（type="password"）的 input。"""
    return [tag for tag in re.findall(r"<input\b[^>]*>", html)
            if f'name="{name}"' in tag and 'type="password"' in tag]


def _toggle_buttons(html):
    """切換顯示／隱藏密碼的按鈕。"""
    return [text for attrs, text in re.findall(
                r"<button\b([^>]*)>(.*?)</button>", html, re.DOTALL)
            if 'type="button"' in attrs and "顯示" in text]


def _post_rejected(client, data):
    """送出註冊並確認被拒絕：留在註冊頁，且沒有新增帳號。回傳 (表單, HTML)。"""
    before_count = User.objects.count()
    response = client.post(REGISTER_URL, data)
    assert User.objects.count() == before_count
    assert response.status_code == 200
    assert response.context is not None and "form" in response.context
    return response.context["form"], _html(response)


def test_acc01_register_page_fields(client, db):
    """TC-ACC-01：註冊頁的欄位與身分選項（FR-1.1、FR-1.2、EIR-1.1、EIR-1.2）。"""
    response = client.get(REGISTER_URL)
    assert response.status_code == 200
    assert response.context is not None and "form" in response.context
    form = response.context["form"]
    assert set(form.fields) == set(VALID_DATA)

    html = _html(response)
    for field in VALID_DATA:
        assert f'name="{field}"' in html

    # 身分只有兩個選項，沒有空白選項；順序未規定
    assert sorted(form.fields["role"].choices) == [
        ("STUDENT", "學生"), ("TEACHER", "教師")]

    # 兩個密碼欄位預設遮蔽，並各有一個切換按鈕
    assert len(_password_inputs(html, "password")) == 1
    assert len(_password_inputs(html, "password_confirm")) == 1
    assert len(_toggle_buttons(html)) == 2


def test_acc02_register_with_role(client, db):
    """TC-ACC-02：註冊時選擇教師或學生身分（FR-1.2）。"""
    client.post(REGISTER_URL, {
        **VALID_DATA, "account": "t1234567", "role": "TEACHER"})
    client.post(REGISTER_URL, VALID_DATA)
    assert dict(User.objects.values_list("account", "role")) == {
        "t1234567": Role.TEACHER,
        "s1234567": Role.STUDENT,
    }

    # 不在選項中的身分值；帳號未使用過，排除因帳號重複而被拒絕
    form, _ = _post_rejected(client, {
        **VALID_DATA, "account": "a1234567", "role": "ADMIN"})
    assert form.errors.get("role")


def test_acc03_role_cannot_be_changed(client, s1):
    """TC-ACC-03：註冊後無法更改身分（FR-1.3、EIR-1.4）。"""
    client.force_login(s1)
    response = client.get(ACCOUNT_URL)
    assert response.status_code == 200
    assert 'name="role"' not in _html(response)

    # 文件未規定這個 POST 的回應，只檢查身分沒有被修改
    client.post(ACCOUNT_URL, {
        "account": s1.account, "name": s1.name, "role": "TEACHER"})
    s1.refresh_from_db()
    assert s1.role == Role.STUDENT


def test_acc04_register_rejects_invalid_password(client, db):
    """TC-ACC-04：密碼不符合規則時拒絕註冊（FR-1.4、NFR-SEC-01、EIR-1.3）。"""
    form, html = _post_rejected(client, {
        **VALID_DATA, "password": "abc123", "password_confirm": "abc123"})

    # 其他欄位都合法，只有密碼欄位有錯誤；訊息文字未規定（STS 4.1.9），但須顯示在頁面上
    assert set(form.errors) == {"password"}
    for message in form.errors["password"]:
        assert message in html


def test_acc05_register_password_mismatch(client, db):
    """TC-ACC-05：兩次密碼不一致時拒絕註冊（FR-1.5、EIR-1.3、EIR-12.4、NFR-COM-02）。"""
    form, html = _post_rejected(client, {
        **VALID_DATA, "password": "abcd1234", "password_confirm": "abcd5678"})

    # EIR-1.3 只規定「相關欄位」，錯誤在密碼或確認密碼欄位皆可
    assert form.errors in (
        {"password": ["兩次密碼不一致"]},
        {"password_confirm": ["兩次密碼不一致"]},
    )
    assert "兩次密碼不一致" in html


def test_acc06_register_duplicate_account(client, s1):
    """TC-ACC-06：帳號已被註冊時拒絕註冊（FR-1.6、EIR-1.3、EIR-12.4、NFR-COM-02）。"""
    form, html = _post_rejected(client, {**VALID_DATA, "account": s1.account})

    assert form.errors == {"account": ["此帳號已被註冊"]}
    assert "此帳號已被註冊" in html


def test_acc07_register_blank_fields(client, db):
    """TC-ACC-07：欄位空白時拒絕註冊並標示欄位（FR-1.7、EIR-1.3）。"""
    for field in VALID_DATA:
        form, html = _post_rejected(client, {**VALID_DATA, field: ""})

        # 不要求其他欄位沒有錯誤：密碼空白時，也可能同時出現兩次密碼不一致的錯誤
        assert form.errors.get(field), f"{field} 空白時沒有錯誤原因"
        for message in form.errors[field]:
            assert message in html


def test_acc08_register_success_redirects_to_login(client, db):
    """TC-ACC-08：註冊成功後導向登入頁（FR-1.8、EIR-1.5）。"""
    response = client.post(REGISTER_URL, VALID_DATA)

    user = User.objects.get()
    assert (user.account, user.name, user.role) == (
        "s1234567", "測試學生", Role.STUDENT)
    # 密碼只儲存雜湊，不儲存明文（SDS 4.1.2、DD-6）
    assert user.check_password("abcd1234") is True
    assert user.password != "abcd1234"
    assert response.status_code in (301, 302, 303, 307, 308)
    assert urlsplit(response["Location"]).path == LOGIN_PATH
