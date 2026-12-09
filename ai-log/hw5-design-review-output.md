Mini Moodle 設計審查

我依據附件的 SRS、架構文件與 UML 審查。整體設計簡潔，主要風險是業務規則沒有明確的歸屬位置，容易散落在 view、template 和 decorator。建議優先處理 #1～#4。

目前沒有程式碼，所以下列介面是建議設計，pytest 測試尚未執行過。LSP 方面沒有發現實質問題，因為類別圖沒有繼承階層，我沒有硬湊。

總覽
#	Element	Principle	Severity	一句話摘要
1	Submission.score/comment、Assignment.gradesPublished	Information hiding、SOLID-I	High	成績可見性要靠每個呼叫端自己記得檢查
2	「網址中的資料屬於該課程」檢查	Information hiding、SOLID-O	High	沒有檢查 Submission 屬於網址中的 Assignment
3	assignments/views.py 的檔案生命週期	Cohesion、SOLID-S	High	覆蓋與刪除檔案缺少單一負責者與交易順序
4	留言的編輯、刪除權限	Cohesion、SOLID-O	High	「作者或教師」無法用現有檢查清單清楚表達
5	common/permissions.py	Coupling、SOLID-S/O	High	共用模組反向依賴所有功能模組
6	「課程成員」概念、繳交狀況總表	Coupling、Cohesion	Medium	教師與 Enrollment 的合併規則沒有擁有者
7	以課碼加入、教師手動加入	Cohesion、SOLID-S	Medium	兩條路徑各自建立 Enrollment
8	storedName／originalName、uploads/	Information hiding、SOLID-D	Medium	儲存細節暴露在兩個 model 與 view
9	Submission.score 的範圍規則	Information hiding、Cohesion	Medium	分數限制若只在 Form，其他寫入路徑可繞過
10	拒絕存取與 404 的導向（DD-9）	SOLID-S/D、Coupling	Medium	權限判斷與導向綁在一起，且不涵蓋所有 404
11	Course.courseCode 產生與課程編輯	SOLID-D、Information hiding	Medium	重複課碼難以測試，系統欄位需防止被編輯
12	AnnouncementForm.save_for(course_id)	SOLID-S、Coupling	Low	Form 同時負責驗證與寫入
測試共用設定

測試使用 pytest 與 pytest-django（開發相依套件），在 src/ 下執行。欄位名稱沿用類別圖；外鍵假設為 Course.teacher、Enrollment.course/student、Submission.assignment/student、Message.course/author。

python
# src/conftest.py
from datetime import timedelta
import pytest
from django.utils import timezone

@pytest.fixture
def make_user(db):
    from accounts.models import User, Role
    def make(account, role=Role.STUDENT):
        return User.objects.create_user(
            account=account, password="abc12345", name=account, role=role)
    return make

@pytest.fixture
def teacher(make_user):
    from accounts.models import Role
    return make_user("T001", Role.TEACHER)

@pytest.fixture
def student(make_user):
    return make_user("S001")

@pytest.fixture
def course(teacher):
    from courses.models import Course
    return Course.objects.create(
        teacher=teacher, name="SE", description="d",
        deptCode="CS", courseCode="CS1234567")

@pytest.fixture
def make_assignment(course):
    from assignments.models import Assignment
    def make(title="HW1"):
        return Assignment.objects.create(
            course=course, title=title, description="d",
            dueAt=timezone.now() + timedelta(days=1), maxScore=100)
    return make
python
# src/common/testing.py
from common.files import StoredFile

class FakeFileStore:
    def __init__(self):
        self.files, self._n = {}, 0

    def save(self, upload, original_name):
        self._n += 1
        key = f"f{self._n}"
        self.files[key] = upload.read()
        return StoredFile(key, original_name)

    def delete(self, stored_name):
        self.files.pop(stored_name, None)
