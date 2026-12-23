"""courses 的表單（FR-3、FR-4、FR-5），見 docs/module-list.md 與 docs/SDS.md 4.2.3。"""
import re

from django import forms
from django.contrib.auth import get_user_model

from accounts.models import Role
from courses.models import Course, Enrollment

DEPT_CODE_PATTERN = re.compile(r"^[A-Z]{2}$")


class _FieldErrorClassMixin:
    """驗證失敗的欄位加上 field-error class（EIR-4.2）。"""

    def full_clean(self):
        super().full_clean()
        for field_name in self.errors:
            if field_name in self.fields:
                widget = self.fields[field_name].widget
                existing = widget.attrs.get("class", "").split()
                if "field-error" not in existing:
                    existing.append("field-error")
                    widget.attrs["class"] = " ".join(existing)


class CourseCreateForm(_FieldErrorClassMixin, forms.ModelForm):
    """建立課程表單（FR-3.2、FR-3.3、EIR-4.1、EIR-4.2）。"""

    # 不在此處加 max_length=2，讓所有不符格式（含超過 2 字元）統一由 clean_dept_code 驗證
    dept_code = forms.CharField(label="系所代碼")

    class Meta:
        model = Course
        fields = ["name", "description", "dept_code"]
        labels = {
            "name": "課程名稱",
            "description": "課程說明",
            "dept_code": "系所代碼",
        }

    def clean_dept_code(self):
        dept_code = self.cleaned_data["dept_code"]
        if not DEPT_CODE_PATTERN.fullmatch(dept_code):
            raise forms.ValidationError("系所代碼須為 2 個大寫英文字母")
        return dept_code


class CourseSettingsForm(_FieldErrorClassMixin, forms.ModelForm):
    """課程設定表單：只開放名稱與說明，不可修改系所代碼與課碼（FR-3.7、SDS 4.2.3）。"""

    class Meta:
        model = Course
        fields = ["name", "description"]
        labels = {
            "name": "課程名稱",
            "description": "課程說明",
        }


class JoinForm(_FieldErrorClassMixin, forms.Form):
    """學生以課碼加入課程表單（FR-4.3～FR-4.5、EIR-3.5、SDS 4.2.2）。"""

    course_code = forms.CharField(label="課碼")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        self.course = None

    def clean_course_code(self):
        code = self.cleaned_data["course_code"].strip()
        # 檢查順序依 SDS 4.2.2：不存在 → 已加入 → 已暫停
        course = Course.objects.filter(course_code=code).first()
        if course is None:
            raise forms.ValidationError("查無此課程")
        if self.user is not None and Enrollment.objects.filter(
            student=self.user, course=course
        ).exists():
            raise forms.ValidationError("你已在此課程中")
        if course.code_suspended:
            raise forms.ValidationError("此課碼目前無法使用")
        self.course = course
        return code


class AddStudentForm(_FieldErrorClassMixin, forms.Form):
    """教師手動新增學生表單（FR-5.3～FR-5.5、EIR-6.3、SDS 4.2.2）。"""

    account = forms.CharField(label="學生帳號")

    def __init__(self, *args, course=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.course = course
        self.student = None

    def clean_account(self):
        account = self.cleaned_data["account"].strip()
        User = get_user_model()
        # 檢查順序依 SDS 4.2.2：帳號存在 → 為學生 → 尚未在課程中
        student = User.objects.filter(account=account).first()
        if student is None:
            raise forms.ValidationError("查無此帳號")
        if student.role != Role.STUDENT:
            raise forms.ValidationError("此帳號不是學生帳號")
        if self.course is not None and Enrollment.objects.filter(
            student=student, course=self.course
        ).exists():
            raise forms.ValidationError("此學生已在課程中")
        self.student = student
        return account
