"""announcements 的網址（FR-6），依 architecture.md 3.1 節。

掛在 /courses/<course_id>/announcements/ 之下（config/urls.py）；
子網址依實作決定（STS 4.3.9）。
"""
from django.urls import path

from . import views

app_name = "announcements"

urlpatterns = [
    path("new/", views.create_announcement, name="create_announcement"),
    path("<int:announcement_id>/edit/", views.edit_announcement, name="edit_announcement"),
    path("<int:announcement_id>/delete/", views.delete_announcement, name="delete_announcement"),
]
