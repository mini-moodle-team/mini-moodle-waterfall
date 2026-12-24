# Mini Moodle 模組清單（設計 v2）

Django（MVT）專案，分為 5 個功能 app 與共用的 `common`，結構與設計決定見 `docs/architecture.md`。以下只列出主要操作的簽章，皆已實作。
登入檢查使用 Django 的 LoginRequiredMiddleware（註冊頁、登入頁除外，FR-2.5）；其餘權限檢查以 `common/permissions.py` 的裝飾器加在 view 上。
與單一課程有關的 view 都依 architecture.md 3.1 節的網址規劃接收 `course_id`；網址中若還有公告、留言、作業或繳交的編號，view 也一併接收。

## accounts（FR-1、FR-2）

- models：`User(account unique, password_hash, name, role)`、`Role {TEACHER, STUDENT}`
- forms：
  - `RegisterForm`：密碼規則（NFR-SEC-01，使用 `common` 的密碼規則）、兩次密碼一致（FR-1.5）、帳號不重複（FR-1.6）、欄位不可空白（FR-1.7）
  - `LoginForm`
- views：
  - `register(request)`：FR-1.1～1.8
  - `login_view(request)`：FR-2.1～2.3；失敗只顯示「帳號或密碼錯誤」（NFR-SEC-03）
  - `logout_view(request)`：FR-2.4
  - `account_page(request)`：EIR-2.3

## courses（FR-3、FR-4、FR-5）

- models：
  - `Course(name, description, dept_code, course_code unique, code_suspended, teacher → User)`
  - `Course.generate_code(dept_code) -> str`：系所代碼 + 7 位隨機數字，不重複（FR-3.4、FR-3.5）；實際規則在 `courses/codes.py` 的 `generate_course_code()`（HW5 Part B #11）
  - `Enrollment(student → User, course → Course, joined_at)`，(student, course) 唯一
- forms：`CourseCreateForm`（課程名稱、說明、系所代碼；系所代碼為 2 個大寫字母，FR-3.2、FR-3.3）、`CourseSettingsForm`（只有名稱與說明，不可修改系所代碼，FR-3.7）、`JoinForm`（需傳入 `user`）、`AddStudentForm`（需傳入 `course`）
- views：
  - `course_list(request)`：FR-3.9
  - `create_course(request)`：FR-3.1～3.4
  - `course_page(request, course_id)`：課程資訊、課碼、公告（FR-3.10、FR-3.11、FR-6.3）
  - `course_settings(request, course_id)`：編輯名稱與說明、暫停／恢復課碼（FR-3.7、FR-3.8）
  - `manage_courses(request)`：學生加入與退出課程的頁面（EIR-3.4）
  - `join_course(request)`：FR-4.1～4.5
  - `withdraw(request, course_id)`：FR-4.6、FR-4.8（只刪除 Enrollment）
  - `member_list(request, course_id)`：FR-5.1、FR-5.2
  - `add_student(request, course_id)`：FR-5.3～5.5

## announcements（FR-6）

- models：`Announcement(course → Course, title, body, created_at)`
- views：
  - `create_announcement(request, course_id)`：FR-6.1
  - `edit_announcement(request, course_id, announcement_id)`：FR-6.2
  - `delete_announcement(request, course_id, announcement_id)`：FR-6.2
- 公告列表由 `courses.course_page` 顯示（FR-6.3）

## board（FR-7）

- models：`Message(course → Course, author → User, body, created_at)`
- views：
  - `board_page(request, course_id)`：單層、由舊到新（FR-7.1、FR-7.3）
  - `post_message(request, course_id)`：FR-7.2
  - `edit_message(request, course_id, message_id)`：`member_required` ＋ `message_author_required`，須同時為課程成員與留言作者（FR-7.4）
  - `delete_message(request, course_id, message_id)`：先用 `member_required` 檢查成員資格，再用 `message_author_or_course_teacher_required` 確認操作者是留言作者或該課程教師（FR-4.7、FR-7.4、FR-7.5、NFR-SEC-02）

## assignments（FR-8）

- models：
  - `Assignment(course → Course, title, description, due_at, max_score, attachment_original_name?, attachment_stored_name?, grades_published)`，附件可為空（DD-4）
  - `Submission(assignment → Assignment, student → User, original_name, stored_name, submitted_at, score nullable, comment)`，(assignment, student) 唯一
  - `Submission.is_late -> bool`：`submitted_at > assignment.due_at`，不儲存（DD-2）
- forms：
  - `AssignmentForm`：有上傳附件時才以 `validate_pdf` 檢查；未上傳附件不檢查（FR-8.12、FR-8.13、DD-4）
  - `SubmissionForm`：一律以 `validate_pdf` 檢查（FR-8.12、FR-8.13）
  - `GradeForm`：分數介於 0 到滿分（FR-8.9）
- views：
  - `assignment_list(request, course_id)`：FR-8.3
  - `assignment_detail(request, course_id, assignment_id)`：學生看到自己的繳交狀態，成績發布後看到分數與評語（FR-8.3、FR-8.10）
  - `create_assignment(request, course_id)`：FR-8.1
  - `edit_assignment(request, course_id, assignment_id)`：FR-8.2
  - `delete_assignment(request, course_id, assignment_id)`：一併刪除繳交紀錄與檔案（FR-8.15）
  - `download_attachment(request, course_id, assignment_id)`：有附件時才提供（FR-8.3、DD-4）
  - `submit(request, course_id, assignment_id)`：以隨機檔名存入 `uploads/`，重新繳交時更新原紀錄，新檔存好後才刪除舊檔（FR-8.4～8.6、DD-1）
  - `download_submission(request, course_id, assignment_id, submission_id)`：FR-8.7
  - `status_table(request, course_id, assignment_id)`：FR-8.11
  - `grade(request, course_id, assignment_id, submission_id)`：FR-8.8、FR-8.9、FR-8.14
  - `publish_grades(request, course_id, assignment_id)`：FR-8.10

## common

- permissions（NFR-SEC-02，不符合時的處理見 DD-9）：
  - `is_teacher(user) -> bool`
  - `is_course_teacher(user, course) -> bool`
  - `is_member(user, course) -> bool`
  - 不需課程的裝飾器（只檢查身分）：`teacher_required`（例如 `create_course`）、`student_required`（例如 `manage_courses`、`join_course`）
  - 需課程的裝飾器：`member_required`、`course_teacher_required`、`message_author_required`、`message_author_or_course_teacher_required`
  - 需課程的裝飾器從網址參數取得 `course_id` 與資源編號（`announcement_id`、`message_id`、`assignment_id`、`submission_id`），讀取課程與資源，並檢查資源屬於網址中的課程（繳交另須屬於網址中的作業）；課程或資源不存在時導回課程列表
  - 多個裝飾器疊加時需全部通過（AND）；「作者或教師」這類 OR 條件以單一複合裝飾器 `message_author_or_course_teacher_required` 處理
- PDF 檢查：`validate_pdf(file) -> None`，副檔名不是 `.pdf` 或超過 10 MB 時拋出錯誤（FR-8.12、FR-8.13、DD-8）
- 密碼規則：`validate_password_rule(password) -> None`，少於 8 個字元或未同時包含英文字母與數字時拋出錯誤（NFR-SEC-01、DD-5）
- 表單錯誤標示：`FieldErrorMixin`（`common/forms.py`），驗證失敗的欄位加上 `field-error` class（EIR-1.3、EIR-4.2）；由 `RegisterForm`、`courses` 的 4 個表單、`AnnouncementForm`、`assignments` 的 3 個表單繼承
