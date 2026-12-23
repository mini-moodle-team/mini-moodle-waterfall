"""courses 課程成員存取權限的測試（STS 4.2 TC-CRS-19）。

本測試需同時存取課程頁、成員名單、留言板與作業列表，由 courses PR #24 延至
assignments 階段補上。
"""
from django.urls import reverse

COURSE_LIST = "/"


def _assert_redirects_to(response, url):
    # STS 4.0：回應為重新導向，且目的網址正確
    assert response.status_code in (301, 302, 303, 307, 308)
    assert response["Location"] == url


def test_crs19_only_members_can_enter_course(client, s1, s2, t2, c1):
    """TC-CRS-19：只有課程成員能進入課程頁面（FR-4.7、NFR-SEC-02）。"""
    urls = (
        f"/courses/{c1.pk}/",
        f"/courses/{c1.pk}/members/",
        reverse("board:board_page", kwargs={"course_id": c1.pk}),
        reverse("assignments:assignment_list", kwargs={"course_id": c1.pk}),
    )

    # S2、T2 不是 C1 成員：開啟四個網址都導回 /
    for user in (s2, t2):
        client.force_login(user)
        for url in urls:
            _assert_redirects_to(client.get(url), COURSE_LIST)

    # S1 是 C1 成員：四個網址都回應 200
    client.force_login(s1)
    for url in urls:
        assert client.get(url).status_code == 200
