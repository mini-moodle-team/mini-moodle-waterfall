"""board 的資料模型（FR-7）。

Message(course → Course, author → User, body, created_at)（docs/module-list.md、uml/puml/class.puml）。
"""
from django.conf import settings
from django.db import models
from django.utils import timezone

from courses.models import Course


class Message(models.Model):
    # 組合關係：刪除課程時一併刪除（class.puml）
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    # 連到 User 而非 Enrollment，學生退出課程後留言仍保留（FR-4.8）
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    body = models.TextField()
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        # 由舊到新（FR-7.3）
        ordering = ["created_at", "id"]

