"""courses 的 view（FR-3、FR-4、FR-5），見 docs/module-list.md 與 docs/SDS.md 4.2.3。

只使用函式寫法的 view（architecture.md 第 1 章）；權限一律使用 common.permissions 裝飾器。
"""
from django.contrib import messages
from django.shortcuts import redirect, render

from announcements.models import Announcement
from common.permissions import (
    course_teacher_required,
    is_course_teacher,
    is_teacher,
    member_required,
    student_required,
    teacher_required,
)
from courses.forms import (
    AddStudentForm,
    CourseCreateForm,
    CourseSettingsForm,
    JoinForm,
)
from courses.models import Course, Enrollment


def course_list(request):  # FR-3.9、EIR-3.1～EIR-3.3
    """課程列表頁：教師看到自己建立的課程，學生看到已加入的課程。"""
    user_is_teacher = is_teacher(request.user)
    if user_is_teacher:
        courses = Course.objects.filter(teacher=request.user)
    else:
        courses = Course.objects.filter(enrollment__student=request.user)
    return render(
        request,
        "courses/course_list.html",
        {
            "courses": courses,
            "is_teacher": user_is_teacher,
        },
    )


@teacher_required  # NFR-SEC-02：只有教師能建立課程（FR-3.1）
def create_course(request):  # FR-3.1～FR-3.4、EIR-4.1～EIR-4.3
    """建立課程並產生課碼，成功後導向新課程的課程頁顯示課碼。"""
    form = CourseCreateForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        course = form.save(commit=False)
        course.teacher = request.user
        course.course_code = Course.generate_code(course.dept_code)
        course.save()
        return redirect("courses:course_page", course_id=course.pk)
    return render(request, "courses/create_course.html", {"form": form})


@member_required  # NFR-SEC-02：只有課程成員能進入課程頁（FR-4.7）
def course_page(request, course_id):  # FR-3.10、FR-3.11、FR-6.3、EIR-5.1～EIR-5.4
    """課程頁：顯示課程資訊、課碼、所有公告，以及成員名單、留言板、作業入口。"""
    course = Course.objects.get(pk=course_id)
    announcements = Announcement.objects.filter(course=course)
    return render(
        request,
        "courses/course_page.html",
        {
            "course": course,
            "announcements": announcements,
            "is_course_teacher": is_course_teacher(request.user, course),
        },
    )


@course_teacher_required  # NFR-SEC-02：只有該課程的教師（FR-3.7、FR-3.8）
def course_settings(request, course_id):  # FR-3.7、FR-3.8、EIR-5.4、EIR-12.1
    """課程設定頁：編輯課程名稱與說明，或暫停／恢復課碼。"""
    course = Course.objects.get(pk=course_id)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "suspend":
            course.code_suspended = True
            course.save(update_fields=["code_suspended"])
            return redirect("courses:course_page", course_id=course.pk)
        if action == "resume":
            course.code_suspended = False
            course.save(update_fields=["code_suspended"])
            return redirect("courses:course_page", course_id=course.pk)
        form = CourseSettingsForm(request.POST, instance=course)
        if form.is_valid():
            form.save()
            return redirect("courses:course_page", course_id=course.pk)
    else:
        form = CourseSettingsForm(instance=course)
    return render(
        request,
        "courses/course_settings.html",
        {
            "course": course,
            "form": form,
        },
    )


@student_required  # NFR-SEC-02：只有學生能管理課程（FR-4.1、FR-4.6）
def manage_courses(request):  # EIR-3.4、EIR-12.1、EIR-12.2
    """管理課程頁：提供課碼加入表單與已加入課程（含退出按鈕）。"""
    courses = Course.objects.filter(enrollment__student=request.user)
    return render(
        request,
        "courses/manage_courses.html",
        {
            "form": JoinForm(user=request.user),
            "courses": courses,
        },
    )


@student_required  # NFR-SEC-02：只有學生能以課碼加入（FR-4.1）
def join_course(request):  # FR-4.1～FR-4.5、EIR-3.5、EIR-3.6
    """以課碼加入課程（只接受 POST）。"""
    if request.method != "POST":
        return redirect("courses:manage_courses")
    form = JoinForm(request.POST, user=request.user)
    if form.is_valid():
        Enrollment.objects.create(student=request.user, course=form.course)
        messages.success(request, "已成功加入課程")
        return redirect("courses:manage_courses")
    courses = Course.objects.filter(enrollment__student=request.user)
    return render(
        request,
        "courses/manage_courses.html",
        {
            "form": form,
            "courses": courses,
        },
    )


@student_required  # NFR-SEC-02：只有學生能退出課程（FR-4.6）
@member_required  # NFR-SEC-02：必須為該課程成員（FR-4.7）
def withdraw(request, course_id):  # FR-4.6、FR-4.8、EIR-12.1
    """退出課程（只接受 POST）：只刪除 Enrollment，保留繳交與留言。"""
    if request.method == "POST":
        Enrollment.objects.filter(student=request.user, course_id=course_id).delete()
    return redirect("courses:manage_courses")


@member_required  # NFR-SEC-02：只有課程成員能查看成員名單（FR-4.7、FR-5.1）
def member_list(request, course_id):  # FR-5.1、FR-5.2、EIR-6.1、EIR-6.2
    """成員名單：顯示教師與目前修課學生的姓名、帳號與身分。"""
    course = Course.objects.get(pk=course_id)
    return render(
        request,
        "courses/member_list.html",
        {
            "course": course,
            "teacher": course.teacher,
            "students": course.current_students(),
            "is_course_teacher": is_course_teacher(request.user, course),
        },
    )


@course_teacher_required  # NFR-SEC-02：只有該課程的教師能手動加入學生（FR-5.3）
def add_student(request, course_id):  # FR-5.3～FR-5.5、EIR-6.2、EIR-6.3
    """教師輸入學生帳號手動加入課程。"""
    course = Course.objects.get(pk=course_id)
    form = AddStudentForm(request.POST or None, course=course)
    if request.method == "POST" and form.is_valid():
        Enrollment.objects.create(student=form.student, course=course)
        return redirect("courses:member_list", course_id=course.pk)
    return render(
        request,
        "courses/add_student.html",
        {
            "course": course,
            "form": form,
        },
    )
