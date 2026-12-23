"""courses 的網址（FR-3、FR-4、FR-5），依 architecture.md 3.1 節。"""
from django.urls import path

from courses import views

app_name = "courses"

urlpatterns = [
    path("", views.course_list, name="course_list"),
    path("courses/new/", views.create_course, name="create_course"),
    path("courses/manage/", views.manage_courses, name="manage_courses"),
    path("courses/manage/join/", views.join_course, name="join_course"),
    path("courses/<int:course_id>/", views.course_page, name="course_page"),
    path("courses/<int:course_id>/settings/", views.course_settings, name="course_settings"),
    path("courses/<int:course_id>/withdraw/", views.withdraw, name="withdraw"),
    path("courses/<int:course_id>/members/", views.member_list, name="member_list"),
    path("courses/<int:course_id>/members/add/", views.add_student, name="add_student"),
]
