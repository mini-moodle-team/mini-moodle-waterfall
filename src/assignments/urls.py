"""assignments 的網址（FR-8），依 architecture.md 3.1 節。

掛在 /courses/<course_id>/assignments/ 之下（config/urls.py）；
子網址依實作決定（STS 4.5.9）。
"""
from django.urls import path

from . import views

app_name = "assignments"

urlpatterns = [
    path("", views.assignment_list, name="assignment_list"),
    path("new/", views.create_assignment, name="create_assignment"),
    path("<int:assignment_id>/", views.assignment_detail, name="assignment_detail"),
    path("<int:assignment_id>/edit/", views.edit_assignment, name="edit_assignment"),
    path("<int:assignment_id>/delete/", views.delete_assignment, name="delete_assignment"),
    path(
        "<int:assignment_id>/attachment/",
        views.download_attachment,
        name="download_attachment",
    ),
    path("<int:assignment_id>/submit/", views.submit, name="submit"),
    path(
        "<int:assignment_id>/submissions/",
        views.status_table,
        name="status_table",
    ),
    path(
        "<int:assignment_id>/submissions/<int:submission_id>/download/",
        views.download_submission,
        name="download_submission",
    ),
    path(
        "<int:assignment_id>/submissions/<int:submission_id>/grade/",
        views.grade,
        name="grade",
    ),
    path(
        "<int:assignment_id>/publish/",
        views.publish_grades,
        name="publish_grades",
    ),
]
