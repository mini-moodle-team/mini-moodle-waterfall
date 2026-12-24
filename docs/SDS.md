# Software Design Specification（軟體設計規格書）

**Project name：** Mini Moodle\
**Document：** Software Design Specification（SDS）\
**Date：** 2026-12-24\
**Version：** 1.1\
**By：** Mini Moodle 團隊\
**Repository：** <https://github.com/mini-moodle-team/mini-moodle-waterfall>

### Version History（版本紀錄）

| 版本 | 日期 | 修改者 | 修改內容 | 修改原因 |
| --- | --- | --- | --- | --- |
| 0.1（草稿） | 2026-12-05 | cloudberry317（RA） | 建立 SDS 骨架；完成第 1 章、4.2、4.6、第 5、6 章。 | 開始 HW5 SDS 撰寫 |
| 0.1（草稿） | 2026-12-07 | youchentsai（QA） | 完成第 2 章（架構概觀）、第 3 章（設計決策 DD-A～DD-C）。 | HW5 Part A 要求架構概觀與至少 3 個設計決策 |
| 1.0 | 2026-12-10 | Xyvlio（SD） | 附錄 A、B；依 AI 設計審查修改 2.1、4.2、4.5、4.6；新增審查紀錄與簽核紀錄 | HW5 Part B |
| 1.1 | 2026-12-24 | Xyvlio（SD） | 2.2、4.2.3、4.6.1、4.6.3、4.6.6 加入重構後的 `FieldErrorMixin`（#30）；4.6.2 補充 `handler404` 的使用條件，以及 `withdraw`、`submit` 的導回例外（#24 QA 審查）；附錄 A.2 補充測試檔的新位置；更新模組架構圖 | 期末專案：依實際實作與重構結果更新 SDS |

### Review History（審查紀錄）

