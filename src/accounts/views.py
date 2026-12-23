"""accounts 的 view（FR-1、FR-2），見 docs/module-list.md 與 docs/SDS.md 4.1.3。

只使用函式寫法的 view（architecture.md 第 1 章）。所有頁面預設需要登入，
只有註冊頁與登入頁以 @login_not_required 排除（FR-2.5）。
"""
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_not_required
from django.shortcuts import redirect, render

from accounts.forms import LoginForm, RegisterForm
from accounts.models import User


@login_not_required  # FR-2.5
def register(request):  # FR-1.1～FR-1.8、EIR-1.1～EIR-1.5
    """註冊頁：建立帳號後導向登入頁。"""
    form = RegisterForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        # create_user 只儲存密碼雜湊（DD-6）
        User.objects.create_user(
            account=form.cleaned_data["account"],
            password=form.cleaned_data["password"],
            name=form.cleaned_data["name"],
            role=form.cleaned_data["role"],
        )
        return redirect("accounts:login")
    return render(request, "accounts/register.html", {"form": form})


@login_not_required  # FR-2.5
def login_view(request):  # FR-2.1～FR-2.3、EIR-2.1、EIR-2.2、EIR-2.4、NFR-SEC-03
    """登入頁：成功一律導向課程列表（SDS 4.1.3），失敗只顯示同一句訊息。"""
    form = LoginForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        # 帳號不存在或密碼錯誤時，authenticate 都回傳 None，不區分原因（NFR-SEC-03）
        user = authenticate(
            request,
            account=form.cleaned_data["account"],
            password=form.cleaned_data["password"],
        )
        if user is not None:
            login(request, user)
            return redirect("courses:course_list")
        form.add_error(None, "帳號或密碼錯誤")  # None：不屬於任何欄位（EIR-2.2）
    return render(request, "accounts/login.html", {"form": form})


def logout_view(request):  # FR-2.4、EIR-15.2
    """登出（只接受 POST）：以 GET 開啟時不登出，導回帳號資訊頁。"""
    if request.method != "POST":
        return redirect("accounts:account")
    logout(request)
    return redirect("accounts:login")


def account_page(request):  # EIR-2.3、FR-1.3、EIR-1.4
    """帳號資訊頁：只顯示本人的資料與登出按鈕，不處理任何修改。"""
    return render(request, "accounts/account.html")
