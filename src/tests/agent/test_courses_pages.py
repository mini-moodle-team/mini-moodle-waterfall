"""courses 課程列表、課程頁與管理課程頁的測試（STS 4.2 TC-CRS-09～TC-CRS-12）。

註：TC-CRS-19 需依賴 board 與 assignments，不在本檔案，將於 assignments 的 PR 補上。
"""

COURSE_LIST = "/"
MANAGE_URL = "/courses/manage/"
JOIN_URL = "/courses/manage/join/"


def _course_page(course):
    return f"/courses/{course.pk}/"


def _settings_url(course):
    return f"/courses/{course.pk}/settings/"


def _withdraw_url(course):
    return f"/courses/{course.pk}/withdraw/"


def _assert_redirects_to(response, url):
    # STS 4.0：回應為重新導向，且目的網址正確
    assert response.status_code in (301, 302, 303, 307, 308)
    assert response["Location"] == url


def test_crs09_course_list_shows_own_courses(client, t1, s1, s2, c1, c2):
    """TC-CRS-09：課程列表顯示使用者所屬的課程（FR-3.9、FR-3.10、EIR-3.1）。"""
    # 改用較獨特的課程名稱，避免短字串碰巧出現在 CSRF token 中
    c1.name = "軟體工程導論"
    c1.save()
    c2.name = "作業系統實務"
    c2.save()

    # T1 看到 C1 的名稱與課碼、看不到 C2
    client.force_login(t1)
    t1_res = client.get(COURSE_LIST)
    assert t1_res.status_code == 200
    t1_html = t1_res.content.decode("utf-8")
    assert c1.name in t1_html
    assert c1.course_code in t1_html
    assert c2.name not in t1_html
    assert c2.course_code not in t1_html

    # S1 看到 C1 的名稱與課碼、看不到 C2
    client.force_login(s1)
    s1_res = client.get(COURSE_LIST)
    assert s1_res.status_code == 200
    s1_html = s1_res.content.decode("utf-8")
    assert c1.name in s1_html
    assert c1.course_code in s1_html
    assert c2.name not in s1_html
    assert c2.course_code not in s1_html

    # S2 沒有任何課程
    client.force_login(s2)
    s2_res = client.get(COURSE_LIST)
    assert s2_res.status_code == 200
    s2_html = s2_res.content.decode("utf-8")
    assert c1.name not in s2_html
    assert c1.course_code not in s2_html
    assert c2.name not in s2_html
    assert c2.course_code not in s2_html


def test_crs10_course_page_shows_info_and_code(client, t1, s1, c1):
    """TC-CRS-10：課程頁向所有成員顯示課程資訊與課碼（FR-3.10、EIR-5.1）。"""
    for user in (t1, s1):
        client.force_login(user)
        response = client.get(_course_page(c1))
        assert response.status_code == 200
        html = response.content.decode("utf-8")
        assert c1.name in html
        assert c1.description in html
        assert c1.course_code in html


def test_crs11_code_status_only_for_teacher(client, t1, s1, c1):
    """TC-CRS-11：課碼狀態與課程設定入口只向教師顯示（FR-3.11、EIR-5.3、EIR-5.4）。"""
    # 課碼可使用時，T1 看到「可使用」與「課程設定」入口
    client.force_login(t1)
    t1_res = client.get(_course_page(c1))
    assert t1_res.status_code == 200
    t1_html = t1_res.content.decode("utf-8")
    assert "可使用" in t1_html
    assert "課程設定" in t1_html
    assert _settings_url(c1) in t1_html

    # S1 看不到課碼狀態與「課程設定」入口
    client.force_login(s1)
    s1_res = client.get(_course_page(c1))
    assert s1_res.status_code == 200
    s1_html = s1_res.content.decode("utf-8")
    assert "可使用" not in s1_html
    assert "已暫停" not in s1_html
    assert "課程設定" not in s1_html
    assert _settings_url(c1) not in s1_html

    # 暫停課碼後，T1 看到「已暫停」與「課程設定」入口；S1 仍看不到「已暫停」與「可使用」
    c1.code_suspended = True
    c1.save()
    client.force_login(t1)
    t1_suspended_res = client.get(_course_page(c1))
    assert t1_suspended_res.status_code == 200
    t1_suspended_html = t1_suspended_res.content.decode("utf-8")
    assert "已暫停" in t1_suspended_html
    assert "可使用" not in t1_suspended_html
    assert "課程設定" in t1_suspended_html

    client.force_login(s1)
    s1_suspended_res = client.get(_course_page(c1))
    assert s1_suspended_res.status_code == 200
    s1_suspended_html = s1_suspended_res.content.decode("utf-8")
    assert "已暫停" not in s1_suspended_html
    assert "可使用" not in s1_suspended_html
    assert "課程設定" not in s1_suspended_html
    assert _settings_url(c1) not in s1_suspended_html


def test_crs12_manage_courses_page(client, t1, s1, c1):
    """TC-CRS-12：管理課程頁的入口與內容（FR-4.1、FR-4.6、EIR-3.3、EIR-3.4）。"""
    # S1 的課程列表有「管理課程」入口
    client.force_login(s1)
    s1_list_res = client.get(COURSE_LIST)
    assert s1_list_res.status_code == 200
    s1_list_html = s1_list_res.content.decode("utf-8")
    assert "管理課程" in s1_list_html
    assert MANAGE_URL in s1_list_html

    # S1 開啟管理課程頁：有課碼輸入欄位、加入按鈕、C1 與其退出按鈕
    manage_res = client.get(MANAGE_URL)
    assert manage_res.status_code == 200
    manage_html = manage_res.content.decode("utf-8")
    assert 'name="course_code"' in manage_html
    assert JOIN_URL in manage_html
    assert "加入" in manage_html
    assert c1.name in manage_html
    assert _withdraw_url(c1) in manage_html
    assert "退出" in manage_html

    # T1 的課程列表沒有「管理課程」入口，且進入管理課程頁導回 /
    client.force_login(t1)
    t1_list_res = client.get(COURSE_LIST)
    assert t1_list_res.status_code == 200
    t1_list_html = t1_list_res.content.decode("utf-8")
    assert "管理課程" not in t1_list_html
    assert MANAGE_URL not in t1_list_html

    _assert_redirects_to(client.get(MANAGE_URL), COURSE_LIST)
