"""announcements 的表單（FR-6），見 docs/module-list.md 與 docs/SDS.md 4.3。"""
from django import forms

from .models import Announcement


class AnnouncementForm(forms.ModelForm):
    """發布與編輯公告共用表單（FR-6.1、FR-6.2、EIR-7.2）。"""

    class Meta:
        model = Announcement
        fields = ["title", "body"]
        labels = {
            "title": "標題",
            "body": "內容",
        }

    def full_clean(self):
        """驗證失敗的欄位加上 field-error class。"""
        super().full_clean()
        for field_name in self.errors:
            if field_name in self.fields:
                widget = self.fields[field_name].widget
                existing = widget.attrs.get("class", "").split()
                if "field-error" not in existing:
                    existing.append("field-error")
                    widget.attrs["class"] = " ".join(existing)

    def save_for(self, course):
        """建立屬於已授權課程的新公告（FR-6.1、architecture.md 第 2 節）。"""
        announcement = self.save(commit=False)
        announcement.course = course
        announcement.save()
        return announcement