1. 成績可見性沒有被封裝
Element：Submission.score、Submission.comment、Assignment.gradesPublished
Principle：Information hiding、SOLID-I
Why it matters：FR-8.10 與 EIR-10.3 要求發布前學生看不到分數和評語。類別圖讓學生頁與教師頁拿到同一個完整的 Submission，每個 template 都要自己判斷 gradesPublished。任何新增或修改的頁面漏掉判斷，就會外洩成績。
Concrete change：學生端 view 只把受限的唯讀物件傳給 template。
python
# assignments/visibility.py
@dataclass(frozen=True)
class StudentSubmissionView:
    originalName: str
    submittedAt: datetime
    isLate: bool
    published: bool
    score: Decimal | None
    comment: str | None

def student_view(submission: Submission) -> StudentSubmissionView:
    published = submission.assignment.gradesPublished
    return StudentSubmissionView(
        submission.originalName, submission.submittedAt, submission.isLate,
        published,
        submission.score if published else None,
        submission.comment if published else None)
Unit test：
python
import pytest
from django.utils import timezone
from assignments.models import Assignment, Submission
from assignments.visibility import student_view

@pytest.mark.parametrize("published,score,comment",
                         [(False, None, None), (True, 85, "good")])
def test_student_sees_grade_only_after_publish(published, score, comment):
    now = timezone.now()
    a = Assignment(dueAt=now, maxScore=100, gradesPublished=published)
    s = Submission(assignment=a, originalName="a.pdf", submittedAt=now,
                   score=85, comment="good")
    view = student_view(s)
    assert (view.score, view.comment) == (score, comment)
Severity：High
2. 資源歸屬檢查缺少 Assignment → Submission 這一層
Element：architecture.md 第 5 章最後一列；網址 /courses/<id>/assignments/<id>/submissions/...
Principle：Information hiding、SOLID-O
Why it matters：設計只要求公告、留言、作業、繳交「屬於網址中的課程」。同一課程內，作業 B 的繳交可以搭配作業 A 的網址通過檢查。若 view 用網址中的 A 驗證滿分或判斷遲交，就會套用錯誤的規則。另外，一個通用檢查需要知道每種資源如何連到課程，每增加一種資源就要改它。這項改動與第 1 章「權限檢查集中在一個檔案」有衝突；取捨是 decorator 仍集中檢查成員資格，資源的關聯路徑交給各 app。
Concrete change：各 app 提供限定範圍的查詢函式，view 不直接用主鍵查詢。
python
# assignments/queries.py
def get_submission(course: Course, assignment_id: int,
                   submission_id: int) -> Submission:
    found = Submission.objects.select_related("assignment").filter(
        pk=submission_id,
        assignment_id=assignment_id,
        assignment__course=course,
    ).first()
    if found is None:
        raise AccessDenied(course_id=course.pk)  # 定義見 #10
    return found
Unit test：
python
import pytest
from django.utils import timezone
from assignments.models import Submission
from assignments.queries import get_submission
from common.access import AccessDenied

def test_submission_must_belong_to_url_assignment(
        course, student, make_assignment):
    a, b = make_assignment("A"), make_assignment("B")
    s = Submission.objects.create(
        assignment=b, student=student, originalName="x.pdf",
        storedName="x", submittedAt=timezone.now())
    with pytest.raises(AccessDenied):
        get_submission(course, a.pk, s.pk)
