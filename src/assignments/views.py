"""assignments 的 view（FR-8），見 docs/module-list.md 與 docs/SDS.md 4.5。

只使用函式寫法的 view（architecture.md 第 1 章）；權限與資源歸屬一律由
common.permissions 的裝飾器檢查（SDS 4.5、4.6）。
"""
from pathlib import Path
from uuid import uuid4

from django.conf import settings
from django.http import FileResponse
from django.shortcuts import redirect, render
from django.utils import timezone

from common.permissions import (
    course_teacher_required,
    is_course_teacher,
    member_required,
    student_required,
)
from courses.models import Course

from .forms import AssignmentForm, GradeForm, SubmissionForm
from .models import Assignment, Submission


def _save_uploaded_pdf(uploaded_file):
    """以隨機檔名將 PDF 寫入 settings.MEDIA_ROOT，並回傳儲存檔名（SDS 4.5.4）。"""
    upload_dir = Path(settings.MEDIA_ROOT)
    upload_dir.mkdir(parents=True, exist_ok=True)
    stored_name = f"{uuid4().hex}.pdf"
    target = upload_dir / stored_name
    with target.open("wb") as fh:
        for chunk in uploaded_file.chunks():
            fh.write(chunk)
    return stored_name


def _delete_stored_file(stored_name):
    """安全刪除已儲存的檔案；檔名為空或檔案不存在時不出錯。"""
    if not stored_name:
        return
    path = Path(settings.MEDIA_ROOT) / stored_name
    path.unlink(missing_ok=True)


def _build_detail_context(request, course, assignment, submit_form=None):
    """組裝作業內容頁所需資料；成績未發布前不將分數與評語傳入模板（FR-8.10）。"""
    teacher_flag = is_course_teacher(request.user, course)
    student_submission = None
    grades_visible = False
    published_score = None
    published_comment = ""

    if not teacher_flag:
        student_submission = Submission.objects.filter(
            assignment=assignment, student=request.user
        ).first()
        if student_submission is not None:
            grade_info = student_submission.published_grade()
            if grade_info is not None:
                grades_visible = True
                published_score, published_comment = grade_info

    context = {
        "course": course,
        "assignment": assignment,
        "is_course_teacher": teacher_flag,
        "student_submission": student_submission,
        "grades_visible": grades_visible,
        "form": submit_form if submit_form is not None else SubmissionForm(),
    }
    if grades_visible:
        context["published_score"] = published_score
        context["published_comment"] = published_comment
    return context


def _build_status_table_context(course, assignment, invalid_submission_id=None, invalid_form=None):
    """組裝繳交狀況總表所需資料，僅列出目前課程成員（FR-8.11、DD-3）。"""
    submissions_by_student = {
        sub.student_id: sub
        for sub in Submission.objects.filter(assignment=assignment).select_related("student")
    }
    rows = []
    for student in course.current_students():
        sub = submissions_by_student.get(student.pk)
        row_form = None
        if sub is not None:
            if invalid_submission_id == sub.pk and invalid_form is not None:
                row_form = invalid_form
            else:
                row_form = GradeForm(
                    submission=sub,
                    auto_id=f"id_sub_{sub.pk}_%s",
                )
        rows.append(
            {
                "student": student,
                "submission": sub,
                "form": row_form,
            }
        )
    context = {
        "course": course,
        "assignment": assignment,
        "rows": rows,
    }
    if invalid_form is not None:
        context["form"] = invalid_form
    return context



def _save_submission(assignment, student, uploaded):
    """儲存繳交：第一次繳交建立紀錄；重新繳交先存新檔並更新原紀錄（保留分數），再刪除舊檔（FR-8.4、FR-8.6、DD-1）。"""
    new_stored_name = _save_uploaded_pdf(uploaded)
    now = timezone.now()
    existing = Submission.objects.filter(
        assignment=assignment, student=student
    ).first()
    if existing is not None:
        old_stored_name = existing.stored_name
        existing.original_name = uploaded.name
        existing.stored_name = new_stored_name
        existing.submitted_at = now
        existing.save()
        _delete_stored_file(old_stored_name)
    else:
        Submission.objects.create(
            assignment=assignment,
            student=student,
            original_name=uploaded.name,
            stored_name=new_stored_name,
            submitted_at=now,
        )