| 日期 | 審查者 | 審查範圍（PR 編號） | 發現的問題 | 處理結果 |
| --- | --- | --- | --- | --- |
| 2026-12-06 | youchentsai（QA） | [PR #9－第一輪](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/9#pullrequestreview-6209176987) | 需與 PR #8 同步（permissions 相依、`validate_pdf` 呼叫者、刪除留言複合裝飾器、非成員導回規則）；4.1.4、4.5.4 不應標 N/A；`CourseForm` 涵蓋設定頁不可編輯的欄位；4.2.3 Form 表缺 `JoinForm` 的 `user`、`AddStudentForm` 的 `course`；裝飾器、網址、檢查順序等推論需 SD 確認。 | RA 改寫 4.1.4、4.5.4 為安全設計；拆成 `CourseCreateForm` 與 `CourseSettingsForm`；補齊 Form 表；PR #8 合併後 rebase 並同步。 |
| 2026-12-06 | Xyvlio（SD） | [PR #9－SD 確認](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/9) | 回覆第 5 項：確認裝飾器與網址；加入課程的檢查順序改為不存在 → 已加入 → 已停用；確認視窗移到最上層 `templates/`。 | RA 依 SD 決定修改 4.2、4.6.1、4.6.4、4.6.6（`13678dd`）。 |
| 2026-12-07 | youchentsai（QA） | [PR #9－修正後複查](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/9#pullrequestreview-6216545025) | 已核對五項修正；重新匯出的循序圖與 puml 一致；AI Log 12/06、12/07 紀錄完整。 | 修正均已完成，QA Approve。 |
| 2026-12-08 | Xyvlio（SD） | [PR #10－需求審查](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/10#issuecomment-7503991169) | `delete_message` 只檢查 `message_author_or_course_teacher_required`，已退出課程的學生仍可直接輸入網址刪除自己的留言，違反 FR-4.7、NFR-SEC-02。 | 4.4、4.6 與 module-list.md 改為 `member_required` ＋ `message_author_or_course_teacher_required`（`b812c90`）。 |
| 2026-12-08 | Xyvlio（SD） | [PR #10－修正後複查](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/10#pullrequestreview-6235166514) | 已核對 4.4、4.6、module-list.md 用詞一致，追溯表已補 FR-4.7、NFR-SEC-02。 | 修正均已完成，SD Approve。 |
| 2026-12-08 | Xyvlio（SD） | [PR #11－SD 審查](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/11#issuecomment-7504000631) | DD-A Rationale 未說明與資訊隱藏、SRP 的對應；DD-A 需標註為組員決定、不交給 AI 的決策（附錄 A #5 拒絕 AI 拆分建議）；`delete_message` 未檢查成員資格，已退出的學生仍可刪除留言，違反 FR-4.7、NFR-SEC-02。 | QA 在 DD-A 補上對應說明並標註為組員決定；DD-C Trade-off 改為編輯與刪除留言都須為課程成員，並列出 `delete_message` 的裝飾器（`1688a87`、`bbf007b`）；4.4、4.6 與 module-list.md 的修改見 PR #10。 |
| 2026-12-10 | cloudberry317（RA） | [PR #12－第一輪](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/12#pullrequestreview-6265065782) | 4.2.2 標題前缺空行，pandoc 不會轉成標題；log #2 Evidence 的章節編號錯誤（4.6.6 未修改，應為 4.6.4）。 | SD 補上空行（`414ab20`）；Evidence 改為「4.6.2 第 4 項與 4.6.4」，log 與附錄 A 同步修改。 |
| 2026-12-10 | cloudberry317（RA） | [PR #12－修正後複查](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/12#pullrequestreview-6265636605) | 已核對兩項修正。 | 修正均已完成，RA Approve，建議等 QA 確認後再合併。 |
| 2026-12-10 | youchentsai（QA） | [PR #12－QA 審查](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/12#pullrequestreview-6267198167) | 確認修改正確。 | QA Approve 並合併。 |
| 2026-12-24 | youchentsai（QA） | [PR #32－QA 審查](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/32#pullrequestreview-6493556767) | 已對照程式確認 `FieldErrorMixin`、4.6.2 的導回例外與 `handler404`、附錄 A.2、模組架構圖正確；`withdraw` 的測試缺口建議不補測。 | QA Approve；測試缺口在報告列為已知缺口。 |
| 2026-12-24 | cloudberry317（RA） | [PR #32－第一輪](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/32#pullrequestreview-6493629050) | module-list.md 仍寫「尚未實作」；4.6.2 的導回例外沒有說明保留的原因。 | SD 修正 module-list.md，並在 4.6.2 補上原因。 |
| 2026-12-24 | cloudberry317（RA） | [PR #32－修正後複查](https://github.com/mini-moodle-team/mini-moodle-waterfall/pull/32#pullrequestreview-6493805087) | 已核對兩項修正。 | 修正均已完成，RA Approve。 |

### Approval History（簽核紀錄）

| 版本 | 簽核者 | 角色 | 日期 |
| --- | --- | --- | --- |
| 1.0 | cloudberry317 | RA | 2026-12-10 |
| 1.0 | Xyvlio | SD | 2026-12-10 |
| 1.0 | youchentsai | QA | 2026-12-10 |
| 1.1 | cloudberry317 | RA | 2026-12-24 |
| 1.1 | Xyvlio | SD | 2026-12-24 |
| 1.1 | youchentsai | QA | 2026-12-24 |

## Table of Contents

1. Introduction
2. Software Architecture Overview
3. Design Decisions and Rationale
4. Software Design Specification
5. SOUP Identification
6. Critical Requirements
- Appendix A Design-review Log
- Appendix B AI Review Prompts and Output

---

## 1. Introduction

### 1.1 Document Overview

本文件描述 Mini Moodle（Waterfall 組）的詳細設計，作為實作（`src/`）的依據。本文件以單一文件涵蓋整個系統：第 2 章說明整體架構，第 3 章記錄主要的設計決策，第 4 章依 Django app 逐一描述 `accounts`、`courses`、`announcements`、`board`、`assignments` 五個功能模組與共用的 `common` 模組。

本文件依據 SRS v1.0 [R1] 與架構設計文件 [R2]，不新增、不修改 SRS 的需求。SRS 未明定、但實作時必須決定的部分，沿用 [R2] 第 7 章的設計決定（DD-1～DD-10）；本文件第 3 章新增的設計決策以 DD-A、DD-B… 編號，以免混淆。

本文件使用老師提供的 SDS 範本。範本是為醫療器材軟體（IEC 62304）撰寫的，Mini Moodle 不是醫療器材軟體，因此與法規、風險管理有關的章節標示為 N/A（不適用）並說明原因。

### 1.2 References

#### 1.2.1 Project References

| # | Document Identifier | Document Title |
| --- | --- | --- |
| [R1] | `docs/SRS.md` | Software Requirements Specification v1.0 |
| [R2] | `docs/architecture.md` | Architecture（架構設計文件） |
| [R3] | `docs/module-list.md` | Mini Moodle 模組清單（設計 v1） |
| [R4] | `uml/puml/`、`uml/images/` | UML 原始檔與渲染後的圖：使用案例圖、類別圖、活動圖、請求流程圖、模組架構圖、循序圖 |
| [R5] | `docs/elicitation-notes/decision-table.md` | 需求決定表（需求獲取階段結果） |
| [R6] | — | M. T. Valente, *Software Engineering: A Modern Approach*, 2024（課程教科書；第 3 章引用其 Ch.5 設計原則） |

#### 1.2.2 Standard and Regulatory References

N/A — Mini Moodle 不是醫療器材軟體，範本列出的 ISO 14971、ISO 13485、IEC/TR 80002-1、IEC 62304、IEC 81001-5-1 等標準均不適用。

---

## 2. Software Architecture Overview

### 2.1 Architectural Style

Mini Moodle 採用 Django 的 MVT 架構（Model–View–Template），頁面由伺服器以 Django 範本產生 HTML（[R2] 第 1、2 章）。依 [R2] 第 1 章：
 
- SRS 的畫面皆為一般表單與列表，不需要前後端分離，因此不使用 React 等前端框架，也不提供獨立 API；
- 前端只使用一般 CSS 與少量 JavaScript，JavaScript 只用於密碼顯示／隱藏（EIR-1.2、EIR-2.1）與確認對話框（EIR-12.1、EIR-12.2）。
 
各層的位置與職責（[R2] 第 2、5 章）：
 
| 層 | 位置 | 負責 |
| --- | --- | --- |
| 登入檢查 | Django 的 LoginRequiredMiddleware | 所有頁面預設需要登入，只有註冊頁與登入頁例外（FR-2.5） |
| 網址對應 | `urls.py` | 決定哪個網址交給哪個 view |
| 權限檢查 | `common/permissions.py` | 檢查身分、課程成員資格（NFR-SEC-02），見 4.6 |
| View | `views.py` | 接收請求、呼叫表單與資料模型、選擇要顯示的頁面 |
| Form | `forms.py` | 檢查使用者輸入，產生錯誤訊息（例如 FR-1.4、FR-3.3、FR-8.9） |
| Model | `models.py` | 定義資料表與資料規則，對應類別圖；所有 model 透過 Django ORM 存取資料庫 |
| Template | `templates/` | 產生使用者看到的 HTML 頁面 |
 
一次請求的處理流程如下（[R4] 請求流程圖）：
 
![一次請求的處理流程](../uml/images/waterfall_request_flow_uml.png)
 
原始檔：`uml/puml/request_flow.puml`
 
依流程圖：
 
- 依序檢查「網址存在」、「已登入」（LoginRequiredMiddleware 在網址解析後才檢查登入；網址不存在時由 `handler404` 導回課程列表）；網址包含課程編號時，再檢查「資料存在」與「身分、課程成員資格，以及資料是否屬於網址中的課程」；網址不包含課程編號時，只檢查身分。任一項不通過即導回，不另外顯示訊息（DD-9）。
- 送出表單時，由 `forms.py` 檢查輸入：合法則寫入資料庫並導向下一個頁面；不合法則重新產生表單頁，在欄位旁顯示錯誤原因。未送出表單時，讀取頁面所需資料並產生 HTML 頁面。
- 刪除、退出、發布成績等會變更資料的操作，只能透過頁面上的按鈕與確認對話框送出（POST），不能只靠開啟網址執行（[R2] 3.1 節）。

### 2.2 Module Structure

系統分為 5 個功能 app 與共用的 `common`（[R3]）。各 app 之間的相依關係如下圖（[R4] 模組架構圖）：
 
![模組架構](../uml/images/waterfall_architecture_uml.png)
 
原始檔：`uml/puml/architecture.puml`
 
**功能模組**（職責與對應需求依 [R2] 第 3 章，相依關係依模組架構圖；詳細設計見第 4 章）：
 
| 模組 | 職責 | 對應需求 | 資料模型 | 相依的其他模組（依模組架構圖） | SDS |
| --- | --- | --- | --- | --- | --- |
| `accounts` | 註冊、登入、登出、帳號資訊頁 | FR-1、FR-2 | User、Role | `common`（密碼規則、表單錯誤標示） | 4.1 |
| `courses` | 課程列表、建立與設定課程、課程頁、加入／退出課程、成員名單 | FR-3、FR-4、FR-5 | Course、Enrollment | `accounts`、`announcements`（課程頁列出公告）、`common`（permissions、表單錯誤標示） | 4.2 |
| `announcements` | 發布、編輯、刪除公告；公告列表顯示於課程頁 | FR-6 | Announcement | `courses`、`common`（permissions、表單錯誤標示） | 4.3 |
| `board` | 留言板，發表、編輯、刪除留言 | FR-7 | Message | `courses`、`accounts`（作者）、`common`（permissions） | 4.4 |
| `assignments` | 作業、繳交、批改、發布成績、繳交狀況總表、檔案上傳與下載 | FR-8 | Assignment、Submission | `courses`、`accounts`（繳交的學生）、`common`（permissions、PDF 檢查、表單錯誤標示）、`uploads/` | 4.5 |
| `common` | 權限檢查、PDF 檢查、密碼規則、表單錯誤標示 | NFR-SEC-01、NFR-SEC-02、FR-8.12、FR-8.13、EIR-1.3、EIR-4.2 | — | `accounts`（身分）、`courses`（課程成員資格）、`announcements`、`board`、`assignments`（資源屬於課程、留言作者） | 4.6 |
 
每個功能資料夾內的檔案相同：`models.py`、`forms.py`、`views.py`、`urls.py`、`templates/`（[R2] 第 3 章）。
 
**專案層級的資料夾**（[R2] 第 3 章）：
 
| 資料夾 | 內容 |
| --- | --- |
| `config/` | 專案設定（`settings.py`、根網址 `urls.py`） |
| `templates/` | 共用版面（`base.html`）與確認對話框；確認對話框（EIR-12.1、EIR-12.2）由各功能的頁面共用，不屬於任何功能資料夾 |
| `static/` | CSS、JavaScript |
| `uploads/` | 上傳的檔案（不放進 Git）；檔案不直接公開，一律透過 view 檢查權限後才傳送（[R2] 第 6 章） |
 
**已知問題**（依模組架構圖的註解與 4.2.1）：
 
- `common` 與 `courses`、`announcements`、`board`、`assignments` 互相相依：各 app 的 views 使用 permissions，而 permissions 需讀取各 app 的 models，檢查成員資格與資源是否屬於課程。
- `courses` 與 `announcements` 互相相依：課程頁需列出公告（EIR-5.2），而公告屬於課程（FR-6.1）。
 
這不是 Python 的循環 import，程式可以正常執行，但模組之間的耦合偏高。Part B 的 AI 設計審查也指出此問題（附錄 A #5），團隊決定保留集中的權限設計（DD-A），理由見附錄 A。

### 2.3 Execution Environment

| 項目 | 環境 | 依據 |
| --- | --- | --- |
| 程式語言 | Python 3.12 | [R2] 第 1 章 |
| 網頁框架 | Django 5.2 LTS | [R2] 第 1 章 |
| 資料庫 | SQLite（Python 內建，不需另外安裝資料庫伺服器） | [R2] 第 1 章、EIR-14.1 |
| 檔案儲存 | 伺服器本機資料夾 `src/uploads/`；可用空間取決於部署環境 | [R2] 第 1、6 章、EIR-14.2、DE-3 |
| 使用者端 | 桌面版 Chrome 最新穩定版（以測試當時的版本為準）；手機版介面不在本版範圍內 | EIR-14.3、NFR-COM-01 |
| 使用者端裝置 | 可執行上述瀏覽器、可連上網路，並具備鍵盤與滑鼠的裝置，不需額外安裝驅動程式或軟體 | EIR-13.2 |
| 通訊 | 透過網路以 HTTP／HTTPS 提供服務；檔案上傳與下載也透過 HTTP／HTTPS 傳輸 | EIR-15.1、EIR-15.3 |
| 登入狀態 | 沿用 Django 預設，登入狀態兩週後逾期 | EIR-15.2、DD-6 |
| 時區 | 台灣時間（Asia/Taipei） | DD-7 |
| 介面語言 | 繁體中文，不提供中英文切換 | EIR-12.4、NFR-COM-02 |
| 外部服務 | 不依賴電子郵件、第三方登入等外部服務 | EIR-14.4、DE-1、DE-2 |
 
SOUP 的版本與授權見第 5 章。

---

## 3. Design Decisions and Rationale

本章記錄三個影響整體架構的設計決策。每個決策的內容、理由與取捨都取自 [R2]、[R3]、[R4] 與本文件第 4 章；「Ch.5 Principle」為對應的 [R6] 第 5 章設計原則。SRS 未明定、但實作時必須決定的行為（DD-1～DD-10）記錄於 [R2] 第 7 章，本章不重複。
 
| 編號 | 決策 | Ch.5 Principle |
| --- | --- | --- |
| DD-A | 權限檢查集中在 `common/permissions.py`，以裝飾器加在 view 上 | 資訊隱藏（5.3）、單一職責原則（5.6.1） |
| DD-B | 每個功能一個 Django app，每個 app 的檔案與寫法相同 | 概念完整性（5.2）、內聚（5.4） |
| DD-C | 繳交與留言連到 `User`，不連到 `Enrollment` | 耦合（5.5） |

### 3.1 DD-A 權限檢查集中在 `common/permissions.py`
 
**Decision：** 登入檢查使用 LoginRequiredMiddleware；其餘權限檢查集中在 `common/permissions.py`，以裝飾器加在 view 上（[R2] 第 1、5 章）。裝飾器檢查身分、課程成員資格、課程教師、留言作者，以及網址中的公告、留言、作業、繳交是否屬於網址中的課程（[R3]、4.6.3）。
 
**Ch.5 Principle：** 資訊隱藏（5.3）、單一職責原則（5.6.1）。

本決策由組員決定，不交給 AI。Part B 的 AI 審查建議拆掉 `common/permissions.py`（附錄 A #5），我們拒絕，理由即本節 Rationale。
 
**Rationale：**
 
- `common` 集中會被多個模組重複使用的檢查，讓同一條規則只寫在一個地方（4.6.1）；權限規則只寫在 `permissions.py`，修改時不需逐一修改 view（4.6.4）。
- view 不需要知道成員資格與留言作者如何判斷，規則改變時只改 `permissions.py`（資訊隱藏）；存取規則只有 `permissions.py` 一個修改理由（SRP）。
- 所有受限制的操作都在伺服器端以裝飾器檢查，不依賴頁面是否顯示按鈕；即使頁面已隱藏某個按鈕，伺服器仍會再檢查一次，避免直接輸入網址繞過（NFR-SEC-02，[R2] 第 5 章、4.6.4）。
- 裝飾器檢查資料是否屬於網址中的課程，避免使用者修改網址中的編號，存取或繳交到其他課程的資料（[R2] 第 5 章）。
 
**Trade-off：**
 
- `permissions` 需讀取各 app 的 models，檢查成員資格與資源是否屬於課程，因此 `common` 與 `courses`、`announcements`、`board`、`assignments` 互相相依，模組之間的耦合偏高（[R4] 模組架構圖註解、4.2.1、4.6.1）。
- 多個裝飾器疊加時需全部通過（AND）；「作者或教師」這類 OR 條件無法以疊加表示，須另外以單一複合裝飾器 `message_author_or_course_teacher_required` 處理（[R3]、4.6.3）。

### 3.2 DD-B 每個功能一個 Django app，檔案與寫法相同
 
**Decision：** 依核心功能分為 `accounts`、`courses`、`announcements`、`board`、`assignments` 五個 app，加上共用的 `common`；每個功能資料夾內的檔案相同（`models.py`、`forms.py`、`views.py`、`urls.py`、`templates/`），只使用函式寫法的 view，程式註解標示對應的需求編號（[R2] 第 1、3 章）。
 
**Ch.5 Principle：** 概念完整性（5.2）、內聚（5.4）。
 
**Rationale：**
 
- 技術選型與撰寫原則依「容易理解、方便在報告時說明」選擇（[R2] 第 1 章）。
- 每個 app 對應一組核心功能與需求（例如 `board` 對應核心功能 7、FR-7.x），app 內的資料模型與主要畫面都屬於該功能（[R2] 第 3 章的對應表）。
- 程式註解標示對應的需求編號（例如 `# FR-6.1`），可以從需求追溯到程式（[R2] 第 1 章）；第 4 章各模組的 x.6 節列出需求與 view／form／model 的對應。
 
**Trade-off：**
 
- 課程頁需列出公告（EIR-5.2），而公告屬於課程（FR-6.1），因此 `courses` 與 `announcements` 互相相依（[R4] 模組架構圖註解、4.2.1）。公告列表由 `courses` 的 `course_page` 顯示，`announcements` 只提供發布、編輯、刪除（[R3]）。

### 3.3 DD-C 繳交與留言連到 `User`，不連到 `Enrollment`
 
**Decision：** `Submission` 連到 `Assignment` 與繳交的學生（`User`），`Message` 連到 `Course` 與作者（`User`），兩者都不連到 `Enrollment`（[R2] 第 4 章、[R4] 類別圖）。學生退出課程時只刪除 `Enrollment`（[R3]、4.2.2）。
 
**Ch.5 Principle：** 耦合（5.5）。
 
**Rationale：**
 
- FR-4.8 要求學生退出課程後，保留已繳交的作業與已發表的留言。繳交與留言不連到 `Enrollment`，所以退出課程時只刪除 `Enrollment`，繳交與留言都會保留（[R2] 第 4 章、4.2.1）。
 
**Trade-off：**
 
- 已退出學生的繳交仍保留在系統中，因此繳交狀況總表須另外決定是否列出已退出的學生：依 DD-3，只列出目前的課程成員；已退出學生的資料保留，重新加入後再次顯示。
- 留言保留後，權限檢查須同時考慮課程成員資格與留言作者：編輯與刪除留言都須為課程成員。編輯使用 `member_required` ＋ `message_author_required`；刪除使用 `member_required` ＋ `message_author_or_course_teacher_required`（[R3]、4.4、4.6.3）。

---

## 4. Software Design Specification

本章依 Django app 描述各模組。每個模組都包含以下 6 小節：

| 小節 | 內容 |
| --- | --- |
| 4.x.1 Component Design Description | 模組的職責、資料模型、與其他模組的相依關係 |
| 4.x.2 Workflows and Algorithms | 主要流程（循序圖）與演算法 |
| 4.x.3 Component Interfaces | view、form、model 方法的簽章、輸入輸出與錯誤處理（依 [R3]） |
| 4.x.4 Component Secure Design Description | 安全設計；4.1、4.5、4.6 說明本模組實作的安全設計，其餘模組標示 N/A |
| 4.x.5 Component Interfaces Secure Design | 介面的安全設計；全部標示 N/A（見 4.6.5） |
| 4.x.6 Software Requirements Mapping | 需求與 view／form／model 的對應表 |

### 4.1 accounts

#### 4.1.1 Component Design Description

帳號模組處理註冊、登入、帳號資訊和登出（FR-1、FR-2）。`User` 記錄帳號、姓名、身分和密碼雜湊。帳號不能重複。使用者在註冊時選教師（`TEACHER`）或學生（`STUDENT`），之後不能更改身分。登入驗證和登入狀態交給 Django，註冊時由 `RegisterForm` 呼叫 `common` 的密碼檢查。其他模組透過 `User` 找到對應的使用者。

#### 4.1.2 Workflows and Algorithms

**註冊。** 使用者填寫帳號、密碼、確認密碼、姓名和身分。`RegisterForm` 檢查欄位是否填齊、身分是否有效、密碼是否合規且兩次相同，以及帳號是否已有人使用。有錯就把原因寫在欄位旁，並加上紅框。全部通過後建立 `User`，由 Django 儲存密碼雜湊，再回到登入頁。

**登入。** 使用者用帳號和密碼登入。`login_view` 從 `LoginForm` 取出帳密，交給 Django 驗證。成功就建立登入狀態，進入課程列表。查無帳號或密碼錯誤時都留在登入頁，只顯示「帳號或密碼錯誤」，兩個欄位都不另外標示。

![登入循序圖](../uml/images/waterfall_login_sequence_uml.png)

原始檔 `uml/puml/login_sequence.puml`。

**帳號資訊與登出。** `account_page` 顯示本人的帳號資訊和登出按鈕。按下登出後，`logout_view` 清除登入狀態。這時再開啟需要登入的頁面，`LoginRequiredMiddleware` 會導回登入頁。

#### 4.1.3 Component Interfaces

| 介面 | 輸入與行為 | 對應需求 |
|---|---|---|
| `register(request)` | `GET /register/` 顯示註冊表單。`POST` 送出表單，通過檢查後建立帳號並導向 `/login/`。 | FR-1.1～FR-1.8 |
| `login_view(request)` | `GET /login/` 顯示登入表單。`POST` 驗證帳密，成功導向 `/`，失敗顯示「帳號或密碼錯誤」。 | FR-2.1～FR-2.3 |
| `account_page(request)` | 已登入者以 `GET /account/` 查看自己的帳號資訊及登出按鈕。頁面無法更改身分。 | FR-1.3、EIR-2.3 |
| `logout_view(request)` | 已登入者以 `POST /logout/` 登出。 | FR-2.4、EIR-15.2 |
| `RegisterForm` | 檢查必填欄位、身分、密碼規則、確認密碼和帳號是否重複。 | FR-1.1～FR-1.7、NFR-SEC-01 |
| `LoginForm` | 接收帳號與密碼。登入和註冊頁的密碼欄位預設遮蔽，可切換顯示。 | FR-2.1、EIR-1.2、EIR-2.1 |

#### 4.1.4 Component Secure Design Description

| 安全需求 | 設計 |
| --- | --- |
| NFR-SEC-03 登入失敗訊息 | `login_view` 在「帳號不存在」與「密碼錯誤」時顯示完全相同的訊息，使用者無法判斷帳號是否存在 |
| 密碼儲存 | 密碼以雜湊儲存，不儲存明文，沿用 Django 預設（DD-6）；登入狀態兩週後逾期（EIR-15.2） |

密碼規則（NFR-SEC-01）與權限檢查（NFR-SEC-02）定義在 common，見 4.6.4。

#### 4.1.5 Component Interfaces Secure Design

N/A — 見 4.6.4。

#### 4.1.6 Software Requirements Mapping

| 需求 | 元件 | 設計 |
|---|---|---|
| FR-1.1～FR-1.3、EIR-1.1、EIR-1.2、EIR-1.4 | `RegisterForm`、`User`、帳號頁 | 註冊時選教師或學生，註冊後不能改。密碼預設遮蔽。 |
| FR-1.4～FR-1.7、EIR-1.3、NFR-SEC-01 | `RegisterForm`、`User.account`、`validate_password_rule` | 輸入有誤時在欄位旁顯示原因。資料庫限制帳號不得重複。 |
| FR-1.8、EIR-1.5 | `register` | 註冊成功後回到登入頁。 |
| FR-2.1～FR-2.3、EIR-2.1、EIR-2.2、EIR-2.4、NFR-SEC-03 | `LoginForm`、`login_view`、Django 驗證 | 帳密正確就進課程列表，驗證失敗一律顯示同一句錯誤訊息。 |
| FR-2.4、EIR-2.3、EIR-15.2 | `account_page`、`logout_view`、Django session | 帳號頁可以登出。登入狀態維持到登出或逾期。 |
| FR-2.5、NFR-SEC-02 | `LoginRequiredMiddleware` | 註冊和登入頁可以直接開啟，其餘頁面須先登入。 |

### 4.2 courses

#### 4.2.1 Component Design Description

`courses` 負責 SRS 第 2.3～2.5 節：建立與管理課程（FR-3）、以課碼加入與退出課程（FR-4）、課程成員（FR-5），也負責顯示課程頁（含公告列表）與課程列表。

**資料模型**（與類別圖 [R4] 一致）：

| Model | 欄位 | 規則 |
| --- | --- | --- |
| `Course` | `name`、`description`、`dept_code`、`course_code`、`code_suspended`、`teacher → User` | `course_code` 不重複（FR-3.5）；每門課程只有一位教師，即建立者（FR-3.6） |
| `Enrollment` | `student → User`、`course → Course`、`joined_at` | (student, course) 唯一（`UniqueConstraint`），同一學生在同一課程最多一筆；以課碼加入與教師手動加入都依此避免重複 |

**設計重點：**

- 學生與課程的關係以 `Enrollment` 表示。退出課程時只刪除 `Enrollment`；`Submission`、`Message` 連到 `User` 與課程，不連到 `Enrollment`，所以繳交與留言都會保留（FR-4.8）。
- 課碼由 `Course.generate_code(dept_code)` 產生，產生規則放在 model 而不是 view（4.2.2）。實際規則在 `courses/codes.py` 的 `generate_course_code(dept_code, is_taken, digits)`：亂數來源與「課碼是否已存在」的查詢都以參數傳入，不需資料庫就能測試（附錄 A #11）。`codes.py` 是 `courses` 唯一多出的檔案（DD-B 的例外）：它不 import Django，才能不經資料庫測試；附錄 A #7 拒絕的 `services.py` 沒有這個好處。
- 「課程成員」的定義集中在 `Course`：`is_taught_by(user)`（是否為該課程教師）、`has_member(user)`（教師或已加入的學生）、`current_students()`（目前修課學生）。`common/permissions.py` 的成員檢查與繳交狀況總表（DD-3）都使用這些方法，不各自查詢 `Enrollment`。
- 系統只提供教師手動加入學生（FR-5.3），不提供教師移除學生。
- 所有 view 都是函式寫法，權限檢查以 `common/permissions.py` 的裝飾器加在 view 上（4.6）。

**與其他模組的相依關係**（見模組架構圖 [R4]）：

| 相依對象 | 原因 |
| --- | --- |
| `accounts.User` | `Course.teacher`、`Enrollment.student` 參照使用者 |
| `common.permissions` | 所有 view 的身分與成員資格檢查 |
| `announcements.Announcement` | 課程頁需列出該課程的所有公告（FR-6.3、EIR-5.2） |

已知問題：`common` 與 `courses`、`announcements`、`board`、`assignments` 互相相依（各 app 的 view 使用 `common.permissions`，而 `permissions` 需要讀取各 app 的 model，檢查成員資格與資源是否屬於課程）；`courses ↔ announcements` 也互相相依（課程頁讀取公告，而公告屬於課程）。這不是 Python 的循環 import，程式可以正常執行，但模組之間的耦合偏高。Part B 的 AI 設計審查也指出此問題（附錄 A #5），團隊決定保留集中的權限設計（DD-A），理由見附錄 A。

#### 4.2.2 Workflows and Algorithms

**以課碼加入課程**（FR-4.1～FR-4.5）

![以課碼加入課程的循序圖](../uml/images/waterfall_join_course_sequence_uml.png)

原始檔：`uml/puml/join_course_sequence.puml`

學生在「管理課程」頁輸入課碼並送出後，系統依下列順序檢查，遇到第一個不符合的條件就停止，並在課碼輸入欄位旁顯示訊息（EIR-3.5）：

| 順序 | 檢查 | 不符合時 | 對應需求 |
| --- | --- | --- | --- |
| 1 | 使用者已登入 | 導向登入頁（LoginRequiredMiddleware） | FR-2.5 |
| 2 | 使用者身分為學生 | 導回課程列表（`student_required`） | FR-4.1 |
| 3 | 課碼存在 | 顯示「查無此課程」 | FR-4.3 |
| 4 | 學生尚未加入此課程 | 顯示「你已在此課程中」 | FR-4.5 |
| 5 | 課碼未被暫停 | 顯示「此課碼目前無法使用」 | FR-4.4 |
| — | 以上皆通過 | 建立 `Enrollment`，導回「管理課程」頁並顯示成功訊息，課程列入已加入課程 | FR-4.2、EIR-3.6 |

「學生尚未加入」排在「課碼未被暫停」之前：已加入的學生輸入已暫停的課碼時，應顯示「你已在此課程中」，而不是「此課碼目前無法使用」，以免學生誤以為自己無法進入課程。

第 3～5 項由 `JoinForm` 檢查，view 只在表單合法時建立 `Enrollment`。

**產生課碼**（FR-3.4、FR-3.5）：`Course.generate_code(dept_code)`

`Course.generate_code(dept_code)` 呼叫 `generate_course_code(dept_code, is_taken=lambda c: Course.objects.filter(course_code=c).exists())`。

```text
重複執行：
    code = dept_code + 7 位隨機數字（0000000～9999999，不足 7 位補 0）
    如果沒有任何 Course 的 course_code 等於 code：
        回傳 code
```

資料庫的 `course_code` 另設唯一限制，作為第二層保護。課碼共有 10^7 種可能，以課程數量來看重複機率極低，迴圈通常一次就結束。

**教師手動加入學生**（FR-5.3～FR-5.5）：`AddStudentForm` 依序檢查「帳號存在」、「該帳號為學生」（FR-5.4），以及「學生尚未在課程中」（FR-5.5，顯示「此學生已在課程中」），通過後建立 `Enrollment`。

**退出課程**（FR-4.6、FR-4.8）：學生在「管理課程」頁按下退出，確認對話框說明已繳交的作業與已發表的留言會保留（EIR-12.1、EIR-12.2），確認後只刪除該筆 `Enrollment`。

#### 4.2.3 Component Interfaces

**View**（所有 view 都需要登入，由 LoginRequiredMiddleware 檢查；會變更資料的操作只接受 POST）：

| View | 網址 | 方法 | 權限 | 輸入 | 成功時 | 對應需求 |
| --- | --- | --- | --- | --- | --- | --- |
| `course_list(request)` | `/` | GET | 已登入 | — | 顯示使用者所屬課程的名稱與課碼 | FR-3.9、EIR-3.1 |
| `create_course(request)` | `/courses/new/` | GET、POST | `teacher_required` | `CourseCreateForm` | 建立課程並顯示產生的課碼 | FR-3.1～FR-3.4、EIR-4.3 |
| `course_page(request, course_id)` | `/courses/<id>/` | GET | `member_required` | — | 顯示課程資訊、課碼、所有公告；只向該課程教師顯示課碼狀態與「課程設定」入口 | FR-3.10、FR-3.11、FR-6.3、EIR-5.1～EIR-5.4 |
| `course_settings(request, course_id)` | `/courses/<id>/settings/` | GET、POST | `course_teacher_required` | `CourseSettingsForm`（名稱、說明）、暫停／恢復課碼 | 儲存後回到課程頁 | FR-3.7、FR-3.8 |
| `manage_courses(request)` | `/courses/manage/` | GET | `student_required` | — | 顯示課碼輸入欄位與已加入課程（含退出按鈕） | EIR-3.4 |
| `join_course(request)` | `/courses/manage/join/` | POST | `student_required` | `JoinForm`（課碼） | 建立 `Enrollment`，導回「管理課程」頁（`/courses/manage/`）並顯示成功訊息 | FR-4.1～FR-4.5、EIR-3.6 |
| `withdraw(request, course_id)` | `/courses/<id>/withdraw/` | POST | `student_required`、`member_required` | — | 刪除 `Enrollment`，回到「管理課程」頁 | FR-4.6、FR-4.8 |
| `member_list(request, course_id)` | `/courses/<id>/members/` | GET | `member_required` | — | 顯示成員的姓名、帳號、身分；只向該課程教師顯示「新增學生」 | FR-5.1、FR-5.2、EIR-6.1、EIR-6.2 |
| `add_student(request, course_id)` | `/courses/<id>/members/add/` | GET、POST | `course_teacher_required` | `AddStudentForm`（學生帳號） | 建立 `Enrollment`，回到成員名單 | FR-5.3～FR-5.5 |

**Form：**

| Form | 欄位 | 非欄位輸入 | 檢查 | 對應需求 |
| --- | --- | --- | --- | --- |
| `CourseCreateForm` | 課程名稱、課程說明、系所代碼 | — | 系所代碼為 2 個大寫英文字母 | FR-3.2、FR-3.3 |
| `CourseSettingsForm` | 課程名稱、課程說明 | — | 不包含系所代碼，編輯課程時無法修改系所代碼與課碼 | FR-3.7 |
| `JoinForm` | 課碼 | 目前登入的 `user`，用來檢查學生是否已加入 | 課碼存在、學生尚未加入、未暫停 | FR-4.3～FR-4.5 |
| `AddStudentForm` | 學生帳號 | 目前的 `course`，用來檢查學生是否已在課程中 | 帳號存在且為學生、學生尚未在課程中 | FR-5.4、FR-5.5 |

非欄位輸入不是畫面上的欄位，由 view 建立 Form 時傳入，例如 `JoinForm(request.POST, user=request.user)`、`AddStudentForm(request.POST, course=course)`。

**Model 方法：**

| 方法 | 輸入 | 輸出 | 對應需求 |
| --- | --- | --- | --- |
| `Course.generate_code(dept_code)` | 2 個大寫英文字母的系所代碼 | 不重複的課碼字串，例如 `CS1234567` | FR-3.4、FR-3.5 |

**錯誤處理：**

- 表單輸入不合法：重新顯示表單，在欄位旁以繁體中文文字顯示原因（EIR-3.5、EIR-4.2、EIR-6.3、EIR-12.4）；有錯誤的欄位另以紅色邊框標示（系所代碼依 EIR-4.2；其他欄位為求畫面一致，也以 `FieldErrorMixin` 標示，見 4.6.1）。
- 沒有權限或資料不存在：不顯示錯誤頁，依 DD-9 導回：不是課程成員，或課程、資料不存在時，導回課程列表；是課程成員但沒有權限時，導回該課程的課程頁（4.6.2）。

**效能：** SRS 未設定回應時間與同時使用人數（SRS 4.8），本模組沒有效能要求。

**使用的 SOUP：** Django 的 ORM、表單驗證、網址對應與範本（第 5 章）。

#### 4.2.4 Component Secure Design Description

N/A — 本模組的權限檢查由 `common/permissions.py` 的裝飾器負責，見 4.6.4。

#### 4.2.5 Component Interfaces Secure Design

N/A — 見 4.6.4。

#### 4.2.6 Software Requirements Mapping

| Requirement | Component | Comment |
| --- | --- | --- |
| FR-3.1 | `create_course`、`teacher_required` | 只有教師能建立課程 |
| FR-3.2、FR-3.3 | `CourseCreateForm` | 欄位與系所代碼格式 |
| FR-3.4、FR-3.5 | `Course.generate_code()`、`course_code` 唯一限制 | 產生不重複的課碼 |
| FR-3.6 | `Course.teacher` | 一門課程一位教師 |
| FR-3.7、FR-3.8 | `course_settings`、`CourseSettingsForm`、`course_teacher_required` | 編輯名稱與說明、暫停／恢復課碼 |
| FR-3.9 | `course_list` | 教師看到自己建立的課程，學生看到已加入的課程 |
| FR-3.10、FR-3.11 | `course_page` | 課碼向所有成員顯示，課碼狀態只向教師顯示 |
| FR-4.1、FR-4.2 | `join_course`、`student_required`、`Enrollment` | 課碼正確即直接加入 |
| FR-4.3～FR-4.5 | `JoinForm` | 三種失敗訊息 |
| FR-4.6、FR-4.8 | `withdraw` | 只刪除 `Enrollment` |
| FR-4.7 | `member_required` | 只有課程成員能進入課程頁面 |
| FR-5.1、FR-5.2 | `member_list` | 成員名單 |
| FR-5.3～FR-5.5 | `add_student`、`AddStudentForm` | 教師手動加入學生 |
| FR-6.3 | `course_page` | 課程頁列出所有公告 |
| NFR-SEC-02 | 所有 view 上的 `common.permissions` 裝飾器 | 安全相關需求，見 4.6.6 |

### 4.3 announcements

#### 4.3.1 Component Design Description

公告模組處理新增、編輯和刪除。每筆 `Announcement` 屬於一門課程，記錄 `course`、`title`、`body` 和發布時間 `created_at`。公告列表在 `courses.course_page` 顯示。修改公告前，`common.permissions` 會確認操作者的權限，也會檢查公告是否屬於網址中的課程。

#### 4.3.2 Workflows and Algorithms

該課程的教師填好標題和內容，按「發布」，`create_announcement` 檢查權限和表單後，把公告存到這門課程。編輯時依課程和公告編號找出原公告，表單通過檢查才儲存。刪除前會跳出確認視窗。按取消就保留原公告。按確認後，伺服器再檢查教師權限與公告歸屬，通過才刪除。

課程成員在課程頁可以看到該課程的所有公告，依 `created_at` 由新到舊排列。只有該課程教師會看到發布、編輯和刪除按鈕。公告只顯示在課程頁，系統不另外寄信、簡訊或推播。

#### 4.3.3 Component Interfaces

| 介面 | 輸入與行為 | 對應需求 |
|---|---|---|
| `create_announcement(request, course_id)` | 該課程教師以 `GET` 開啟表單，用 `POST` 送出標題和內容。表單通過檢查就建立公告。 | FR-6.1、FR-6.4、EIR-7.2 |
| `edit_announcement(request, course_id, announcement_id)` | 該課程教師以 `GET` 查看原公告，用 `POST` 儲存修改。公告須屬於這門課程。 | FR-6.2、FR-6.4、EIR-7.2 |
| `delete_announcement(request, course_id, announcement_id)` | 該課程教師確認後，以 `POST` 刪除這門課程的公告。 | FR-6.2、FR-6.4、EIR-12.1、EIR-12.2 |
| `courses.course_page(request, course_id)` | 課程成員以 `GET` 查看全部公告，由新到舊排列。 | FR-6.3、EIR-5.2、EIR-7.1 |

新增、編輯和刪除的網址都在 `/courses/<id>/announcements/...` 下，見架構文件第 3.1 節。表單有誤就顯示原因，原資料保留。權限不足或公告屬於其他課程時，依 4.6.2 導回。

#### 4.3.4 Component Secure Design Description

N/A — 本模組的權限檢查由 `common/permissions.py` 的裝飾器負責，見 4.6.4。

#### 4.3.5 Component Interfaces Secure Design

N/A — 見 4.6.4。

#### 4.3.6 Software Requirements Mapping

| 需求 | 元件 | 設計 |
|---|---|---|
| FR-6.1、FR-6.2、FR-6.4、EIR-7.2、NFR-SEC-02 | 公告寫入 views、`course_teacher_required` | 只有該課程教師能發布、編輯和刪除公告。 |
| FR-6.3、EIR-5.2、EIR-7.1、EIR-15.5 | `courses.course_page`、`Announcement.created_at` | 課程頁列出全部公告，由新到舊排列，不另外通知。 |
| EIR-12.1、EIR-12.2 | 共用確認對話框、`delete_announcement` | 確認才刪除。取消時保留原公告。 |

### 4.4 board

#### 4.4.1 Component Design Description

每門課程有一個留言板。`Message` 記錄課程 `course`、作者 `author`、內容 `body` 和發表時間 `created_at`。作者對應 `accounts.User`，課程對應 `courses.Course`。留言只排一層，沒有回覆串。學生退出課程後，之前發的留言仍留在課程裡（FR-4.8）。

#### 4.4.2 Workflows and Algorithms

`board_page` 先檢查使用者是否為課程成員，再把該課程的留言由舊到新列出。每則顯示作者和時間。成員輸入內容後按「送出」，`post_message` 用目前登入的帳號當作者，並把留言存到已通過權限檢查的課程。

只有仍在課程內的留言作者能編輯自己的留言。`edit_message` 也會確認留言屬於該課程。刪除按鈕會顯示給仍在課程內的留言作者與該課程教師。使用者按下確認後，`delete_message` 先檢查成員資格，再檢查是否為作者或該課程教師。退出課程的學生不能再刪除原本的留言。該課程教師仍可刪除他人的留言，但不能替對方編輯。

#### 4.4.3 Component Interfaces

| 介面 | 輸入與行為 | 對應需求 |
|---|---|---|
| `board_page(request, course_id)` | 課程成員以 `GET` 查看留言、作者與發布時間。 | FR-7.1、FR-7.3、EIR-8.1、EIR-8.2 |
| `post_message(request, course_id)` | 課程成員以 `POST` 送出內容。伺服器指定課程與作者並建立留言。 | FR-7.2、EIR-8.4 |
| `edit_message(request, course_id, message_id)` | `GET` 顯示編輯內容，`POST` 儲存。須同時是課程成員及該留言作者。 | FR-7.4、EIR-8.3、EIR-8.4 |
| `delete_message(request, course_id, message_id)` | 確認後以 `POST` 刪除留言。須通過 `member_required` 和 `message_author_or_course_teacher_required`，亦即操作者仍是課程成員，且為留言作者或該課程教師。 | FR-4.7、FR-7.4、FR-7.5、EIR-8.3、EIR-12.1、EIR-12.2、NFR-SEC-02 |

留言板的網址在 `/courses/<id>/board/...` 下。權限或課程歸屬不符時，依 4.6.2 導回。表單有誤時顯示原因，原留言保留。

#### 4.4.4 Component Secure Design Description

N/A — 本模組的權限檢查由 `common/permissions.py` 的裝飾器負責，見 4.6.4。

#### 4.4.5 Component Interfaces Secure Design

N/A — 見 4.6.4。

#### 4.4.6 Software Requirements Mapping

| 需求 | 元件 | 設計 |
|---|---|---|
| FR-7.1～FR-7.3、EIR-8.1、EIR-8.2、EIR-8.4 | `Message`、`board_page`、`post_message` | 成員可發表留言，列表依時間正序呈現，顯示作者與時間。 |
| FR-4.7、FR-7.4、FR-7.5、EIR-8.3、NFR-SEC-02 | `edit_message`、`delete_message`、`common.permissions` | 編輯和刪除都要先確認成員資格。成員中的作者可編輯自己的留言。作者或該課程教師可刪除。 |
| EIR-12.1、EIR-12.2 | 共用確認對話框、`delete_message` | 確認才刪除。 |
| FR-4.8 | `Message.author`、`Message.course` | 退出課程後保留留言。 |

### 4.5 assignments

#### 4.5.1 Component Design Description

教師在作業模組建立作業、批改和發布成績。學生也在這裡繳交，之後可查看繳交狀態。`Assignment` 記錄所屬課程、標題、說明、截止時間、滿分、選填的附件和成績發布狀態。`Submission` 記錄作業、學生、繳交時間、兩種檔名、分數和評語。資料庫限制 `(assignment, student)` 不得重複，所以每位學生每份作業最多一筆繳交。還沒評分時，分數欄為空值。

作業和繳交紀錄分別連到 `courses.Course` 與 `accounts.User`。權限檢查和 PDF 驗證交給 `common`。資料庫記錄原始檔名與儲存檔名，檔案存於伺服器。學生退出課程後，原本的繳交仍會保留。

#### 4.5.2 Workflows and Algorithms

**建立與瀏覽。** 該課程的教師用 `AssignmentForm` 填寫標題、說明、截止時間和滿分。編輯作業時，新的滿分不得低於該作業已給的最高分（DD-10），否則拒絕儲存並在滿分欄旁顯示原因。題目檔可以不附（DD-4）。有上傳時，只接受一個不超過 10 MB 的 PDF。課程成員可以看作業列表和詳情，有附件時才會看到下載按鈕。

**繳交與重繳。** 已登入的修課學生用 `SubmissionForm` 上傳作業。伺服器先確認學生有修這門課，也確認作業屬於該課程，再用 `validate_pdf` 檢查檔案。檔案有誤時在上傳欄位旁顯示原因，原有紀錄保留。第一次繳交時，系統用隨機檔名存檔並建立紀錄。

重繳會先跳出確認視窗。取消就保留原繳交。確認後先存新檔，再更新同一筆紀錄的檔名和繳交時間，最後刪除舊檔。已經評分的作業也能重繳，原分數與評語保留（DD-1）。

**遲交。** 超過截止時間仍可繳交。學生和教師看到的標記都用 `submitted_at > assignment.due_at` 判斷，剛好在截止時間送出不算遲交。老師如果修改截止時間，畫面就依新的時間判斷（DD-2）。

![繳交作業循序圖](../uml/images/waterfall_submit_assignment_sequence_uml.png)

原始檔 `uml/puml/submit_assignment_sequence.puml`。

**批改與成績。** 教師的繳交總表只列目前的課程成員（DD-3）。表內顯示繳交、遲交和分數，還沒給分就顯示「未評分」。教師可下載繳交檔，並用 `GradeForm` 填分數和評語。分數超過滿分或低於 0 時，錯誤原因顯示在分數欄旁。分數範圍由 `Submission.record_grade(score, comment)` 檢查：`GradeForm` 驗證時呼叫它，其他寫入分數的程式也只透過它，不直接設定 `score`。教師確認發布後，學生才能看到自己的分數、滿分和評語。發布後改分數或評語，學生頁會直接顯示新內容。

**刪除。** 刪除前，視窗會提醒教師，繳交檔案、分數和評語也會一起刪除。該課程的教師確認後，系統才刪除作業、繳交紀錄與相關檔案。

#### 4.5.3 Component Interfaces

| 介面 | 輸入與行為 | 對應需求 |
|---|---|---|
| `assignment_list(request, course_id)`、`assignment_detail(request, course_id, assignment_id)` | 課程成員以 `GET` 查看作業。學生詳情頁顯示自己的繳交狀態，成績以 `Submission.published_grade()` 取得，未發布時顯示「成績尚未發布」。 | FR-8.3、FR-8.10、EIR-9.1、EIR-9.2 |
| `create_assignment(request, course_id)`、`edit_assignment(request, course_id, assignment_id)` | 該課程教師以 `GET` 開啟 `AssignmentForm`，`POST` 驗證並寫入資料。 | FR-8.1、FR-8.2、EIR-9.3 |
| `delete_assignment(request, course_id, assignment_id)` | 該課程教師確認後以 `POST` 刪除作業、繳交資料與相關檔案。 | FR-8.2、FR-8.15、EIR-12.1、EIR-12.2 |
| `download_attachment(request, course_id, assignment_id)` | 課程成員以 `GET` 下載存在的題目檔。 | FR-8.3、EIR-9.2 |
| `submit(request, course_id, assignment_id)` | `POST /courses/<id>/assignments/<id>/submit/`。修課學生送出 PDF，驗證後新增或更新自己的繳交。 | FR-8.4～FR-8.6、EIR-10.1、EIR-10.2 |
| `download_submission(request, course_id, assignment_id, submission_id)` | 該課程教師以 `GET` 下載指定作業的繳交檔案。 | FR-8.7、EIR-11.2 |
| `status_table(request, course_id, assignment_id)` | 該課程教師以 `GET` 查看目前成員的繳交、遲交和評分狀態。 | FR-8.11、EIR-11.1 |
| `grade(request, course_id, assignment_id, submission_id)` | 該課程教師以 `POST` 送出 `GradeForm`。驗證分數後儲存分數與評語。 | FR-8.8、FR-8.9、FR-8.14、EIR-11.2、EIR-11.3 |
| `publish_grades(request, course_id, assignment_id)` | 該課程教師確認後以 `POST` 更新發布狀態，學生端才顯示成績。 | FR-8.10、EIR-10.3、EIR-11.4 |
| `AssignmentForm`、`SubmissionForm`、`GradeForm` | 分別驗證作業欄位與選填附件、必填繳交檔案、0 到該作業滿分的分數及評語輸入。 | FR-8.1、FR-8.4、FR-8.8、FR-8.9、FR-8.12、FR-8.13 |

伺服器會檢查登入狀態、操作者身分和課程資格，也會確認作業和繳交紀錄屬於網址指定的課程。檢查不符時依 4.6.2 導回。檔案或分數有誤，就在對應的欄位旁顯示原因。

#### 4.5.4 Component Secure Design Description

依 [R2] 第 6 章：

| 安全需求 | 設計 |
| --- | --- |
| FR-8.12、FR-8.13 檔案格式與大小 | 由 `common` 的 `validate_pdf()` 檢查，見 4.6.4 |
| 檔案儲存 | 上傳的檔案以隨機檔名儲存在 `src/uploads/`，另外記錄原始檔名（`storedName`、`originalName`），避免檔名衝突與被猜測 |
| 檔案不直接公開 | 上傳資料夾沒有對外網址，不能以網址直接開啟檔案 |
| NFR-SEC-02 下載 | 下載一律經過 view，通過權限檢查後才傳送檔案，並以原始檔名下載 |

#### 4.5.5 Component Interfaces Secure Design

N/A — 見 4.6.4。

#### 4.5.6 Software Requirements Mapping

| 需求 | 元件 | 設計 |
|---|---|---|
| FR-8.1、FR-8.2、EIR-9.3 | `AssignmentForm`、作業管理 views | 該課程教師能建立、編輯與刪除。 |
| FR-8.3、EIR-9.1、EIR-9.2 | `assignment_list`、`assignment_detail`、`download_attachment` | 成員可查看作業，有附件時能下載。 |
| FR-8.4～FR-8.6、EIR-10.1、EIR-10.2 | `submit`、`SubmissionForm`、`Submission.is_late` | 驗證學生上傳，重繳更新同一筆紀錄，依當前截止時間顯示遲交。 |
| FR-8.7、EIR-11.2、EIR-14.2、EIR-15.3 | `download_submission`、檔案儲存 | 經權限檢查後以原始檔名提供下載。 |
| FR-8.8、FR-8.9、FR-8.14、EIR-10.3、EIR-11.2、EIR-11.3 | `grade`、`GradeForm`、`Submission.record_grade`、`assignment_detail` | 檢查分數範圍。發布後的修改立即顯示。 |
| FR-8.10、EIR-10.3、EIR-11.4 | `publish_grades`、`Assignment.grades_published`、`Submission.published_grade` | 教師確認發布後，學生才看到自己的分數與評語。 |
| FR-8.11、EIR-11.1 | `status_table`、`Submission.is_late` | 按目前課程成員列出繳交、遲交、分數和未評分狀態。 |
| FR-8.12、FR-8.13、EIR-9.4、NFR-SEC-02 | `AssignmentForm`、`SubmissionForm`、`validate_pdf`、`common.permissions` | 檢查附件或繳交檔案格式與大小，並驗證操作權限。 |
| FR-8.15、EIR-12.1、EIR-12.2 | `delete_assignment`、共用確認對話框 | 刪除作業、重繳覆蓋與發布要先確認。刪除作業時清除繳交檔案與評分。 |

### 4.6 common

#### 4.6.1 Component Design Description

`common` 是各功能模組共用的模組，不對應單一核心功能，也沒有自己的資料模型。它集中了會被多個模組重複使用的檢查與表單行為，讓同一條規則只寫在一個地方：

| 子模組 | 內容 | 使用者 | 對應需求 |
| --- | --- | --- | --- |
| `permissions.py` | 身分、課程成員資格、課程教師、留言作者的檢查函式與裝飾器 | `courses`、`announcements`、`board`、`assignments` 的 view | NFR-SEC-02 |
| PDF 檢查 | `validate_pdf(file)` | `assignments` 的 `AssignmentForm`（有上傳附件時）、`SubmissionForm` | FR-8.12、FR-8.13 |
| 密碼規則 | `validate_password_rule(password)` | `accounts` 的 `RegisterForm` | NFR-SEC-01 |
| `forms.py` | `FieldErrorMixin`：驗證失敗的欄位加上 `field-error` class，以紅色邊框標示 | `accounts` 的 `RegisterForm`、`courses` 的 4 個表單、`announcements` 的 `AnnouncementForm`、`assignments` 的 3 個表單 | EIR-1.3、EIR-4.2 |

**登入檢查不在 `common`**：「是否已登入」使用 Django 內建的 LoginRequiredMiddleware，在專案設定中統一開啟，註冊頁與登入頁例外（FR-2.5）。`common/permissions.py` 只負責登入以外的權限檢查。

**`FieldErrorMixin`：** 原本四個 app 的 `forms.py` 各自寫了相同的邏輯，重構時抽到 `common/forms.py`（#30）。使用時須放在 `forms.Form`／`forms.ModelForm` 之前繼承，否則不會執行。`LoginForm` 不使用，因為登入失敗時不個別標示欄位（EIR-2.2）；`board` 的 `MessageForm` 也不使用。

**與其他模組的相依關係：** `permissions.py` 需要讀取 `accounts.User` 的身分、`courses` 的 `Course`、`Enrollment`（成員資格），以及 `announcements.Announcement`、`board.Message`、`assignments.Assignment`、`Submission`（檢查資源是否屬於課程、留言作者），因此和 `courses`、`announcements`、`board`、`assignments` 互相相依（見模組架構圖 [R4] 與 4.2.1 的已知問題）。`forms.py` 不匯入任何 app，沒有增加新的互相相依。

#### 4.6.2 Workflows and Algorithms

**權限檢查流程**（見請求流程圖 [R4]）：每個加上裝飾器的 view，在執行前依序檢查下列項目，遇到第一個不符合的項目就停止並導回，不顯示錯誤頁也不顯示訊息（DD-9）：

| 順序 | 檢查 | 不符合時 |
| --- | --- | --- |
| 1 | 已登入（LoginRequiredMiddleware） | 導向登入頁（FR-2.5） |
| 2 | 網址中的課程與資料（公告、留言、作業、繳交）存在 | 導回課程列表 |
| 3 | 身分（教師／學生）、課程成員資格、課程教師、留言作者，依裝飾器而定 | 不是課程成員：導回課程列表；是課程成員但沒有權限：導回該課程的課程頁 |
| 4 | 網址中的公告、留言、作業、繳交屬於網址中的課程；繳交另須屬於網址中的作業 | 導回該課程的課程頁（不是成員則導回課程列表） |

第 2、4 項只適用於網址包含課程編號的請求（使用 `member_required`、`course_teacher_required`、`message_author_required`、`message_author_or_course_teacher_required`）；網址沒有課程編號的請求（使用 `teacher_required`、`student_required`）只檢查第 1、3 項。

例外：`withdraw` 與 `submit` 先套用 `student_required`，再套用 `member_required`。課程教師送出這兩個請求時，會先被 `student_required` 導回課程列表，不是導回該課程的課程頁。學生仍依上表檢查。保留此行為：程式符合 4.2.3 的裝飾器順序；教師的頁面沒有這兩個按鈕，只有自行送出請求才會發生，而且操作仍會被拒絕，不影響 NFR-SEC-02。

網址本身不存在時，Django 在網址解析時就回傳 404，不會進入上表的檢查；`handler404` 指向導回課程列表的 view（DD-9）。Django 只在 `DEBUG = False` 時使用 `handler404`；目前 `settings.py` 為開發設定 `DEBUG = True`，網址不存在時會顯示 Django 的除錯頁面。

第 4 項防止使用者修改網址中的編號，存取或繳交到其他課程的資料。即使頁面已隱藏某個按鈕，伺服器仍會再檢查一次（NFR-SEC-02）。

**PDF 檢查：** `validate_pdf(file)`

```text
如果副檔名（不分大小寫）不是 .pdf：拋出錯誤「只接受 PDF 檔案」
如果檔案大小超過 10 MB：拋出錯誤「檔案不可超過 10 MB」
```

依 DD-8，以副檔名判斷是否為 PDF。

**密碼規則：** `validate_password_rule(password)`

```text
如果長度少於 8 個字元：拋出錯誤
如果沒有同時包含英文字母與數字：拋出錯誤
```

依 DD-5，只使用 NFR-SEC-01 的規則，並關閉 Django 預設的其他密碼規則，以免拒絕 SRS 允許的密碼。

#### 4.6.3 Component Interfaces

**權限檢查函式：**

| 函式 | 輸入 | 輸出 |
| --- | --- | --- |
| `is_teacher(user)` | `User` | `bool`：身分是否為教師 |
| `is_course_teacher(user, course)` | `User`、`Course` | `bool`：是否為該課程的教師 |
| `is_member(user, course)` | `User`、`Course` | `bool`：是否為該課程的成員（該課程的教師，或已加入的學生） |

**裝飾器**（加在 view 上，從網址參數取得課程與資料）：

| 裝飾器 | 允許 | 不符合時 | 對應需求 |
| --- | --- | --- | --- |
| `teacher_required` | 身分為教師 | 導回課程列表 | FR-3.1 |
| `student_required` | 身分為學生 | 導回課程列表 | FR-4.1、FR-8.4 |
| `member_required` | 該課程的成員 | 導回課程列表 | FR-4.7 |
| `course_teacher_required` | 該課程的教師 | 導回該課程的課程頁 | FR-3.6～FR-3.8、FR-5.3、FR-6.x、FR-7.5、FR-8.x |
| `message_author_required` | 留言作者 | 導回該課程的課程頁 | FR-7.4 |
| `message_author_or_course_teacher_required` | 留言作者或該課程的教師，其一即可 | 導回該課程的課程頁 | FR-7.4、FR-7.5 |

多個裝飾器疊加時，每個檢查都要通過。`edit_message` 使用 `member_required` 與 `message_author_required`，所以只有仍在課程內的作者能編輯。`delete_message` 先用 `member_required` 確認成員資格，再用 `message_author_or_course_teacher_required` 檢查操作者是否為留言作者或該課程教師。作者和教師符合其中一項即可，但仍須通過成員資格檢查。

**驗證函式**（不合法時拋出 Django 的 `ValidationError`，由呼叫的 form 顯示在欄位旁）：

| 函式 | 輸入 | 輸出 | 對應需求 |
| --- | --- | --- | --- |
| `validate_pdf(file)` | 上傳的檔案 | 無；不合法時拋出錯誤 | FR-8.12、FR-8.13、EIR-9.4 |
| `validate_password_rule(password)` | 密碼字串 | 無；不合法時拋出錯誤 | NFR-SEC-01 |

**表單 mixin**（各 app 的 form 繼承使用）：

| 類別 | 使用方式 | 行為 | 對應需求 |
| --- | --- | --- | --- |
| `FieldErrorMixin` | 放在 `forms.Form`／`forms.ModelForm` 之前繼承 | 驗證後，在有錯誤的欄位加上 `field-error` class；保留 widget 原有的 class，不重複加入 | EIR-1.3、EIR-4.2 |

**錯誤處理：** 權限不符時以導回處理，不拋出錯誤（DD-9）；驗證函式以 `ValidationError` 回報，錯誤訊息為繁體中文（EIR-12.4）。

**效能：** SRS 未設定效能要求（SRS 4.8）。

**使用的 SOUP：** Django 的 `ValidationError`、裝飾器所用的 `redirect`，以及 LoginRequiredMiddleware（第 5 章）。

#### 4.6.4 Component Secure Design Description

`common` 是系統安全需求的集中實作點：

| 安全需求 | 設計 |
| --- | --- |
| NFR-SEC-02 權限檢查 | 所有受限制的操作都在伺服器端以裝飾器檢查，不依賴頁面是否顯示按鈕；權限規則只寫在 `permissions.py`，修改時不需逐一修改 view |
| NFR-SEC-02 網址竄改 | 裝飾器檢查網址中的公告、留言、作業、繳交是否屬於網址中的課程，繳交是否屬於網址中的作業（4.6.2 第 4 項） |
| NFR-SEC-01 密碼規則 | `validate_password_rule()` 只在一處定義，`RegisterForm` 呼叫（DD-5） |
| FR-8.12、FR-8.13 上傳檔案 | `validate_pdf()` 只在一處定義，`AssignmentForm`（有上傳附件時）與 `SubmissionForm` 呼叫（DD-4、DD-8）；檔案以隨機檔名儲存、不直接公開，下載一律經過權限檢查（[R2] 第 6 章，見 4.5.4） |
| 會變更資料的操作 | 刪除、退出、發布成績等只接受 POST，不能只靠開啟網址執行 |

NFR-SEC-03（登入失敗訊息不透露帳號是否存在）由 `accounts` 的 `login_view` 實作，見 4.1.4。密碼雜湊與登入逾期沿用 Django 預設（DD-6）。

#### 4.6.5 Component Interfaces Secure Design

N/A — `common` 的函式只供系統內的 view 與 form 呼叫，不直接對外；對外 HTTP 介面的權限設計見 4.6.4。

#### 4.6.6 Software Requirements Mapping

| Requirement | Component | Comment |
| --- | --- | --- |
| FR-2.5 | LoginRequiredMiddleware（專案設定） | 註冊頁、登入頁除外；不屬於 `common`，列出以完整呈現權限檢查 |
| NFR-SEC-01 | `validate_password_rule()` | 由 `accounts.RegisterForm` 呼叫 |
| NFR-SEC-02 | `permissions.py` 的所有裝飾器 | 身分、成員資格、課程教師、留言作者、資料歸屬 |
| FR-3.1 | `teacher_required` | 只有教師能建立課程 |
| FR-4.1、FR-8.4 | `student_required` | 只有學生能加入課程、繳交作業 |
| FR-4.7 | `member_required` | 只有課程成員能進入課程頁面 |
| FR-7.4 | `message_author_required` | 只有作者能編輯自己的留言 |
| FR-4.7、FR-7.4、FR-7.5、NFR-SEC-02 | `member_required`、`message_author_or_course_teacher_required` | 刪除者須仍是課程成員，而且是留言作者或該課程教師 |
| FR-8.12、FR-8.13 | `validate_pdf()` | 由 `assignments.AssignmentForm`（有上傳附件時）與 `SubmissionForm` 呼叫 |
| EIR-1.3、EIR-4.2 | `FieldErrorMixin` | 由 `accounts`、`courses`、`announcements`、`assignments` 的 form 繼承 |

---

## 5. SOUP Identification

SOUP（Software of Unknown Provenance）指本系統使用、但不是由團隊開發的軟體。Mini Moodle 只使用下列 SOUP，不使用其他第三方套件或前端框架（[R2] 第 1 章）。

| SOUP | 版本 | 下載網址 | 授權 | 用途與需求對應 |
| --- | --- | --- | --- | --- |
| Python | 3.12 | <https://www.python.org/> | PSF License | 程式語言與執行環境 |
| Django | 5.2 LTS | <https://www.djangoproject.com/> | BSD-3-Clause | 網址對應、view、範本、表單驗證、ORM、檔案上傳；LoginRequiredMiddleware（FR-2.5）；使用者驗證、密碼雜湊與登入狀態（FR-2.x、EIR-15.2、DD-6） |
| SQLite | Python 3.12 內建版本 | <https://www.sqlite.org/> | Public Domain | 資料庫（EIR-14.1） |

**由 SOUP 實作的需求：**

| Requirement | SOUP | 說明 |
| --- | --- | --- |
| FR-2.5 | Django LoginRequiredMiddleware | 未登入時導向登入頁 |
| EIR-14.1 | SQLite（透過 Django ORM） | 儲存使用者、課程、公告、留言、作業與成績 |
| EIR-15.2 | Django 的 session | 維持登入狀態，兩週後逾期（DD-6） |

`src/` 建立後，實際版本以 `src/requirements.txt` 為準；若新增套件，須同步更新本章。

---

## 6. Critical Requirements

N/A — 範本將本章列為選填（OPTIONAL），用於 SRS 中標示為關鍵（critical）或經風險分析新增的需求。SRS v1.0 只以 High／Medium／Low 標示優先度，沒有標示關鍵需求，Mini Moodle 也沒有進行醫療器材的風險分析。安全相關需求（NFR-SEC-01、NFR-SEC-02）與元件的對應見 4.6.6。

---

## Appendix A Design-review Log

審查對象為設計 v1（PR #8 合併前 `main` 上的 `docs/architecture.md`、`docs/SRS.md`、`uml/puml/class.puml`、`uml/puml/architecture.puml`）。AI 只擔任審查者：每條建議都由團隊決定接受或拒絕，接受的修改已反映在本文件與 [R2]～[R4]（設計 v2）。審查 prompt 與 AI 完整回覆見附錄 B；原始紀錄在 `ai-log/hw5-design-review-log.md`。

統計：共 12 條建議，接受 6 條、拒絕 6 條；已實作並執行單元測試 1 條（#11）。

### A.1 Review Log

| # | Agent suggestion | Principle | Decision | Reason | Evidence |
|---|---|---|---|---|---|
| 1 | 學生端只拿到受限的 `StudentSubmissionView`，發布前看不到分數與評語 | Information hiding、ISP | Accept（簡化） | FR-8.10 外洩成績是實際風險；不另外建 dataclass，改在 `Submission` 加一個方法，只在成績已發布時回傳分數與評語，學生頁一律用這個方法（KISS） | class.puml 的 Submission 補上 `published_grade()`；architecture.md §4；SDS 4.5 |
| 2 | 檢查「繳交屬於網址中的作業」，不只檢查屬於課程 | Information hiding、OCP | Accept | 指出 architecture.md §5 的漏洞：同課程內換掉網址中的作業編號就能通過檢查。不新增 `queries.py`，在 §5 歸屬檢查加上「繳交屬於網址中的作業」，查詢時一併篩選 `assignment_id` | architecture.md §5、SDS 4.6.2 第 4 項與 4.6.4；module-list.md 的 permissions |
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

### A.2 已實作的變更（#11）

- 程式：`src/courses/codes.py` 的 `generate_course_code(dept_code, is_taken, digits)`；`Course.generate_code()` 呼叫它（4.2.2）
- 測試：`src/tests/test_course_codes.py`（期末專案起移至 `src/tests/agent/test_course_codes.py`）
  - `test_collision_regenerates_code`：第一次產生的課碼已存在時，回傳第二次產生的課碼
  - `test_code_format_is_dept_code_plus_7_digits`：格式為系所代碼 + 7 位數字
  - `test_random_digits_pads_with_leading_zeros`：亂數很小時補 0 到 7 位
- 執行：在 `src/` 執行 `python -m pytest -v`，3 項通過（commit `e3b8fea`）

![#11 單元測試執行結果](../ai-log/hw5-pytest-run.png)

## Appendix B AI Review Prompts and Output

審查工具：Claude（Claude Sonnet 5.5）；日期：2026-12-06。附件：`architecture.md`、`SRS.md`、`class.puml`、`architecture.puml`、`use_case.puml`。原始對話：https://claude.ai/share/926bbcae-c9e9-4c54-9605-3eaea1a2717f 。以下為送出的完整 prompt 與 AI 的完整回覆，未經修改。原始檔案：`ai-log/hw5-design-review-prompt.md`、`ai-log/hw5-design-review-output.md`。

### B.1 Prompt

```text
你是一位資深軟體架構審查者。請審查附件中 Mini Moodle 的軟體設計。

背景：
- Mini Moodle 是模仿 Moodle 的課程網站，教師與學生兩種角色，功能有註冊、登入、課程、加入／退出課程、成員、公告、留言板、作業繳交與批改。
- 需求在 `SRS.md`，設計在 `architecture.md`，類別圖與請求處理流程在 `class.puml`、`architecture.puml`（PlantUML 文字）。
- 技術：Python 3.12、Django 5.2（函式寫法的 view，MVT 架構）、SQLite、檔案存在伺服器本機資料夾。
- 目前是設計階段，還沒有程式碼。

任務：
請從以下四個角度找出設計上的問題：
1. Coupling（耦合）
2. Cohesion（內聚）
3. Information hiding（資訊隱藏）
4. SOLID（SRP、OCP、LSP、ISP、DIP）

請至少列出 10 個問題，依編號 1、2、3… 排列。每個問題都要包含：
- **Element**：有問題的元素（模組、檔案、類別、函式或關聯，例如 `common/permissions.py`、`Submission`、`assignments/views.py` 的檔案處理）
- **Principle**：違反的原則（從上面四類中選，SOLID 請寫出是哪一個字母）
- **Why it matters**：為什麼重要，會造成什麼具體後果（例如改 A 時必須同時改 B、某個情況無法測試）
- **Concrete change**：具體怎麼改，包含新的類別或函式名稱與簽名（Python）
- **Unit test**：一個能抓到回歸的單元測試，用 pytest 寫出測試函式（名稱 + 程式碼），如果需要假物件（fake）也一併寫出
- **Severity**：High / Medium / Low

規則：
- 每個問題都要指向附件中具體存在的內容，不要給「建議加註解」「建議寫文件」這種通用建議。
- 如果某個建議會和 `architecture.md` 第 1 章的撰寫原則或第 7 章的設計決定衝突，請在 Why it matters 中說明衝突點與取捨。
- 不要新增 SRS 沒有的功能。

輸出格式：
1. 先用一個 Markdown 表格總覽所有問題（# | Element | Principle | Severity | 一句話摘要）。
2. 再依編號逐一詳細說明，每個問題包含上面六個欄位。
3. 請用繁體中文回答，原則名稱與程式碼用英文。

```

### B.2 AI 完整回覆

```text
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
```