Severity：High
3. 檔案生命週期散落在 view
Element：assignments/views.py 的重新繳交與刪除作業流程（architecture.md 第 6 章）
Principle：Cohesion、SOLID-S
Why it matters：FR-8.6 與 FR-8.15 同時涉及資料庫和檔案。若刪檔後資料庫交易 rollback，紀錄會指向不存在的檔案；若寫入資料庫失敗，新檔會變成孤兒。若 view 以「刪除舊紀錄再新增」實作覆蓋，還會違反 DD-1 的保留分數。submittedAt 若用 auto_now_add，重新繳交也不會更新時間。新增 service 層會多一個檔案，與「各資料夾檔案相同」略有衝突，但換得交易順序只寫一次。
Concrete change：集中到 assignments/services.py，並注入儲存物件與時間。
python
def submit(assignment: Assignment, student: User, upload: BinaryIO,
           original_name: str, *, store: FileStore,
           now: datetime) -> Submission:
    new = store.save(upload, original_name)
    try:
        with transaction.atomic():
            sub = (Submission.objects.filter(
                       assignment=assignment, student=student).first()
                   or Submission(assignment=assignment, student=student))
            old = sub.storedName
            sub.storedName = new.storedName
            sub.originalName = new.originalName
            sub.submittedAt = now
            sub.save()
            if old:
                transaction.on_commit(partial(store.delete, old))
    except Exception:
        store.delete(new.storedName)
        raise
    return sub

def delete_assignment(assignment: Assignment, *, store: FileStore) -> None:
    with transaction.atomic():
        names = list(assignment.submission_set.values_list(
            "storedName", flat=True))
        if assignment.attachmentStoredName:
            names.append(assignment.attachmentStoredName)
        assignment.delete()
        for name in names:
            transaction.on_commit(partial(store.delete, name))

並在 Submission 加上 UniqueConstraint(fields=["assignment", "student"], name="uniq_submission")。

Unit test：
python
from io import BytesIO
from django.utils import timezone
from assignments.models import Submission
from assignments.services import submit
from common.testing import FakeFileStore

def test_resubmit_replaces_file_and_keeps_grade(
        student, make_assignment, django_capture_on_commit_callbacks):
    a, store = make_assignment(), FakeFileStore()
    with django_capture_on_commit_callbacks(execute=True):
        first = submit(a, student, BytesIO(b"1"), "1.pdf",
                       store=store, now=timezone.now())
    Submission.objects.filter(pk=first.pk).update(score=80, comment="ok")
    later = timezone.now()
    with django_capture_on_commit_callbacks(execute=True):
        second = submit(a, student, BytesIO(b"2"), "2.pdf",
                        store=store, now=later)
    second.refresh_from_db()
    assert second.pk == first.pk
    assert (second.score, second.comment, second.submittedAt) == (80, "ok", later)
    assert store.files == {second.storedName: b"2"}
Severity：High
4. 留言權限是組合規則，卻沒有單一定義
Element：common/permissions.py 的「為該課程的教師」「為留言作者」；board/ 的 view 與 template
Principle：Cohesion、SOLID-O
Why it matters：刪除留言需要「作者或課程教師」（FR-7.4、FR-7.5），編輯只限作者。疊加 decorator 的語意是 AND，直接套用兩個檢查會讓學生刪不掉自己的留言。EIR-8.3 的按鈕顯示又需要同一規則，容易在 template 重寫一份。已退出的作者也必須被 FR-4.7 擋下。把規則移到 board/ 與「集中在一個檔案」衝突；若堅持集中，至少要把以下兩個具名函式放在 common/permissions.py，讓 view 與 template 共用結果。
Concrete change：
python
# board/policies.py
def can_edit_message(user: User, message: Message) -> bool:
    return (message.author_id == user.pk
            and message.course.has_member(user))

def can_delete_message(user: User, message: Message) -> bool:
    return (message.course.is_taught_by(user)
            or can_edit_message(user, message))

View 以這兩個函式授權，並把布林結果傳給 template。

Unit test：
python
from dataclasses import dataclass
import pytest
from board.policies import can_edit_message, can_delete_message

@dataclass
class FakeUser:
    pk: int

@dataclass
class FakeCourse:
    teacher_id: int
    student_ids: set
    def is_taught_by(self, u): return u.pk == self.teacher_id
    def has_member(self, u):
        return self.is_taught_by(u) or u.pk in self.student_ids

@dataclass
class FakeMessage:
    author_id: int
    course: FakeCourse

