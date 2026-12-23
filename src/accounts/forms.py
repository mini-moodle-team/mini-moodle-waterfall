"""accounts 的表單（FR-1、FR-2），見 docs/module-list.md 與 docs/SDS.md 4.1。"""
from django import forms

from accounts.models import Role, User
from common import validate_password_rule


class RegisterForm(forms.ModelForm):
    """註冊表單（FR-1.1～FR-1.7、EIR-1.1～EIR-1.3、NFR-SEC-01）。

    帳號是否重複由 ModelForm 依 User.account 的 unique 檢查。
    """

    # strip=False：密碼的前後空白也是密碼的一部分，不自動移除
    password = forms.CharField(
        label="密碼", strip=False, widget=forms.PasswordInput,
        validators=[validate_password_rule])
    password_confirm = forms.CharField(
        label="確認密碼", strip=False, widget=forms.PasswordInput)
    # 自行定義欄位：ModelForm 預設會多一個空白選項，但身分只能有兩個選項（EIR-1.1）
    role = forms.ChoiceField(
        label="身分", choices=Role.choices, widget=forms.RadioSelect)

    field_order = ["account", "password", "password_confirm", "name", "role"]

    class Meta:
        model = User
        fields = ["account", "name", "role"]
        labels = {"account": "帳號", "name": "姓名"}
        error_messages = {"account": {"unique": "此帳號已被註冊"}}  # FR-1.6

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")
        # 任一欄位空白或不符合規則時已有自己的錯誤，不再比較（FR-1.5）
        if password and password_confirm and password != password_confirm:
            self.add_error("password_confirm", "兩次密碼不一致")
        return cleaned_data

    def full_clean(self):
        """驗證失敗的欄位加上 field-error class，以紅色邊框標示（EIR-1.3）。"""
        super().full_clean()
        for field_name in self.errors:
            if field_name in self.fields:
                self.fields[field_name].widget.attrs["class"] = "field-error"


class LoginForm(forms.Form):
    """登入表單（FR-2.1、EIR-2.1）。

    欄位不設為必填：空白也視為登入失敗，由 login_view 顯示同一句訊息，
    不個別標示欄位（EIR-2.2）。
    """

    account = forms.CharField(label="帳號", required=False)
    password = forms.CharField(
        label="密碼", required=False, strip=False, widget=forms.PasswordInput)
