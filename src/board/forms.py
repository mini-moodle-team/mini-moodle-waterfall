"""board 的表單（FR-7），見 docs/module-list.md。"""
from django import forms

from .models import Message


class MessageForm(forms.ModelForm):
    """發表與編輯留言共用；只接受內容，課程與作者由 view 指定（SDS 4.4.2）。"""

    class Meta:
        model = Message
        fields = ["body"]
        labels = {"body": "留言內容"}