@pytest.mark.parametrize("uid,students,edit,delete", [
    (2, {2, 3}, True, True),     # 作者
    (1, {2, 3}, False, True),    # 教師
    (3, {2, 3}, False, False),   # 其他同學
    (2, {3}, False, False),      # 已退出的作者
])
def test_message_policy(uid, students, edit, delete):
    m = FakeMessage(2, FakeCourse(1, students))
    assert can_edit_message(FakeUser(uid), m) is edit
    assert can_delete_message(FakeUser(uid), m) is delete
Severity：High
5. common/permissions.py 反向依賴所有功能模組
Element：common/permissions.py
Principle：Coupling、SOLID-S、O
Why it matters：第 5 章要求它檢查角色、課程成員、留言作者，以及公告、留言、作業、繳交的歸屬，因此它必須認識幾乎所有 model；各 app 的 view 又依賴它。任一 model 的關聯改變都可能要改這個檔案，也容易產生循環 import。這直接衝突於第 1 章「權限檢查集中在一個檔案」。取捨是放棄「一個檔案」，改為固定慣例：角色規則在 accounts/permissions.py，課程規則在 courses/permissions.py，資源規則在各 app，報告時仍容易說明。
Concrete change：common/ 只保留不認識任何功能 model 的元件。
python
# courses/permissions.py
def course_member_required(view: Callable[..., HttpResponse]
                           ) -> Callable[..., HttpResponse]:
    @wraps(view)
    def wrapper(request: HttpRequest, course_id: int, **kwargs):
        course = Course.objects.filter(pk=course_id).first()
        if course is None or not course.has_member(request.user):
            raise AccessDenied()
        return view(request, course, **kwargs)
    return wrapper

def course_teacher_required(view: Callable[..., HttpResponse]
                            ) -> Callable[..., HttpResponse]:
    @course_member_required
    @wraps(view)
    def wrapper(request: HttpRequest, course: Course, **kwargs):
        if not course.is_taught_by(request.user):
            raise AccessDenied(course_id=course.pk)
        return view(request, course, **kwargs)
    return wrapper

wrapper 內層的參數是 course_id，外層 view 收到的是已載入的 Course，避免重複查詢。

Unit test：
python
import ast
from pathlib import Path

FEATURES = {"accounts", "courses", "announcements", "board", "assignments"}

def test_common_does_not_depend_on_feature_apps():
    files = list(Path("common").rglob("*.py"))
    assert files
    bad = []
    for path in files:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            elif isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            else:
                continue
            bad += [(str(path), n) for n in names
                    if n.split(".")[0] in FEATURES]
    assert bad == []
Severity：High
6. 「課程成員」沒有擁有者
Element：User–Course（教師建立）與 Enrollment 兩條關聯；FR-8.11 的繳交狀況總表
Principle：Coupling、Cohesion
Why it matters：教師不在 Enrollment 中，所以成員等於「教師加上已加入學生」。權限、成員名單、課程列表與總表若各自查詢，改成員規則就要同步修改多處。總表若從 Submission 出發，會漏掉未繳交者，並列出已退出者（違反 DD-3）。
Concrete change：
python
# courses/models.py, class Course
def is_taught_by(self, user: User) -> bool:
    return self.teacher_id == user.pk

def has_member(self, user: User) -> bool:
    return (self.is_taught_by(user)
            or self.enrollment_set.filter(student_id=user.pk).exists())

def current_students(self) -> QuerySet:
    return get_user_model().objects.filter(
        enrollment__course=self).order_by("account")

# assignments/reports.py
@dataclass(frozen=True)
class SubmissionRow:
    student: User
    submission: Submission | None

def build_submission_report(assignment: Assignment) -> list[SubmissionRow]:
    found = {s.student_id: s for s in assignment.submission_set.all()}
    return [SubmissionRow(u, found.get(u.pk))
            for u in assignment.course.current_students()]
Unit test：
python
from django.utils import timezone
from assignments.models import Submission
from assignments.reports import build_submission_report
from courses.models import Enrollment

