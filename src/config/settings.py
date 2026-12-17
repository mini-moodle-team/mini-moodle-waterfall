"""Mini Moodle 專案設定。"""
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

# 以下三項沿用 django-admin startproject 產生的預設值（開發用）
SECRET_KEY = "django-insecure-mini-moodle-dev-only"
DEBUG = True
ALLOWED_HOSTS = []

INSTALLED_APPS = [
    # 不使用 Django admin：本系統沒有系統管理員角色（architecture.md 第 1 章）
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "accounts",
    "courses",
    "announcements",
    "board",
    "assignments",
    "common",
]

MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    # FR-2.5：所有頁面預設需要登入；註冊頁、登入頁的 view 以 @login_not_required 排除（SDS 2.1）
    "django.contrib.auth.middleware.LoginRequiredMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        # 共用版面與確認對話框（SDS 2.2）
        "DIRS": [BASE_DIR / "templates"],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"

# EIR-14.1：SQLite
DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": BASE_DIR / "db.sqlite3",
    }
}

# 自訂使用者：以 account（學號或教職員編號）登入（architecture.md 第 4 章、SDS 4.1）
AUTH_USER_MODEL = "accounts.User"

# DD-5：只使用 NFR-SEC-01 的規則（common.validate_password_rule），關閉 Django 預設的密碼規則
AUTH_PASSWORD_VALIDATORS = []

# FR-2.5：未登入時導向登入頁
LOGIN_URL = "/login/"

# DD-6：登入狀態沿用 Django 預設（兩週後逾期），不另外設定 SESSION_COOKIE_AGE

# EIR-12.4、NFR-COM-02：繁體中文；DD-7：台灣時間
LANGUAGE_CODE = "zh-hant"
TIME_ZONE = "Asia/Taipei"
USE_I18N = True
USE_TZ = True

STATIC_URL = "static/"
STATICFILES_DIRS = [BASE_DIR / "static"]

# EIR-14.2：上傳的檔案存放於 src/uploads/（不放進 Git）。
# 不設定 MEDIA_URL：檔案不直接公開，一律透過 view 檢查權限後才傳送（architecture.md 第 6 章）
MEDIA_ROOT = BASE_DIR / "uploads"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"
