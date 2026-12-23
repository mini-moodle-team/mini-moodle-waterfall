"""courses 的資料模型（FR-3、FR-4、FR-5）。

Course(name, description, dept_code, course_code unique, code_suspended, teacher → User)、
Enrollment(student → User, course → Course, joined_at)（docs/module-list.md、uml/puml/class.puml）。
"""
from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import models
from django.utils import timezone

from courses.codes import generate_course_code


class Course(models.Model):
    # 課程名稱（FR-3.2）
    name = models.CharField(max_length=150)
    # 課程說明，可不填（FR-3.2）
    description = models.TextField(blank=True)
    # 系所代碼；格式（2 個大寫字母）由表單檢查（FR-3.3）
    dept_code = models.CharField(max_length=2)
    # 課碼 = 系所代碼 + 7 位數字，不得重複（FR-3.5）
    course_code = models.CharField(max_length=9, unique=True)
    # 課碼是否暫停使用（FR-3.8）
    code_suspended = models.BooleanField(default=False)
    # 建立課程的教師（FR-3.6）；系統無刪除帳號功能，PROTECT 防止誤刪資料
    teacher = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)

    @classmethod
    def generate_code(cls, dept_code):
        """產生不重複的課碼：系所代碼 + 7 位隨機數字（FR-3.4、FR-3.5、SDS 4.2.2）。"""
        return generate_course_code(
            dept_code,
            is_taken=lambda c: cls.objects.filter(course_code=c).exists(),
        )

    # 「課程成員」的定義集中在這裡，common/permissions.py 與繳交狀況總表使用這些方法，
    # 不各自查詢 Enrollment（SDS 4.2.1）
    def is_taught_by(self, user):
        """是否為該課程的教師；每門課程只有一位教師，即建立者（FR-3.6）。"""
        return self.teacher_id == user.pk

    def has_member(self, user):
        """是否為課程成員：該課程的教師，或已加入的學生（SDS 4.6.3）。"""
        return self.is_taught_by(user) or self.enrollment_set.filter(student=user).exists()

    def current_students(self):
        """目前修課學生（SDS 4.2.1、DD-3）。"""
        User = get_user_model()
        return User.objects.filter(enrollment__course=self)


# 退出課程只刪除這一筆（FR-4.6、FR-4.8）
class Enrollment(models.Model):
    # 系統無刪除帳號功能，PROTECT 防止誤刪資料
    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    # 組合關係：刪除課程時一併刪除（class.puml）
    course = models.ForeignKey(Course, on_delete=models.CASCADE)
    joined_at = models.DateTimeField(default=timezone.now)

    class Meta:
        # 同一學生在同一課程最多一筆（SDS 4.2.1）
        constraints = [
            models.UniqueConstraint(fields=["student", "course"], name="unique_enrollment"),
        ]
