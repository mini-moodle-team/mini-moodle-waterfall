"""assignments 的表單（FR-8），見 docs/module-list.md 與 docs/SDS.md 4.5。"""
from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Max
from django.utils import timezone

from common import validate_pdf

from .models import Assignment, Submission

DUE_AT_INPUT_FORMATS = [
    "%Y-%m-%dT%H:%M",
    "%Y-%m-%d %H:%M",
    "%Y-%m-%dT%H:%M:%S",
    "%Y-%m-%d %H:%M:%S",
]


def _mark_error_fields(form):
    """驗證失敗的欄位加上 field-error class。"""
    for field_name in form.errors:
        if field_name in form.fields:
            widget = form.fields[field_name].widget
            existing = widget.attrs.get("class", "").split()
            if "field-error" not in existing:
                existing.append("field-error")
                widget.attrs["class"] = " ".join(existing)


class AssignmentForm(forms.ModelForm):
    """建立與編輯作業表單（FR-8.1、FR-8.2、FR-8.12、FR-8.13、DD-4、DD-10）。"""

    due_at = forms.DateTimeField(
        label="截止時間",
        input_formats=DUE_AT_INPUT_FORMATS,
        widget=forms.DateTimeInput(
            attrs={"type": "datetime-local"},
            format="%Y-%m-%dT%H:%M",
        ),
    )
    attachment = forms.FileField(
        required=False,
        label="附件",
        help_text="只接受單一 PDF 檔案，上限 10 MB",
        widget=forms.ClearableFileInput(attrs={"accept": ".pdf"}),
    )

    class Meta:
        model = Assignment
        fields = ["title", "description", "due_at", "max_score"]
        labels = {
            "title": "標題",
            "description": "說明",
            "max_score": "滿分",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # 編輯時將既有的截止時間轉為台灣時間格式化，讓瀏覽器 datetime-local 正確顯示
        if self.instance and self.instance.pk and self.instance.due_at:
            local_due = timezone.localtime(self.instance.due_at)
            self.initial["due_at"] = local_due.strftime("%Y-%m-%dT%H:%M")

    def clean_attachment(self):
        """有上傳附件時以 common.validate_pdf 檢查；未上傳則不檢查（DD-4）。"""
        uploaded = self.cleaned_data.get("attachment")
        if uploaded is not None:
            validate_pdf(uploaded)
        return uploaded

    def clean_max_score(self):
        """編輯作業時，滿分不得低於該作業已給的最高分（DD-10、FR-8.2、FR-8.9）。"""
        max_score = self.cleaned_data.get("max_score")
        if max_score is not None and self.instance and self.instance.pk:
            highest = (
                Submission.objects.filter(
                    assignment=self.instance,
                    score__isnull=False,
                ).aggregate(highest=Max("score"))["highest"]
            )
            if highest is not None and max_score < highest:
                raise ValidationError(f"滿分不得低於已給的最高分（{highest}）")
        return max_score

    def full_clean(self):
        super().full_clean()
        _mark_error_fields(self)


class SubmissionForm(forms.Form):
    """學生繳交作業表單（FR-8.4、FR-8.12、FR-8.13、EIR-9.4、EIR-10.1）。"""

    file = forms.FileField(
        label="作業檔案",
        help_text="只接受單一 PDF 檔案，上限 10 MB",
        widget=forms.ClearableFileInput(attrs={"accept": ".pdf"}),
    )

    def clean_file(self):
        uploaded = self.cleaned_data.get("file")
        if uploaded is not None:
            validate_pdf(uploaded)
        return uploaded

    def full_clean(self):
        super().full_clean()
        _mark_error_fields(self)


class GradeForm(forms.Form):
    """教師批改表單（FR-8.8、FR-8.9、FR-8.14、EIR-11.2、EIR-11.3）。"""

    score = forms.IntegerField(label="分數")
    comment = forms.CharField(
        required=False,
        label="評語",
        widget=forms.Textarea(attrs={"rows": 2}),
    )

    def __init__(self, *args, submission, **kwargs):
        self.submission = submission
        if "initial" not in kwargs and not args:
            kwargs["initial"] = {
                "score": submission.score,
                "comment": submission.comment,
            }
        super().__init__(*args, **kwargs)

    def clean(self):
        cleaned_data = super().clean()
        if "score" not in cleaned_data:
            return cleaned_data
        score = cleaned_data["score"]
        comment = cleaned_data.get("comment", "")
        try:
            self.submission.record_grade(score, comment)
        except ValidationError as exc:
            self.add_error("score", exc)
        return cleaned_data

    def full_clean(self):
        super().full_clean()
        _mark_error_fields(self)