def test_report_lists_current_students_only(
        course, make_user, make_assignment):
    a = make_assignment()
    stayed, left = make_user("S001"), make_user("S002")
    Enrollment.objects.create(course=course, student=stayed)
    Submission.objects.create(
        assignment=a, student=left, originalName="x.pdf",
        storedName="x", submittedAt=timezone.now())
    rows = build_submission_report(a)
    assert [(r.student, r.submission) for r in rows] == [(stayed, None)]
Severity：Medium
7. 兩條加入課程的路徑沒有共用規則
Element：courses/ 中的 FR-4.1～4.5（課碼加入）與 FR-5.3～5.5（手動加入）；Enrollment
Principle：Cohesion、SOLID-S
Why it matters：兩條路徑都要保證對象是學生且不重複。分別寫在兩個 view 或 form 中，容易只修到一邊。反過來，暫停課碼只應影響課碼加入，不應誤擋手動加入。新增 services.py 會偏離固定檔案結構，但比兩個 form 互相呼叫清楚。
Concrete change：
python
# courses/services.py
class EnrollmentError(Exception): pass
class CourseNotFound(EnrollmentError): pass
class CodeSuspended(EnrollmentError): pass
class NotAStudent(EnrollmentError): pass
class AlreadyEnrolled(EnrollmentError): pass

def enroll_student(course: Course, user: User) -> Enrollment:
    if user.role != Role.STUDENT:
        raise NotAStudent
    enrollment, created = Enrollment.objects.get_or_create(
        course=course, student=user)
    if not created:
        raise AlreadyEnrolled
    return enrollment

def join_by_code(student: User, code: str) -> Enrollment:
    course = Course.objects.filter(courseCode=code).first()
    if course is None:
        raise CourseNotFound
    if course.codeSuspended:
        raise CodeSuspended
    return enroll_student(course, student)

def add_by_account(course: Course, account: str) -> Enrollment:
    user = User.objects.filter(account=account).first()
    if user is None:
        raise NotAStudent
    return enroll_student(course, user)

Form 負責把例外轉成各自的中文訊息。Enrollment 需加上 (course, student) 的 UniqueConstraint。

Unit test：
python
import pytest
from courses.services import (join_by_code, add_by_account,
                              CodeSuspended, AlreadyEnrolled)

def test_suspension_blocks_code_but_not_manual_add(course, student):
    course.codeSuspended = True
    course.save()
    with pytest.raises(CodeSuspended):
        join_by_code(student, course.courseCode)
    add_by_account(course, student.account)
    with pytest.raises(AlreadyEnrolled):
        add_by_account(course, student.account)
Severity：Medium
8. 檔案儲存細節外露
Element：Assignment.attachmentOriginalName/attachmentStoredName、Submission.originalName/storedName、src/uploads/
Principle：Information hiding、SOLID-D
Why it matters：兩個 model 用不同欄位名表示同一概念，view 若自行組路徑，改儲存位置或命名方式就要改上傳、下載、覆蓋、刪除四處。附件的兩個 optional 欄位也可能只有一個有值，而且測試會被迫寫入真實的 uploads/。多一層介面會增加說明成本，因此只需薄薄包裝 Django 內建的 Storage，不需新套件。
Concrete change：
python
# common/files.py
@dataclass(frozen=True)
class StoredFile:
    storedName: str
    originalName: str

class FileStore(Protocol):
    def save(self, upload: BinaryIO, original_name: str) -> StoredFile: ...
    def open(self, stored_name: str) -> BinaryIO: ...
    def delete(self, stored_name: str) -> None: ...

class DjangoFileStore:
    def __init__(self, storage: Storage) -> None:
        self._storage = storage

    def save(self, upload: BinaryIO, original_name: str) -> StoredFile:
        name = self._storage.save(f"{uuid4().hex}.pdf", File(upload))
        return StoredFile(name, original_name)

    def open(self, stored_name: str) -> BinaryIO:
        return self._storage.open(stored_name, "rb")

    def delete(self, stored_name: str) -> None:
        self._storage.delete(stored_name)

