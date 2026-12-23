"""根網址：各 app 的網址依 architecture.md 3.1 節的前綴掛上。

與單一課程有關的網址以 /courses/<course_id>/ 開頭，view 與 common 的裝飾器
從網址參數取得 course_id（module-list.md）。
"""
from django.shortcuts import redirect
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


def redirect_to_course_list(request, exception):
    """網址不存在時導回課程列表，不顯示 Django 的英文錯誤頁（DD-9、SDS 4.6.2、EIR-12.4）。

    未登入時，課程列表再由 LoginRequiredMiddleware 導向登入頁（FR-2.5）。
    Django 只在 DEBUG = False 時使用 handler404（STS 4.6.9）。
    """
    return redirect("/")


handler404 = redirect_to_course_list
