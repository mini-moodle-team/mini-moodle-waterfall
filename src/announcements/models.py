"""announcements 的資料模型（FR-6）。

Announcement(course → Course, title, body, created_at)（docs/module-list.md、uml/puml/class.puml）。
"""
from django.db import models
from django.utils import timezone

from courses.models import Course


class Announcement(models.Model):
    # 公告屬於某一課程；組合關係，刪除課程時一併刪除（FR-6.1、class.puml）
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    body = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        # 由新到舊（SDS 4.3.2）
        ordering = ["-created_at", "-id"]
