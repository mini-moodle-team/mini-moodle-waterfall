"""accounts 的資料模型（FR-1、FR-2）。

User(account unique, password_hash, name, role)、Role {TEACHER, STUDENT}（docs/module-list.md、
uml/puml/class.puml）。密碼雜湊使用 Django 的 password 欄位（DD-6）。
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager
from django.db import models


# 身分選項僅有「教師」與「學生」（EIR-1.1）
class Role(models.TextChoices):
    TEACHER = "TEACHER", "教師"
    STUDENT = "STUDENT", "學生"


# create_user 的參數依 SDS 附錄的測試共用設定（create_user(account=, password=, name=, role=)）
class UserManager(BaseUserManager):
    def create_user(self, account, password, name, role):
        user = self.model(account=account, name=name, role=role)
        user.set_password(password)  # 只儲存雜湊（DD-6）
        user.save(using=self._db)
        return user


class User(AbstractBaseUser):
    # 學號或教職員編號；資料庫限制不得重複（FR-1.6、SDS 4.1.6）
    # SRS 未規定長度；CharField 必須指定 max_length，沿用 Django 內建帳號欄位的 150
    account = models.CharField(max_length=150, unique=True)
    name = models.CharField(max_length=150)
    # 註冊時選擇，之後不能更改（FR-1.3）
    role = models.CharField(max_length=10, choices=Role.choices)

    objects = UserManager()

    USERNAME_FIELD = "account"