Assignment 另提供 attachment -> StoredFile | None 屬性，並以 CheckConstraint 保證兩欄同時有值或同時為空。

Unit test：
python
from io import BytesIO
from django.core.files.storage import InMemoryStorage
from common.files import DjangoFileStore

def test_store_hides_user_filename_and_roundtrips():
    store = DjangoFileStore(InMemoryStorage())
    f = store.save(BytesIO(b"%PDF"), "../../作業.pdf")
    assert f.originalName == "../../作業.pdf"
    assert "作業" not in f.storedName and "/" not in f.storedName
    with store.open(f.storedName) as fh:
        assert fh.read() == b"%PDF"
Severity：Medium
9. 分數規則沒有放在資料擁有者上
Element：Submission.score（類別圖註記「介於 0 到 maxScore」）
Principle：Information hiding、Cohesion
Why it matters：第 2 章把輸入檢查放在 Form、資料規則放在 Model。若範圍只在批改 Form 檢查，其他直接呼叫 save() 的程式可寫入非法分數，而且 Django 的 save() 不會自動執行 full_clean()。另有一個未定情況：教師把 maxScore 改到低於既有分數時，SRS 與第 7 章都沒有規定，下列方法無法涵蓋，實作前需由團隊做出設計決定。
Concrete change：Form 與其他寫入端都透過同一方法。
python
# assignments/models.py, class Submission
def record_grade(self, score: Decimal, comment: str) -> None:
    if not 0 <= score <= self.assignment.maxScore:
        raise ValidationError(
            f"分數須介於 0 到 {self.assignment.maxScore}")
    self.score = score
    self.comment = comment
Unit test：
python
import pytest
from django.core.exceptions import ValidationError
from assignments.models import Assignment, Submission

@pytest.mark.parametrize("bad", [-1, 101])
def test_out_of_range_grade_leaves_submission_unchanged(bad):
    s = Submission(assignment=Assignment(maxScore=100), score=50)
    with pytest.raises(ValidationError):
        s.record_grade(bad, "x")
    assert s.score == 50

@pytest.mark.parametrize("ok", [0, 100])
def test_boundary_grades_are_accepted(ok):
    s = Submission(assignment=Assignment(maxScore=100))
    s.record_grade(ok, "")
    assert s.score == ok
Severity：Medium
10. 拒絕存取與導向沒有分開
Element：common/permissions.py 的導向行為、DD-9、architecture.puml
Principle：SOLID-S、D、Coupling
Why it matters：decorator 同時判斷權限並決定導向頁面，測規則必須連同 URL 一起測，view 內的歸屬檢查（#2）也得重寫導向。DD-9 還要求不存在的網址導回課程列表，這類請求不會經過 view decorator。另外，architecture.puml 把登入檢查畫在 urls.py 之前，但 Django 的 LoginRequiredMiddleware 是在網址解析後的 process_view 檢查，流程圖應調整。此改法保留 DD-9 的行為。
Concrete change：權限層只丟例外，由一個 middleware 轉換。
python
# common/access.py
class AccessDenied(Exception):
    def __init__(self, course_id: int | None = None) -> None:
        super().__init__(course_id)
        self.course_id = course_id

# common/middleware.py
class DenialRedirectMiddleware:
    def __init__(self, get_response: Callable) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        response = self.get_response(request)
        if response.status_code == 404:
            return redirect("course_list")
        return response

    def process_exception(self, request: HttpRequest,
                          exc: Exception) -> HttpResponse | None:
        if not isinstance(exc, AccessDenied):
            return None
        if exc.course_id is None:
            return redirect("course_list")
        return redirect("course_detail", exc.course_id)
Unit test：
python
from django.http import HttpResponseNotFound
from django.test import RequestFactory
from common.access import AccessDenied
from common.middleware import DenialRedirectMiddleware