@member_required  # NFR-SEC-02：只有課程成員能查看作業列表（FR-4.7、FR-8.3）
def assignment_list(request, course_id):  # FR-8.3、EIR-9.1
    """作業列表頁：列出該課程所有作業的標題與截止時間。"""
    course = Course.objects.get(pk=course_id)
    assignments = Assignment.objects.filter(course=course).order_by("due_at", "pk")
    return render(
        request,
        "assignments/list.html",
        {
            "course": course,
            "assignments": assignments,
            "is_course_teacher": is_course_teacher(request.user, course),
        },
    )


@member_required  # NFR-SEC-02：只有課程成員能查看且作業須屬於該課程（FR-8.3）
def assignment_detail(request, course_id, assignment_id):  # FR-8.3、FR-8.10、EIR-9.2
    """作業內容頁：顯示說明、滿分、附件下載，以及教師管理或學生繳交與成績。"""
    course = Course.objects.get(pk=course_id)
    assignment = Assignment.objects.get(pk=assignment_id)
    context = _build_detail_context(request, course, assignment)
    return render(request, "assignments/detail.html", context)


@course_teacher_required  # NFR-SEC-02：只有該課程的教師能建立作業（FR-8.1）
def create_assignment(request, course_id):  # FR-8.1、EIR-9.3
    """建立作業：驗證通過才儲存附件與作業資料，驗證失敗不留下檔案。"""
    course = Course.objects.get(pk=course_id)
    if request.method == "POST":
        form = AssignmentForm(request.POST, request.FILES)
        if form.is_valid():
            assignment = form.save(commit=False)
            assignment.course = course
            uploaded = form.cleaned_data.get("attachment")
            if uploaded is not None:
                assignment.attachment_original_name = uploaded.name
                assignment.attachment_stored_name = _save_uploaded_pdf(uploaded)
            assignment.save()
            return redirect(
                "assignments:assignment_detail",
                course_id=course.pk,
                assignment_id=assignment.pk,
            )
    else:
        form = AssignmentForm()
    return render(
        request,
        "assignments/form.html",
        {
            "course": course,
            "form": form,
            "is_edit": False,
        },
    )


@course_teacher_required  # NFR-SEC-02：只有該課程的教師能編輯作業（FR-8.2）
def edit_assignment(request, course_id, assignment_id):  # FR-8.2、DD-10、EIR-9.3
    """編輯作業：帶入原本的所有欄位；上傳新附件時先存新檔並更新紀錄，再刪舊檔。"""
    course = Course.objects.get(pk=course_id)
    assignment = Assignment.objects.get(pk=assignment_id)
    if request.method == "POST":
        form = AssignmentForm(request.POST, request.FILES, instance=assignment)
        if form.is_valid():
            old_stored_name = assignment.attachment_stored_name
            updated = form.save(commit=False)
            uploaded = form.cleaned_data.get("attachment")
            replaced_attachment = False
            if uploaded is not None:
                updated.attachment_original_name = uploaded.name
                updated.attachment_stored_name = _save_uploaded_pdf(uploaded)
                replaced_attachment = True
            updated.save()
            if replaced_attachment and old_stored_name:
                _delete_stored_file(old_stored_name)
            return redirect(
                "assignments:assignment_detail",
                course_id=course.pk,
                assignment_id=assignment.pk,
            )
    else:
        form = AssignmentForm(instance=assignment)
    return render(
        request,
        "assignments/form.html",
        {
            "course": course,
            "assignment": assignment,
            "form": form,
            "is_edit": True,
        },
    )


@course_teacher_required  # NFR-SEC-02：只有該課程的教師能刪除作業（FR-8.2、FR-8.15）
def delete_assignment(request, course_id, assignment_id):  # FR-8.2、FR-8.15、EIR-12.1
    """刪除作業：只接受 POST；先取得所有儲存檔名，刪除資料庫成功後再刪除檔案。"""
    if request.method != "POST":
        return redirect(
            "assignments:assignment_detail",
            course_id=course_id,
            assignment_id=assignment_id,
        )
    assignment = Assignment.objects.get(pk=assignment_id)
    files_to_delete = list(
        Submission.objects.filter(assignment=assignment).values_list(
            "stored_name", flat=True
        )
    )
    if assignment.attachment_stored_name:
        files_to_delete.append(assignment.attachment_stored_name)
    assignment.delete()
    for stored_name in files_to_delete:
        _delete_stored_file(stored_name)
    return redirect("assignments:assignment_list", course_id=course_id)


