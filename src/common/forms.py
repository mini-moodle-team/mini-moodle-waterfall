"""共用的表單 mixin。

不可匯入任何 app：各 app 的 forms.py 會匯入這裡，避免循環匯入。
"""


class FieldErrorMixin:
    """驗證失敗的欄位加上 field-error class，以紅色邊框標示（EIR-1.3、EIR-4.2）。

    須放在 forms.Form／forms.ModelForm 之前繼承。保留 widget 原有的 class，不重複加入。
    """

    def full_clean(self):
        super().full_clean()
        for field_name in self.errors:
            if field_name in self.fields:
                widget = self.fields[field_name].widget
                existing = widget.attrs.get("class", "").split()
                if "field-error" not in existing:
                    existing.append("field-error")
                    widget.attrs["class"] = " ".join(existing)