def test_denial_and_unknown_url_redirects():
    mw = DenialRedirectMiddleware(lambda r: HttpResponseNotFound())
    req = RequestFactory().get("/nope/")
    assert mw(req).url == "/"
    assert mw.process_exception(req, AccessDenied()).url == "/"
    assert mw.process_exception(req, AccessDenied(7)).url == "/courses/7/"
    assert mw.process_exception(req, ValueError()) is None
Severity：Medium
11. 課碼產生不可控，系統欄位缺少編輯邊界
Element：Course.courseCode、Course.deptCode、課程設定表單
Principle：SOLID-D、Information hiding
Why it matters：FR-3.5 的「重複就重新產生」若直接呼叫亂數與 ORM，無法穩定重現碰撞。課程設定依 FR-3.7、FR-3.8 只能改名稱、說明與暫停狀態；若 ModelForm 開放全部欄位，教師可透過偽造 POST 修改 courseCode 或 teacher。
Concrete change：
python
# courses/codes.py
def random_digits() -> str:
    return f"{secrets.randbelow(10**7):07d}"

def generate_course_code(
        dept_code: str,
        is_taken: Callable[[str], bool],
        digits: Callable[[], str] = random_digits) -> str:
    while True:
        code = dept_code + digits()
        if not is_taken(code):
            return code

# courses/forms.py
class CourseSettingsForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ("name", "description")

暫停／恢復維持獨立的 POST 操作；courseCode 保留資料庫的 unique 限制。

Unit test：
python
from courses.codes import generate_course_code
from courses.forms import CourseSettingsForm

def test_collision_regenerates_code():
    seq = iter(["1111111", "0000002"])
    code = generate_course_code(
        "CS", lambda c: c == "CS1111111", lambda: next(seq))
    assert code == "CS0000002"

def test_settings_form_exposes_only_editable_fields():
    assert set(CourseSettingsForm.base_fields) == {"name", "description"}
Severity：Medium
12. Form 同時負責驗證與寫入
Element：architecture.md 第 2 章範例的 AnnouncementForm.save_for(course_id)
Principle：SOLID-S、Coupling
Why it matters：Form 除了驗證輸入，還要知道如何用課程編號建立公告；不經 HTTP 表單就無法重用建立規則。若其他功能照抄此模式，寫入規則會集中到 Form。這與第 2 章範例及分層方式有衝突，而且公告邏輯很簡單，直接用 ModelForm 也合理。因此列為 Low；若團隊重視最少檔案，可保留 save_for，但參數改為已授權的 Course 物件。
Concrete change：
python
# announcements/services.py
def publish_announcement(course: Course, *, title: str,
                         body: str) -> Announcement:
    return Announcement.objects.create(
        course=course, title=title, body=body)

# announcements/views.py
@course_teacher_required
def create_announcement(request: HttpRequest,
                        course: Course) -> HttpResponse:
    form = AnnouncementForm(request.POST or None)
    if form.is_valid():
        publish_announcement(course, **form.cleaned_data)
        return redirect("course_detail", course.pk)
    return render(request, "announcements/form.html", {"form": form})

AnnouncementForm.Meta.fields = ("title", "body")。

Unit test：
python
from announcements.forms import AnnouncementForm
from announcements.services import publish_announcement

def test_publish_binds_authorized_course(course):
    form = AnnouncementForm({"title": "t", "body": "b", "course": 999})
    assert form.is_valid()
    a = publish_announcement(course, **form.cleaned_data)
    assert a.course == course
Severity：Low

建議修改順序
先定義共用邊界：#6 的成員方法、#10 的 AccessDenied、#5 的權限分工。
再處理資料安全與一致性：#1、#2、#4、#8、#3。
其餘項目在實作各功能時一併完成。

若採納 #3、#4、#5，architecture.md 第 1、3、5 章需同步修改：允許各 app 有 services.py、policies.py、permissions.py，並取消「權限檢查只在一個檔案」的原則。