@member_required  # NFR-SEC-02：只有課程成員能下載附件（FR-8.3）
def download_attachment(request, course_id, assignment_id):  # FR-8.3、EIR-9.2、EIR-14.2
    """下載作業附件：有附件且檔案存在時以原始檔名傳送。"""
    assignment = Assignment.objects.get(pk=assignment_id)
    if not assignment.attachment_stored_name:
        return redirect(
            "assignments:assignment_detail",
            course_id=course_id,
            assignment_id=assignment_id,
        )
    file_path = Path(settings.MEDIA_ROOT) / assignment.attachment_stored_name
    if not file_path.exists():
        return redirect(
            "assignments:assignment_detail",
            course_id=course_id,
            assignment_id=assignment_id,
        )
    return FileResponse(
        file_path.open("rb"),
        as_attachment=True,
        filename=assignment.attachment_original_name,
    )


@student_required  # NFR-SEC-02：只有學生能繳交作業（FR-8.4）
@member_required  # NFR-SEC-02：須為該課程成員且作業屬於該課程（FR-4.7）
def submit(request, course_id, assignment_id):  # FR-8.4～FR-8.6、DD-1、EIR-10.1
    """學生繳交與重新繳交作業：驗證通過先存新檔並更新原紀錄（保留分數），最後刪除舊檔。"""
    if request.method != "POST":
        return redirect(
            "assignments:assignment_detail",
            course_id=course_id,
            assignment_id=assignment_id,
        )
    course = Course.objects.get(pk=course_id)
    assignment = Assignment.objects.get(pk=assignment_id)
    form = SubmissionForm(request.POST, request.FILES)
    if not form.is_valid():
        context = _build_detail_context(request, course, assignment, submit_form=form)
        return render(request, "assignments/detail.html", context)

    _save_submission(assignment, request.user, form.cleaned_data["file"])
    return redirect(
        "assignments:assignment_detail",
        course_id=course.pk,
        assignment_id=assignment.pk,
    )


@course_teacher_required  # NFR-SEC-02：只有該課程的教師能下載學生繳交（FR-8.7）
def download_submission(request, course_id, assignment_id, submission_id):  # FR-8.7、EIR-11.2
    """下載學生繳交檔案：以原始檔名傳送。"""
    submission = Submission.objects.get(pk=submission_id)
    file_path = Path(settings.MEDIA_ROOT) / submission.stored_name
    if not file_path.exists():
        return redirect(
            "assignments:status_table",
            course_id=course_id,
            assignment_id=assignment_id,
        )
    return FileResponse(
        file_path.open("rb"),
        as_attachment=True,
        filename=submission.original_name,
    )


@course_teacher_required  # NFR-SEC-02：只有該課程的教師能查看繳交狀況總表（FR-8.11）
def status_table(request, course_id, assignment_id):  # FR-8.11、EIR-11.1、DD-3
    """繳交狀況總表：列出目前課程成員的繳交狀態、遲交標記、分數與批改表單。"""
    course = Course.objects.get(pk=course_id)
    assignment = Assignment.objects.get(pk=assignment_id)
    context = _build_status_table_context(course, assignment)
    return render(request, "assignments/status_table.html", context)


@course_teacher_required  # NFR-SEC-02：只有該課程的教師能批改（FR-8.8、FR-8.9）
def grade(request, course_id, assignment_id, submission_id):  # FR-8.8、FR-8.9、FR-8.14
    """批改繳交：只接受 POST；驗證失敗回傳總表並顯示錯誤，原分數與評語不變。"""
    if request.method != "POST":
        return redirect(
            "assignments:status_table",
            course_id=course_id,
            assignment_id=assignment_id,
        )
    course = Course.objects.get(pk=course_id)
    assignment = Assignment.objects.get(pk=assignment_id)
    submission = Submission.objects.select_related("assignment").get(pk=submission_id)
    form = GradeForm(
        request.POST,
        submission=submission,
        auto_id=f"id_sub_{submission.pk}_%s",
    )
    if form.is_valid():
        submission.save(update_fields=["score", "comment"])
        return redirect(
            "assignments:status_table",
            course_id=course.pk,
            assignment_id=assignment.pk,
        )
    context = _build_status_table_context(
        course,
        assignment,
        invalid_submission_id=submission.pk,
        invalid_form=form,
    )
    return render(request, "assignments/status_table.html", context)


@course_teacher_required  # NFR-SEC-02：只有該課程的教師能發布成績（FR-8.10）
def publish_grades(request, course_id, assignment_id):  # FR-8.10、EIR-11.4、EIR-12.1
    """發布成績：只接受 POST。"""
    if request.method == "POST":
        assignment = Assignment.objects.get(pk=assignment_id)
        assignment.grades_published = True
        assignment.save(update_fields=["grades_published"])
    return redirect(
        "assignments:assignment_detail",
        course_id=course_id,
        assignment_id=assignment_id,
    )
