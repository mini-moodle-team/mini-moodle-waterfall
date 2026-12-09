# HW5 Part B：Design-review log

> 審查對象（設計 v1，即 PR #8 合併前 main 上的版本）：`docs/architecture.md`、`docs/SRS.md`、`uml/puml/class.puml`、`uml/puml/architecture.puml`（PR #8 後改名為 `request_flow.puml`）、`uml/puml/use_case.puml`
> 接受的修改在 PR #8 合併後整理為設計 v2。
> 審查 prompt：`ai-log/hw5-design-review-prompt.md`；AI 完整回覆：`ai-log/hw5-design-review-output.md`
> 審查 prompt：`ai-log/hw5-design-review-prompt.md`；AI 完整回覆：`ai-log/hw5-design-review-output.md`；原始對話：https://claude.ai/share/926bbcae-c9e9-4c54-9605-3eaea1a2717f
> 決定與理由經組員於 PR #12 審查確認。統計：接受 6 條、拒絕 6 條。

| # | Agent suggestion | Principle | Decision | Reason | Evidence |
|---|---|---|---|---|---|
| 1 | 學生端只拿到受限的 `StudentSubmissionView`，發布前看不到分數與評語 | Information hiding、ISP | Accept（簡化） | FR-8.10 外洩成績是實際風險；不另外建 dataclass，改在 `Submission` 加一個方法，只在成績已發布時回傳分數與評語，學生頁一律用這個方法（KISS） | class.puml 的 Submission 補上 `published_grade()`；architecture.md §4；SDS 4.5 |
| 2 | 檢查「繳交屬於網址中的作業」，不只檢查屬於課程 | Information hiding、OCP | Accept | 指出 architecture.md §5 的漏洞：同課程內換掉網址中的作業編號就能通過檢查。不新增 `queries.py`，在 §5 歸屬檢查加上「繳交屬於網址中的作業」，查詢時一併篩選 `assignment_id` | architecture.md §5、SDS 4.6.2 第 4 項與 4.6.6；module-list.md 的 permissions |
| 3 | 重新繳交與刪除作業集中到 `services.py`，用交易與 `on_commit` 處理檔案 | Cohesion、SRP | Reject | `on_commit` 與交易順序超出課堂專案範圍，也難在報告說明；§6 已規定「新檔案存好後才刪舊檔」。會保留 AI 指出的 DD-1 問題：重新繳交是更新原紀錄、不是刪除再新增，保留分數 | architecture.md §6、module-list.md 的 submit 補上「重新繳交更新原紀錄」 |
| 4 | 留言「作者或教師可刪、只有作者可編輯」寫成 `can_edit_message` / `can_delete_message` | Cohesion、OCP | Accept（放在 common/permissions.py） | decorator 疊加是 AND，照現有清單套用會讓學生刪不掉自己的留言（FR-7.4、FR-7.5），是實際 bug。採納 AI 的重點，但不另寫 `can_edit_message` / `can_delete_message`：編輯用 `member_required` ＋ `message_author_required`，刪除用 `member_required` ＋ 複合裝飾器 `message_author_or_course_teacher_required`，仍放在 `common/permissions.py`，維持「權限集中一個檔案」（DD-A） | architecture.md §5 新增複合裝飾器一列；module-list.md 的 board 與 permissions；SDS 3.1、4.4 |
| 5 | 拆掉 `common/permissions.py`，權限規則分散到各 app | Coupling、SRP/OCP | Reject | 集中權限是刻意的設計（§1 撰寫原則），方便一次檢查 NFR-SEC-02；只有 5 個 app，改 model 時要同步改一個檔案的成本可接受。循環 import 可透過檢查 model 方法（#6）而非直接查詢來避免 | — |
| 6 | 在 `Course` 加 `is_taught_by`、`has_member`、`current_students`，繳交總表以目前學生為主 | Coupling、Cohesion | Accept | 成本低，只是 model 方法；#4 的權限函式與 DD-3 的總表都需要同一個「成員」定義，集中在 Course 避免各處各寫一份 | class.puml 的 Course 補上三個方法；SDS 4.2.1 |
| 7 | 課碼加入與手動加入共用 `courses/services.py` 的 `enroll_student` | Cohesion、SRP | Reject | 兩條路徑的共同規則只有「是學生、不重複」，用 Enrollment 的 `UniqueConstraint` 就能在資料庫層保證不重複；另開 services.py 與一組自訂例外偏離「每個 app 檔案相同」的結構（KISS）。採納 UniqueConstraint | SDS 4.2.1 的 Enrollment 註明 `UniqueConstraint`；class.puml 的 Enrollment 註記「同一學生在同一課程最多一筆」 |
| 8 | 包一層 `FileStore` Protocol 與 `DjangoFileStore` | Information hiding、DIP | Reject | Django 的 `Storage` 本身就是儲存抽象，再包一層是重複的間接層；本專案不會更換儲存位置（YAGNI）。測試可直接用 Django 內建的 `InMemoryStorage` | — |
| 9 | 分數範圍檢查放在 `Submission.record_grade()`，不只在 Form | Information hiding、Cohesion | Accept | 一個小方法就能讓所有寫入路徑都檢查 0 ～ maxScore。AI 另外指出「教師把滿分改低於既有分數」SRS 沒規定，需新增設計決定 DD-10 | architecture.md §7 新增 DD-10；class.puml 的 Submission 補上 `record_grade`；SDS 4.5 |
| 10 | 權限層丟 `AccessDenied`，由 middleware 統一導向，並把所有 404 導回課程列表 | SRP、DIP、Coupling | Reject | decorator 直接回傳 redirect 比例外加 middleware 好懂；網址不存在的情況用 Django 內建的 `handler404` 指向一個導回課程列表的 view 即可滿足 DD-9。另外採納 AI 指出的事實錯誤：登入檢查在網址解析之後，修正 architecture.puml 的順序 | `uml/puml/request_flow.puml`（原 architecture.puml）改為先解析網址再檢查登入；SDS 2.1、4.6.2 補上 `handler404` |
| 11 | 課碼產生改成注入亂數與 `is_taken`；課程設定表單只開放可編輯欄位 | DIP、Information hiding | Accept（已實作） | FR-3.5 的「重複就重新產生」原本無法穩定測試；改成參數傳入後不需資料庫就能重現碰撞。設定表單只開放 name、description，避免偽造 POST 修改課碼 | `src/courses/codes.py`；`src/tests/test_course_codes.py` 3 項通過；commit `e3b8fea` |
| 12 | 公告寫入移到 `publish_announcement()`，Form 只負責驗證 | SRP、Coupling | Reject | 公告只有建立一筆資料，ModelForm 直接存入是 Django 的標準做法，AI 也評為 Low。採納其中一點：`save_for` 改收已授權的 `Course` 物件而非 `course_id` | architecture.md §2 範例改為 `save_for(course)` |

## 已實作的變更（#11）

- 程式：`src/courses/codes.py` 的 `generate_course_code(dept_code, is_taken, digits)`
- 測試：`src/tests/test_course_codes.py`
  - `test_collision_regenerates_code`：第一次課碼已存在時，回傳第二次產生的課碼
  - `test_code_format_is_dept_code_plus_7_digits`：格式為 deptCode + 7 位數字
  - `test_random_digits_pads_with_leading_zeros`：亂數很小時補 0 到 7 位
- 執行方式：在 `src/` 執行 `python -m pytest -v`（截圖放 SDS 附錄）
- 尚未實作：`CourseSettingsForm` 需要 Django 專案，等架構雛形建立後再加
