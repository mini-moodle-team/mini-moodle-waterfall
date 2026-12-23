"""announcements 的 view（FR-6），見 docs/module-list.md 與 docs/SDS.md 4.3。

只使用函式寫法的 view（architecture.md 第 1 章）；權限一律由 common.permissions
的裝飾器檢查（SDS 4.3.4、4.6）。裝飾器已確認課程與公告存在、操作者為該課程教師，
且公告屬於網址中的課程，view 內直接讀取。
"""
from django.shortcuts import redirect, render

from common.permissions import course_teacher_required
from courses.models import Course

from .forms import AnnouncementForm
from .models import Announcement


@course_teacher_required  # NFR-SEC-02：只有該課程的教師（FR-6.1、FR-6.4）
def create_announcement(request, course_id):  # FR-6.1、EIR-7.2
    """發布公告：GET 顯示表單，POST 驗證通過後建立公告並導回課程頁。"""
    course = Course.objects.get(pk=course_id)
    form = AnnouncementForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        form.save_for(course)
        return redirect("courses:course_page", course_id=course.pk)
    return render(
        request,
        "announcements/form.html",
        {
            "course": course,
            "form": form,
            "is_edit": False,
        },
    )


@course_teacher_required  # NFR-SEC-02：只有該課程的教師且公告屬於該課程（FR-6.2、FR-6.4）
def edit_announcement(request, course_id, announcement_id):  # FR-6.2、EIR-7.2
    """編輯公告：GET 顯示預填原資料的表單，POST 驗證通過後儲存並導回課程頁。"""
    course = Course.objects.get(pk=course_id)
    announcement = Announcement.objects.get(pk=announcement_id)
    if request.method == "POST":
        form = AnnouncementForm(request.POST, instance=announcement)
        if form.is_valid():
            form.save()
            return redirect("courses:course_page", course_id=course.pk)
    else:
        form = AnnouncementForm(instance=announcement)
    return render(
        request,
        "announcements/form.html",
        {
            "course": course,
            "announcement": announcement,
            "form": form,
            "is_edit": True,
        },
    )


@course_teacher_required  # NFR-SEC-02：只有該課程的教師且公告屬於該課程（FR-6.2、FR-6.4）
def delete_announcement(request, course_id, announcement_id):  # FR-6.2、EIR-12.1
    """刪除公告：只接受 POST，不能只靠開啟網址刪除。"""
    if request.method == "POST":
        Announcement.objects.filter(pk=announcement_id).delete()
    return redirect("courses:course_page", course_id=course_id)
