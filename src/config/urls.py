"""根網址：各 app 的網址依 architecture.md 3.1 節的前綴掛上。

與單一課程有關的網址以 /courses/<course_id>/ 開頭，view 與 common 的裝飾器
從網址參數取得 course_id（module-list.md）。
"""
from django.urls import include, path

urlpatterns = [
    # /register/、/login/、/logout/、/account/
    path("", include("accounts.urls")),
    # /、/courses/new/、/courses/manage/、/courses/<course_id>/...
    path("", include("courses.urls")),
    path("courses/<int:course_id>/announcements/", include("announcements.urls")),
    path("courses/<int:course_id>/board/", include("board.urls")),
    path("courses/<int:course_id>/assignments/", include("assignments.urls")),
]

# handler404（DD-9：網址不存在時導回課程列表）屬於 common 的實作，
# 由 common 實作 PR 加上（STS TC-COM-11、SDS 4.6.2）
