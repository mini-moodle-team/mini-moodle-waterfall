"""announcements 的表單（FR-6），見 docs/module-list.md 與 docs/SDS.md 4.3。"""
from django import forms

from common.forms import FieldErrorMixin

from .models import Announcement


class AnnouncementForm(FieldErrorMixin, forms.ModelForm):
    """發布與編輯公告共用表單（FR-6.1、FR-6.2、EIR-7.2）。"""

    class Meta:
        model = Announcement
        fields = ["title", "body"]
        labels = {
            "title": "標題",
            "body": "內容",
        }

    def save_for(self, course):
        """建立屬於已授權課程的新公告（FR-6.1、architecture.md 第 2 節）。"""
        announcement = self.save(commit=False)
        announcement.course = course
        announcement.save()
        return announcement
