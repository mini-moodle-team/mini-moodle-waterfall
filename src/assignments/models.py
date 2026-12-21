"""assignments 的資料模型（FR-8）。

Assignment(course → Course, title, description, due_at, max_score, attachment_original_name?,
attachment_stored_name?, grades_published)、Submission(assignment → Assignment, student → User,
original_name, stored_name, submitted_at, score nullable, comment)（docs/module-list.md、uml/puml/class.puml）。
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from courses.models import Course


class Assignment(models.Model):
    # 組合關係：刪除課程時一併刪除（class.puml）
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    # 標題、說明（可不填）、截止時間、滿分（FR-8.1）
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    due_at = models.DateTimeField()
    max_score = models.PositiveIntegerField()
    # 附件可不上傳，未上傳時為空字串（DD-4）
    attachment_original_name = models.CharField(max_length=255, blank=True, default="")
    attachment_stored_name = models.CharField(max_length=255, blank=True, default="")
    # 成績是否已發布（FR-8.10）
    grades_published = models.BooleanField(default=False)


class Submission(models.Model):
    # 刪除作業時一併刪除繳交紀錄（FR-8.15）
    assignment = models.ForeignKey(Assignment, on_delete=models.CASCADE)
    # 連到 User 而非 Enrollment，學生退出課程後繳交紀錄仍保留（FR-4.8）
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    original_name = models.CharField(max_length=255)
    # 隨機檔名（DD-1）
    stored_name = models.CharField(max_length=255)
    # 不用 auto_now_add：重新繳交時要更新（FR-8.6）
    submitted_at = models.DateTimeField(default=timezone.now)
    # 評分前為空（SDS 4.5.1）
    score = models.PositiveIntegerField(null=True, blank=True)
    comment = models.TextField(blank=True, default="")

    class Meta:
        # 每位學生每份作業最多一筆；重新繳交更新同一筆（SDS 4.5.1、DD-1）
        constraints = [
            models.UniqueConstraint(fields=["assignment", "student"], name="unique_submission"),
        ]
