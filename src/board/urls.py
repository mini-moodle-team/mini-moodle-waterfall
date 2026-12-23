"""board 的網址（FR-7），依 architecture.md 3.1 節。

掛在 /courses/<course_id>/board/ 之下（config/urls.py）；子網址依實作決定（STS 4.4.9）。
"""
from django.urls import path

from . import views

app_name = "board"

urlpatterns = [
    path("", views.board_page, name="board_page"),
    path("post/", views.post_message, name="post_message"),
    path("<int:message_id>/edit/", views.edit_message, name="edit_message"),
    path("<int:message_id>/delete/", views.delete_message, name="delete_message"),
]
