"""Shared fixtures matching STS 4.0 and 4.6.4."""
from datetime import timedelta

import pytest
from django.utils import timezone

from accounts.models import Role, User
from announcements.models import Announcement
from assignments.models import Assignment, Submission
from board.models import Message
from courses.models import Course, Enrollment

PASSWORD = "abcd1234"


@pytest.fixture
def t1(db):
    return User.objects.create_user(
        account="t1", password=PASSWORD, name="Teacher 1", role=Role.TEACHER
    )


@pytest.fixture
def t2(db):
    return User.objects.create_user(
        account="t2", password=PASSWORD, name="Teacher 2", role=Role.TEACHER
    )


@pytest.fixture
def s1(db):
    return User.objects.create_user(
        account="s1", password=PASSWORD, name="Student 1", role=Role.STUDENT
    )


@pytest.fixture
def s2(db):
    return User.objects.create_user(
        account="s2", password=PASSWORD, name="Student 2", role=Role.STUDENT
    )


@pytest.fixture
def s3(db):
    return User.objects.create_user(
        account="s3", password=PASSWORD, name="Student 3", role=Role.STUDENT
    )


@pytest.fixture
def s4(db):
    # C2 needs a student submitter, and s2 must stay in no course.
    return User.objects.create_user(
        account="s4", password=PASSWORD, name="Student 4", role=Role.STUDENT
    )


@pytest.fixture
def c1(t1, s1, s3):
    course = Course.objects.create(
        name="Course 1",
        dept_code="CS",
        course_code="CS0000001",
        teacher=t1,
    )
    Enrollment.objects.create(student=s1, course=course)
    Enrollment.objects.create(student=s3, course=course)
    return course


@pytest.fixture
def c2(t2, s4):
    course = Course.objects.create(
        name="Course 2",
        dept_code="CS",
        course_code="CS0000002",
        teacher=t2,
    )
    Enrollment.objects.create(student=s4, course=course)
    return course


@pytest.fixture
def m1(c1, s1):
    return Message.objects.create(course=c1, author=s1, body="Message 1")


@pytest.fixture
def m3(c1, s3):
    return Message.objects.create(course=c1, author=s3, body="Message 3")


@pytest.fixture
def c1_announcement(c1):
    return Announcement.objects.create(
        course=c1, title="C1 Announcement", body="C1 announcement body"
    )


@pytest.fixture
def c1_assignment(c1):
    return Assignment.objects.create(
        course=c1,
        title="C1 Assignment 1",
        due_at=timezone.now() + timedelta(days=7),
        max_score=100,
    )


@pytest.fixture
def c1_assignment2(c1):
    return Assignment.objects.create(
        course=c1,
        title="C1 Assignment 2",
        due_at=timezone.now() + timedelta(days=14),
        max_score=100,
    )


@pytest.fixture
def c1_submission2(c1_assignment2, s1):
    return Submission.objects.create(
        assignment=c1_assignment2,
        student=s1,
        original_name="hw2.pdf",
        stored_name="sub_c1_hw2.pdf",
    )


@pytest.fixture
def c2_announcement(c2):
    return Announcement.objects.create(
        course=c2, title="C2 Announcement", body="C2 announcement body"
    )


@pytest.fixture
def c2_message(c2, s4):
    return Message.objects.create(course=c2, author=s4, body="C2 message")


@pytest.fixture
def c2_s1_message(c2, s1):
    # needed for TC-COM-10; s1 stays unenrolled in c2 so is_member(s1, c2) stays False
    return Message.objects.create(course=c2, author=s1, body="S1 message in C2")


@pytest.fixture
def c2_assignment(c2):
    return Assignment.objects.create(
        course=c2,
        title="C2 Assignment",
        due_at=timezone.now() + timedelta(days=7),
        max_score=100,
    )


@pytest.fixture
def c1_submission(c1_assignment, s1):
    return Submission.objects.create(
        assignment=c1_assignment,
        student=s1,
        original_name="hw1.pdf",
        stored_name="sub_c1_hw1.pdf",
    )


@pytest.fixture
def c2_submission(c2_assignment, s4):
    return Submission.objects.create(
        assignment=c2_assignment,
        student=s4,
        original_name="hw.pdf",
        stored_name="sub_c2_hw.pdf",
    )