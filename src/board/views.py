"""board 的 view（FR-7），見 docs/module-list.md。只使用函式寫法的 view（architecture.md 第 1 章）。

權限一律由 common.permissions 的裝飾器檢查（SDS 4.4.4、4.6）；裝飾器已確認課程與留言存在、
留言屬於網址中的課程，view 內直接讀取。
"""
from django.shortcuts import redirect, render

from common.permissions import (
    is_course_teacher, member_required,
    message_author_or_course_teacher_required, message_author_required)
from courses.models import Course

from .forms import MessageForm
from .models import Message


def _board_redirect(course_id):
    return redirect("board:board_page", course_id=course_id)


def _render_board(request, course, form):
    return render(request, "board/board_page.html", {
        "course": course,
        # Message.Meta.ordering：由舊到新（FR-7.3）
        "board_messages": Message.objects.filter(course=course).select_related("author"),
        "is_course_teacher": is_course_teacher(request.user, course),
        "form": form,
    })


@member_required
def board_page(request, course_id):
    """FR-7.1、FR-7.3、EIR-8.1、EIR-8.2"""
    course = Course.objects.get(pk=course_id)
    return _render_board(request, course, MessageForm())


@member_required
def post_message(request, course_id):
    """FR-7.2、EIR-8.4：課程與作者由伺服器指定。"""
    if request.method != "POST":
        return _board_redirect(course_id)
    course = Course.objects.get(pk=course_id)
    form = MessageForm(request.POST)
    if not form.is_valid():
        # 表單有誤時在欄位旁顯示原因（SDS 4.4.3）
        return _render_board(request, course, form)
    message = form.save(commit=False)
    message.course = course
    message.author = request.user
    message.save()
    return _board_redirect(course_id)


@member_required
@message_author_required
def edit_message(request, course_id, message_id):
    """FR-7.4、EIR-8.4：只有仍在課程內的留言作者能編輯。"""
    message = Message.objects.get(pk=message_id)
    if request.method == "POST":
        form = MessageForm(request.POST, instance=message)
        if form.is_valid():
            form.save()
            return _board_redirect(course_id)
        # 表單有誤時顯示原因，資料庫中的原留言不變（SDS 4.4.3）
    else:
        form = MessageForm(instance=message)
    return render(request, "board/edit_message.html", {
        "course": message.course,
        "message": message,
        "form": form,
    })


@member_required
@message_author_or_course_teacher_required
def delete_message(request, course_id, message_id):
    """FR-4.7、FR-7.4、FR-7.5、EIR-12.1：只接受 POST，不能只靠開啟網址刪除。"""
    if request.method == "POST":
        Message.objects.filter(pk=message_id).delete()
    return _board_redirect(course_id)
