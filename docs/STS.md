# Test Case Specification

**Project name：** Mini Moodle
**Date：** 2026-12-14
**Version：** 1.0
**By：** youchentsai（QA）

### Version History（版本紀錄）

| 版本 | 日期 | 修改者 | 修改內容 | 修改原因 |
| --- | --- | --- | --- | --- |
| 0.1（草稿） | 2026-12-13 | youchentsai（QA） | 建立 STS 初稿：測試案例摘要、需求追溯矩陣、6 組測試案例細節 | 期末專案 Waterfall + AI：依 SRS v1.0、SDS v1.0 撰寫 STS |
| 1.0 | 2026-12-14 | youchentsai（QA） | 依 #16 的 RA、SD 審查定版：RA 審查意見的修改與團隊決定（見 Review History）；4.2.9、4.5.9 的確認對話框假設改為 SD 已確認 | 三人簽核（workflow 第 7 節） |

### Review History（審查紀錄）

| 日期 | 審查者 | 審查範圍（PR 編號） | 發現的問題 | 處理結果 |
| --- | --- | --- | --- | --- |
| 2026-12-13 | cloudberry317（RA） | STS v0.1（#16） | EIR-12.1：TC-CRS-08、TC-ASG-12 未檢查 GET 不改變資料，矩陣漏列 TC-ASG-03；EIR-5.4：沒有案例檢查課程設定頁的控制項；EIR-3.1：TC-CRS-09 未寫明 S1 看到課碼；TC-CRS-05 對應 4 個函式，違反一條案例對應一個函式；EIR-14.1、EIR-15.1 同時列為間接驗證與未自動化 | 依審查意見修改；並依團隊決定寫入未自動化需求的驗證方式、10 MB 的定義、CSS class 由 SD 決定 |
| 2026-12-13 | cloudberry317（RA） | STS v0.1 複查（#16） | 無；確認所有審查意見與團隊決定都已正確修改 | Approve |
| 2026-12-14 | Xyvlio（SD） | STS v0.1（#16） | 無須修改 STS。確認 TC-CRS-25、TC-ASG-18 的假設成立：確認對話框的說明文字寫在頁面 HTML 中（例如表單的 `data-confirm` 屬性），共用的 JavaScript 只負責顯示。給實作的提醒：LoginRequiredMiddleware 導向登入頁時會帶 `?next=`，TC-ACC-12、TC-ACC-13 判斷導向時只比對路徑；`RequestFactory` 建立的請求沒有 user，`common` 裝飾器測試需自行設定 `request.user` | Approve；4.2.9、4.5.9 的假設改為 SD 已確認（v1.0） |

### Approval History（簽核紀錄）

| 版本 | 簽核者 | 角色 | 日期 |
| --- | --- | --- | --- |
| 1.0 | cloudberry317 | RA | 2026-12-14 |
| 1.0 | Xyvlio | SD | 2026-12-14 |
| 1.0 | youchentsai | QA | 2026-12-14 |

## Table of Contents

1. Introduction
   - 1.1 Overview
2. Test Case Summary
3. Test Case-To-Requirements Traceability Matrix
4. Test Case Details
   - 4.0 共同設定（所有測試案例適用）
   - 4.1 TC-ACC：帳號（accounts）
   - 4.2 TC-CRS：課程、加入與退出、成員（courses）
   - 4.3 TC-ANN：公告（announcements）
   - 4.4 TC-BRD：留言板（board）
   - 4.5 TC-ASG：作業（assignments）
   - 4.6 TC-COM：權限、PDF 檢查、密碼規則（common）
- Appendix A: Glossary
- Appendix B: Referenced Documents

## 1. Introduction

本文件是 Mini Moodle（Waterfall + AI 組）的測試規格書（Test Case Specification，以下稱 STS），依據 SRS v1.0（`docs/SRS.md`）與 SDS v1.0（`docs/SDS.md`）撰寫，定義實作階段要撰寫的自動化測試。

- **目的**：讓每條測試案例都對應到 SRS 的需求編號，並且是可以自動執行的 pytest 測試。實作採 TDD：先依本文件寫出會失敗的測試，再由 AI Agent 實作到測試通過，Agent 不得修改測試（`docs/waterfall-workflow.md` 第 4 節）。
- **讀者**：依本文件撰寫測試與實作的組員，以及審查並簽核本文件的 RA、SD（workflow 第 2 節）。
- **範圍**：workflow 第 1 節第 6 階段規定「每條測試案例對到一個 SRS 需求 ID，且是自動化測試」。因此本文件涵蓋 SRS 第 2 章的功能需求（FR）、第 3 章外部介面需求（EIR）與第 4 章非功能需求（NFR）中可以自動化測試的部分；無法自動化的需求列在第 3 章「未以自動化測試驗證的需求」，不建立測試案例。
- **文件演進**：本文件經 RA、SD 審查並三人簽核後定版（workflow 第 3 節）。需求變更影響 STS 或測試時，依 workflow 第 9 節，在該 PR 的描述中說明影響範圍。
- **安全與隱私**：測試只使用測試時建立的假帳號與假資料，不使用真實的學號、教職員編號或個人資料。

### 1.1 Overview

Mini Moodle 是網頁版的課程管理系統，提供註冊、登入、建立與管理課程、以課碼加入與退出課程、課程成員、公告、留言板、作業八項功能（SRS 1.1）。系統以 Django（MVT）實作，分為 `accounts`、`courses`、`announcements`、`board`、`assignments` 五個功能 app 與共用的 `common`；架構與模組相依關係見 SDS 第 2 章的模組架構圖（`uml/images/waterfall_architecture_uml.png`），本文件不另畫架構圖。

**測試層級**（依 6_Testing 投影片）：

| 層級 | 本專案的做法 | 主要對象 |
| --- | --- | --- |
| 單元測試 | 直接呼叫函式或 model 方法，不經過網頁請求 | `common` 的密碼規則、PDF 檢查、權限函式；`Course.generate_code`、`Submission.is_late` |
| 整合測試 | 以 Django 測試 client 送出 HTTP 請求，連同資料庫一起檢查回應、導向與資料 | 各 app 的 view、form 與權限檢查 |
| 端對端測試 | 不包含：README 的測試工具只有 pytest＋pytest-django，沒有瀏覽器測試工具 | 需要瀏覽器的項目列在第 3 章「未以自動化測試驗證的需求」 |

**測試資料夾與命名**（workflow 第 5 節）：

- 人寫的測試放 `src/tests/human/`，AI 起草的測試放 `src/tests/agent/`；同一個測試檔只能有一種來源。
- 測試檔名為 `test_<app>_<功能>.py`；本文件第 4 章各組列出建議的檔名。
- **一條測試案例對應一個 pytest 測試函式**，函式的 docstring 或名稱註明測試案例編號（workflow 第 4 節）。本文件第 4 章建議的函式名稱已以編號開頭（例如 `TC-ACC-05` 對應 `test_acc05_...`）。
- `common` 有人寫與 Agent 兩套測試（workflow 第 5 節），兩套都依 4.6 節的同一批測試案例撰寫，分別放在 `human/` 與 `agent/`。

## 2. Test Case Summary

執行優先度沿用該測試案例所對應需求在 SRS 中最高的優先度（與 SRS 3.1 訂定 EIR 優先度的方式相同）。

Table 1 - Test Case Summary

| Test Case/Script Identifier | Test Case/Script Title | Execution Priority |
| --- | --- | --- |
| **帳號（accounts）** | | |
| TC-ACC-01 | 註冊頁的欄位與身分選項 | High |
| TC-ACC-02 | 註冊時選擇教師或學生身分 | High |
| TC-ACC-03 | 註冊後無法更改身分 | High |
| TC-ACC-04 | 密碼不符合規則時拒絕註冊 | High |
| TC-ACC-05 | 兩次密碼不一致時拒絕註冊 | High |
| TC-ACC-06 | 帳號已被註冊時拒絕註冊 | High |
| TC-ACC-07 | 欄位空白時拒絕註冊並標示欄位 | High |
| TC-ACC-08 | 註冊成功後導向登入頁 | Low |
| TC-ACC-09 | 以帳號與密碼登入 | High |
| TC-ACC-10 | 登入失敗只顯示「帳號或密碼錯誤」 | High |
| TC-ACC-11 | 登入成功後導向課程列表 | Medium |
| TC-ACC-12 | 帳號資訊頁與登出 | High |
| TC-ACC-13 | 未登入時導向登入頁 | Medium |
| TC-ACC-14 | 登入狀態的維持與逾期設定 | High |
| **課程（courses）** | | |
| TC-CRS-01 | 只有教師能建立課程 | High |
| TC-CRS-02 | 建立課程表單的欄位 | High |
| TC-CRS-03 | 系所代碼格式錯誤時拒絕建立 | High |
| TC-CRS-04 | 建立課程後產生並顯示課碼 | High |
| TC-CRS-05 | 課碼不重複 | Medium |
| TC-CRS-06 | 每門課程只有一位教師 | High |
| TC-CRS-07 | 教師編輯課程名稱與說明 | High |
| TC-CRS-08 | 教師暫停與恢復課碼 | High |
| TC-CRS-09 | 課程列表顯示使用者所屬的課程 | High |
| TC-CRS-10 | 課程頁向所有成員顯示課程資訊與課碼 | High |
| TC-CRS-11 | 課碼狀態與課程設定入口只向教師顯示 | High |
| TC-CRS-12 | 管理課程頁的入口與內容 | High |
| TC-CRS-13 | 以正確課碼加入課程 | High |
| TC-CRS-14 | 課碼不存在 | High |
| TC-CRS-15 | 課碼已暫停 | High |
| TC-CRS-16 | 學生已在課程中 | High |
| TC-CRS-17 | 教師不能以課碼加入課程 | High |
| TC-CRS-18 | 學生退出課程 | High |
| TC-CRS-19 | 只有課程成員能進入課程頁面 | High |
| TC-CRS-20 | 退出課程後保留繳交與留言 | High |
| TC-CRS-21 | 成員名單的內容 | High |
| TC-CRS-22 | 教師手動加入學生 | High |
| TC-CRS-23 | 手動加入的帳號不存在或不是學生 | Medium |
| TC-CRS-24 | 手動加入的學生已在課程中 | High |
| TC-CRS-25 | 退出課程的確認說明 | High |
| **公告（announcements）** | | |
| TC-ANN-01 | 教師發布公告 | High |
| TC-ANN-02 | 教師編輯與刪除公告 | High |
| TC-ANN-03 | 課程頁依時間由新到舊顯示所有公告 | High |
| TC-ANN-04 | 發布公告不寄送任何通知 | High |
| TC-ANN-05 | 學生不能發布、編輯、刪除公告 | High |
| TC-ANN-06 | 不能透過其他課程的網址操作公告 | High |
| **留言板（board）** | | |
| TC-BRD-01 | 每門課程有一個留言板 | High |
| TC-BRD-02 | 課程成員發表留言 | High |
| TC-BRD-03 | 留言為單層並由舊到新排列 | High |
| TC-BRD-04 | 作者編輯與刪除自己的留言 | High |
| TC-BRD-05 | 學生不能編輯或刪除他人的留言 | High |
| TC-BRD-06 | 教師可刪除任何留言但不能編輯他人留言 | High |
| TC-BRD-07 | 編輯與刪除控制項的顯示 | High |
| TC-BRD-08 | 已退出的學生不能編輯或刪除原本的留言 | High |
| TC-BRD-09 | 不能透過其他課程的網址操作留言 | High |
| **作業（assignments）** | | |
| TC-ASG-01 | 教師建立作業 | High |
| TC-ASG-02 | 附件為選填 | High |
| TC-ASG-03 | 教師編輯與刪除作業 | High |
| TC-ASG-04 | 滿分不得低於已給的最高分 | Medium |
| TC-ASG-05 | 課程成員查看作業與下載附件 | High |
| TC-ASG-06 | 學生上傳檔案繳交作業 | High |
| TC-ASG-07 | 遲交的判斷與標記 | High |
| TC-ASG-08 | 重新繳交覆蓋舊檔案 | High |
| TC-ASG-09 | 教師下載繳交檔案 | High |
| TC-ASG-10 | 教師給分數與評語 | High |
| TC-ASG-11 | 分數超出範圍時拒絕儲存 | Medium |
| TC-ASG-12 | 發布成績後學生才看到分數與評語 | High |
| TC-ASG-13 | 繳交狀況總表 | High |
| TC-ASG-14 | 上傳的檔案不是 PDF 或超過 10 MB | High |
| TC-ASG-15 | 發布後修改分數立即生效 | High |
| TC-ASG-16 | 刪除作業一併刪除繳交 | Medium |
| TC-ASG-17 | 作業相關操作的權限 | High |
| TC-ASG-18 | 刪除作業與重新繳交的確認說明 | High |
| **共用（common）** | | |
| TC-COM-01 | 密碼規則 | High |
| TC-COM-02 | PDF 檢查 | High |
| TC-COM-03 | 權限函式 | High |
| TC-COM-04 | `teacher_required` | High |
| TC-COM-05 | `student_required` | High |
| TC-COM-06 | `member_required` | High |
| TC-COM-07 | `course_teacher_required` | High |
| TC-COM-08 | `message_author_required` | High |
| TC-COM-09 | `message_author_or_course_teacher_required` | High |
| TC-COM-10 | 資料屬於網址中的課程 | High |
| TC-COM-11 | 網址不存在時導回課程列表 | High |

共 83 條測試案例：TC-ACC 14 條、TC-CRS 25 條、TC-ANN 6 條、TC-BRD 9 條、TC-ASG 18 條、TC-COM 11 條。

## 3. Test Case-To-Requirements Traceability Matrix

SRS 共 123 條需求，測試案例共 83 條，範本中「需求 × 測試案例」的矩陣無法閱讀，因此改為每條需求列出驗證它的測試案例。

Table 2 - Test Case-To-Requirements Traceability Matrix

**功能需求（FR）**

| Requirement | Test Case(s) |
| --- | --- |
| FR-1.1 | TC-ACC-01 |
| FR-1.2 | TC-ACC-01、TC-ACC-02 |
| FR-1.3 | TC-ACC-03 |
| FR-1.4 | TC-ACC-04、TC-COM-01 |
| FR-1.5 | TC-ACC-05 |
| FR-1.6 | TC-ACC-06 |
| FR-1.7 | TC-ACC-07 |
| FR-1.8 | TC-ACC-08 |
| FR-2.1 | TC-ACC-09 |
| FR-2.2 | TC-ACC-10 |
| FR-2.3 | TC-ACC-11 |
| FR-2.4 | TC-ACC-12 |
| FR-2.5 | TC-ACC-13 |
| FR-3.1 | TC-CRS-01、TC-COM-04 |
| FR-3.2 | TC-CRS-02 |
| FR-3.3 | TC-CRS-03 |
| FR-3.4 | TC-CRS-04 |
| FR-3.5 | TC-CRS-05 |
| FR-3.6 | TC-CRS-06 |
| FR-3.7 | TC-CRS-07 |
| FR-3.8 | TC-CRS-08 |
| FR-3.9 | TC-CRS-09 |
| FR-3.10 | TC-CRS-09、TC-CRS-10 |
| FR-3.11 | TC-CRS-11 |
| FR-4.1 | TC-CRS-12、TC-CRS-13、TC-CRS-17、TC-COM-05 |
| FR-4.2 | TC-CRS-13 |
| FR-4.3 | TC-CRS-14 |
| FR-4.4 | TC-CRS-15 |
| FR-4.5 | TC-CRS-16 |
| FR-4.6 | TC-CRS-12、TC-CRS-18、TC-CRS-25 |
| FR-4.7 | TC-CRS-19、TC-BRD-08、TC-COM-03、TC-COM-06 |
| FR-4.8 | TC-CRS-20、TC-CRS-25 |
| FR-5.1 | TC-CRS-21 |
| FR-5.2 | TC-CRS-21 |
| FR-5.3 | TC-CRS-22 |
| FR-5.4 | TC-CRS-23 |
| FR-5.5 | TC-CRS-24 |
| FR-6.1 | TC-ANN-01 |
| FR-6.2 | TC-ANN-02 |
| FR-6.3 | TC-ANN-03、TC-ANN-04 |
| FR-6.4 | TC-ANN-05 |
| FR-7.1 | TC-BRD-01 |
| FR-7.2 | TC-BRD-02 |
| FR-7.3 | TC-BRD-03 |
| FR-7.4 | TC-BRD-04、TC-BRD-05、TC-BRD-08、TC-COM-08、TC-COM-09 |
| FR-7.5 | TC-BRD-06、TC-COM-09 |
| FR-8.1 | TC-ASG-01、TC-ASG-02 |
| FR-8.2 | TC-ASG-03、TC-ASG-04、TC-ASG-07、TC-ASG-18 |
| FR-8.3 | TC-ASG-02、TC-ASG-05 |
| FR-8.4 | TC-ASG-06 |
| FR-8.5 | TC-ASG-07 |
| FR-8.6 | TC-ASG-08、TC-ASG-18 |
| FR-8.7 | TC-ASG-09 |
| FR-8.8 | TC-ASG-10 |
| FR-8.9 | TC-ASG-04、TC-ASG-11 |
| FR-8.10 | TC-ASG-12 |
| FR-8.11 | TC-ASG-13 |
| FR-8.12 | TC-ASG-14、TC-COM-02 |
| FR-8.13 | TC-ASG-14、TC-COM-02 |
| FR-8.14 | TC-ASG-15 |
| FR-8.15 | TC-ASG-16、TC-ASG-18 |

**外部介面需求（EIR）**

| Requirement | Test Case(s) |
| --- | --- |
| EIR-1.1 | TC-ACC-01 |
| EIR-1.2 | TC-ACC-01（只驗證預設遮蔽；顯示／隱藏切換見下表） |
| EIR-1.3 | TC-ACC-04、TC-ACC-05、TC-ACC-06、TC-ACC-07（只驗證欄位旁的文字；紅色邊框見下表） |
| EIR-1.4 | TC-ACC-03 |
| EIR-1.5 | TC-ACC-08 |
| EIR-2.1 | TC-ACC-09（只驗證欄位與預設遮蔽；顯示／隱藏切換見下表） |
| EIR-2.2 | TC-ACC-10 |
| EIR-2.3 | TC-ACC-12 |
| EIR-2.4 | TC-ACC-11 |
| EIR-3.1 | TC-CRS-09 |
| EIR-3.2 | TC-CRS-01 |
| EIR-3.3 | TC-CRS-12 |
| EIR-3.4 | TC-CRS-12 |
| EIR-3.5 | TC-CRS-14、TC-CRS-15、TC-CRS-16 |
| EIR-3.6 | TC-CRS-13 |
| EIR-4.1 | TC-CRS-02 |
| EIR-4.2 | TC-CRS-03（只驗證欄位旁的文字；紅色邊框見下表） |
| EIR-4.3 | TC-CRS-04 |
| EIR-5.1 | TC-CRS-10 |
| EIR-5.2 | TC-ANN-03、TC-BRD-01 |
| EIR-5.3 | TC-CRS-11 |
| EIR-5.4 | TC-CRS-07、TC-CRS-08、TC-CRS-11 |
| EIR-6.1 | TC-CRS-21 |
| EIR-6.2 | TC-CRS-22 |
| EIR-6.3 | TC-CRS-23、TC-CRS-24 |
| EIR-7.1 | TC-ANN-03 |
| EIR-7.2 | TC-ANN-01、TC-ANN-02、TC-ANN-05 |
| EIR-8.1 | TC-BRD-03 |
| EIR-8.2 | TC-BRD-02 |
| EIR-8.3 | TC-BRD-07 |
| EIR-8.4 | TC-BRD-02、TC-BRD-04 |
| EIR-9.1 | TC-ASG-05 |
| EIR-9.2 | TC-ASG-02、TC-ASG-05 |
| EIR-9.3 | TC-ASG-01、TC-ASG-03、TC-ASG-17 |
| EIR-9.4 | TC-ASG-14 |
| EIR-10.1 | TC-ASG-06 |
| EIR-10.2 | TC-ASG-07 |
| EIR-10.3 | TC-ASG-12、TC-ASG-15 |
| EIR-11.1 | TC-ASG-13 |
| EIR-11.2 | TC-ASG-09、TC-ASG-10、TC-ASG-15 |
| EIR-11.3 | TC-ASG-11 |
| EIR-11.4 | TC-ASG-12 |
| EIR-12.1 | TC-CRS-08、TC-CRS-18、TC-CRS-25、TC-ANN-02、TC-BRD-04、TC-ASG-03、TC-ASG-12、TC-ASG-18（只驗證伺服器端：只接受 POST、頁面含說明文字；對話框的顯示與取消見下表） |
| EIR-12.2 | TC-CRS-25、TC-ASG-18（同上） |
| EIR-12.4 | TC-ACC-05、TC-ACC-06、TC-ACC-10、TC-CRS-14、TC-CRS-15、TC-CRS-16、TC-CRS-24、TC-COM-02（驗證 SRS、SDS 規定的繁體中文訊息；其餘畫面文字見下表） |
| EIR-13.1 | 未自動化（見下表） |
| EIR-13.2 | 未自動化（見下表） |
| EIR-13.3 | 未自動化（見下表） |
| EIR-14.1 | 由所有整合測試間接驗證：所有整合測試都經由測試資料庫執行，不另建立測試案例 |
| EIR-14.2 | TC-ASG-05、TC-ASG-09 |
| EIR-14.3 | 未自動化（見下表） |
| EIR-14.4 | TC-ANN-04（只驗證不寄送電子郵件；見下表） |
| EIR-15.1 | 由所有整合測試間接驗證：所有整合測試都經由測試 client 的 HTTP 請求執行，不另建立測試案例 |
| EIR-15.2 | TC-ACC-12、TC-ACC-14 |
| EIR-15.3 | TC-ASG-05、TC-ASG-06、TC-ASG-09 |
| EIR-15.4 | 未自動化（見下表） |
| EIR-15.5 | TC-ANN-04 |

**非功能需求（NFR）**

| Requirement | Test Case(s) |
| --- | --- |
| NFR-SEC-01 | TC-ACC-04、TC-COM-01 |
| NFR-SEC-02 | TC-CRS-01、TC-CRS-07、TC-CRS-17、TC-CRS-19、TC-CRS-22、TC-ANN-05、TC-ANN-06、TC-BRD-05、TC-BRD-08、TC-BRD-09、TC-ASG-17、TC-COM-03～TC-COM-11 |
| NFR-SEC-03 | TC-ACC-10 |
| NFR-COM-01 | 未自動化（見下表） |
| NFR-COM-02 | TC-ACC-05、TC-ACC-06、TC-ACC-10、TC-CRS-14、TC-CRS-15、TC-CRS-16、TC-CRS-24、TC-COM-02（與 EIR-12.4 相同，驗證 SRS、SDS 規定的繁體中文訊息；其餘畫面文字與語言切換見下表） |

**未以自動化測試驗證的需求**

以下需求（或需求的一部分）需要瀏覽器、硬體或網路環境才能驗證，無法以 pytest 自動化，因此不建立測試案例。**驗證方式**（團隊決定，PR #16 審查）：在第 8 階段「測試」時，由 QA 在 Chrome 依本表逐項人工確認，並於 Demo 時展示。

| Requirement | 無法自動化的部分 | 原因 |
| --- | --- | --- |
| EIR-1.2、EIR-2.1 | 按下按鈕切換顯示／隱藏密碼 | 由 JavaScript 在瀏覽器中執行；pytest 只能檢查 HTML 中有切換按鈕與預設的密碼欄位 |
| EIR-1.3、EIR-4.2 | 以紅色邊框標示欄位 | 屬於畫面外觀；SDS 未規定標示錯誤欄位的 CSS class，無法由 HTML 判斷。CSS class 由 SD 建骨架時決定（團隊決定，PR #16 審查） |
| EIR-12.1、EIR-12.2 | 確認對話框的出現，以及按「取消」不送出 | 由 JavaScript 在瀏覽器中執行（SDS 2.1）；伺服器端只能驗證這些操作只接受 POST |
| EIR-12.4、NFR-COM-02 | SRS、SDS 未規定文字的畫面（按鈕、標題等）是否全為繁體中文；沒有語言切換 | 需要逐頁人工檢查 |
| EIR-13.1～EIR-13.3 | 硬體介面 | 不屬於軟體行為 |
| EIR-14.3、NFR-COM-01 | 在桌面版 Chrome 最新穩定版中完成所有功能 | 需要瀏覽器；README 的測試工具沒有瀏覽器測試工具（見 1.1） |
| EIR-14.4 | 不依賴第三方登入等外部服務 | SDS 2.3 寫明不依賴電子郵件、第三方登入等外部服務，沒有可以測試的對外連線；TC-ANN-04 只驗證不寄送電子郵件 |
| EIR-15.4 | 連線中斷時的錯誤訊息 | 需要模擬瀏覽器端的網路中斷 |

## 4. Test Case Details

範本要求每條測試案例各寫 9 個小節。本文件依範本說明，把前置條件、步驟與通過標準相同的測試案例依模組合併為 6 組，每組寫一次 9 個小節，個別測試案例的輸入、預期結果與需求以表格列出。

### 4.0 共同設定（所有測試案例適用）

**環境**（SDS 2.3、第 5 章；README）：Python 3.12、Django 5.2 LTS、SQLite（測試時由 pytest-django 建立暫時的測試資料庫）、pytest、pytest-django。量測時以 `pytest --cov`（pytest-cov）量 Coverage、以 mutmut 量 Mutation Score（workflow 第 4、5 節）。

**共同測試資料**（以 pytest fixture 建立，每條測試案例開始前重新建立，測試之間互不影響）：

| 名稱 | 內容 |
| --- | --- |
| T1 | 教師帳號；課程 C1 的教師 |
| T2 | 教師帳號；課程 C2 的教師，不是 C1 的成員 |
| S1 | 學生帳號；已加入 C1 |
| S2 | 學生帳號；沒有加入任何課程 |
| C1 | T1 建立的課程，系所代碼 `CS`，課碼可使用；S1 已加入 |
| C2 | T2 建立的另一門課程，用於「資料屬於網址中的課程」的測試 |

所有帳號的密碼都符合 NFR-SEC-01。上傳檔案的測試使用暫時資料夾，不寫入 `src/uploads/`。

**共同的通過／失敗標準**：

- 測試函式中的所有 assert 都成立即為通過；任何 assert 不成立或拋出未預期的例外即為失敗。
- 測試不得被跳過（skip）或標記為預期失敗（xfail）。
- 「導向」以回應為重新導向，且目的網址正確判斷；「拒絕」除檢查導向或錯誤訊息外，也要檢查資料庫沒有被修改。
- 「欄位旁顯示原因」以該表單欄位有錯誤訊息判斷；SRS、SDS 規定了訊息文字時，檢查文字完全相同。
- 「沒有權限」依 DD-9 與 SDS 4.6.2：不是課程成員導回課程列表（`/`），是課程成員但沒有權限導回該課程的課程頁（`/courses/<id>/`），未登入導向登入頁（`/login/`）。

**共同的假設與限制**：

- 網址依 architecture.md 3.1 節。該節的公告、留言、作業網址以 `...` 表示，沒有列出完整的子網址，這部分的測試依實作的網址撰寫。
- 測試只驗證伺服器端的行為，不執行 JavaScript。
- 時間相關的測試（遲交）直接設定繳交時間與截止時間，不依賴測試執行當下的時間。

### 4.1 TC-ACC：帳號（accounts）

#### 4.1.1 Test Objective

驗證註冊、登入、登出、帳號資訊頁與登入狀態（FR-1、FR-2、EIR-1、EIR-2、EIR-15.2、NFR-SEC-01、NFR-SEC-03）。

#### 4.1.2 Inter-Case Dependencies

無。TC-ACC-04 的密碼規則細節由 TC-COM-01 驗證，TC-ACC-04 只驗證註冊流程會套用這條規則。

#### 4.1.3 Test Items

`accounts` 的 `register`、`login_view`、`logout_view`、`account_page`、`RegisterForm`、`LoginForm`、`User`（SDS 4.1）；專案設定中的 LoginRequiredMiddleware（SDS 4.6.1）。

#### 4.1.4 Prerequisite Conditions

4.0 的共同設定。TC-ACC-01～TC-ACC-08 不需要事先登入；TC-ACC-12、TC-ACC-14 以 S1 登入。

#### 4.1.5 Input Specifications

見 4.1.8 的表格「輸入」欄。合法的註冊資料為：帳號 `s1234567`、密碼與確認密碼 `abcd1234`、姓名 `測試學生`、身分「學生」。

#### 4.1.6 Expected Test Results

見 4.1.8 的表格「預期結果」欄。

#### 4.1.7 Pass/Fail Criteria

4.0 的共同標準。

#### 4.1.8 Test Procedure

建議測試檔：`test_accounts_register.py`（TC-ACC-01～08）、`test_accounts_login.py`（TC-ACC-09～14）。

Table 3 - Test Procedure Steps for TC-ACC

| Test Case | 輸入／動作 | 預期結果 | Requirement(s) Tested | pytest 函式 |
| --- | --- | --- | --- | --- |
| TC-ACC-01 | `GET /register/` | 回應 200；表單有帳號、密碼、確認密碼、姓名、身分欄位；身分只有「教師」「學生」兩個選項；密碼與確認密碼欄位為 `type="password"`，並有切換顯示／隱藏的按鈕 | FR-1.1、FR-1.2、EIR-1.1、EIR-1.2 | `test_acc01_register_page_fields` |
| TC-ACC-02 | 以合法資料註冊兩次，身分分別為「教師」「學生」；另以不在選項中的身分值註冊 | 前兩次建立的 `User` 身分分別為 `TEACHER`、`STUDENT`；不合法的身分值不建立帳號 | FR-1.2 | `test_acc02_register_with_role` |
| TC-ACC-03 | S1 登入後 `GET /account/`；並對 `/account/` 送出含身分欄位的 `POST` | 帳號資訊頁沒有身分的輸入欄位；S1 的身分仍為 `STUDENT` | FR-1.3、EIR-1.4 | `test_acc03_role_cannot_be_changed` |
| TC-ACC-04 | 以密碼 `abc123`（少於 8 個字元）註冊 | 不建立帳號；密碼欄位旁有錯誤原因 | FR-1.4、NFR-SEC-01、EIR-1.3 | `test_acc04_register_rejects_invalid_password` |
| TC-ACC-05 | 密碼 `abcd1234`、確認密碼 `abcd5678` | 不建立帳號；顯示「兩次密碼不一致」 | FR-1.5、EIR-1.3、EIR-12.4、NFR-COM-02 | `test_acc05_register_password_mismatch` |
| TC-ACC-06 | 以 S1 的帳號再註冊一次 | 不建立新帳號；顯示「此帳號已被註冊」 | FR-1.6、EIR-1.3、EIR-12.4、NFR-COM-02 | `test_acc06_register_duplicate_account` |
| TC-ACC-07 | 每次只留一個欄位空白（帳號、密碼、確認密碼、姓名、身分），各送出一次 | 每次都不建立帳號，且空白的那個欄位有錯誤原因 | FR-1.7、EIR-1.3 | `test_acc07_register_blank_fields` |
| TC-ACC-08 | 以合法資料註冊 | 建立帳號，導向 `/login/` | FR-1.8、EIR-1.5 | `test_acc08_register_success_redirects_to_login` |
| TC-ACC-09 | `GET /login/`；再以 S1 的帳號與正確密碼 `POST /login/` | 登入頁有帳號與密碼欄位、沒有 Email 欄位，密碼欄位為 `type="password"` 並有切換按鈕；登入後 session 中為 S1 | FR-2.1、EIR-2.1 | `test_acc09_login_with_account_and_password` |
| TC-ACC-10 | 分別以「不存在的帳號」與「S1 的帳號＋錯誤密碼」登入 | 兩次都沒有登入、留在登入頁，且都只顯示「帳號或密碼錯誤」，兩次回應的錯誤訊息完全相同，帳號與密碼欄位都沒有個別的錯誤標示 | FR-2.2、EIR-2.2、NFR-SEC-03、EIR-12.4、NFR-COM-02 | `test_acc10_login_failure_message` |
| TC-ACC-11 | 以 S1 正確登入 | 導向 `/`（課程列表） | FR-2.3、EIR-2.4 | `test_acc11_login_redirects_to_course_list` |
| TC-ACC-12 | S1 登入後 `GET /account/`；再 `POST /logout/`；之後 `GET /` | 帳號資訊頁有登出按鈕；登出後 `GET /` 導向 `/login/` | FR-2.4、EIR-2.3、EIR-15.2 | `test_acc12_account_page_and_logout` |
| TC-ACC-13 | 未登入時分別 `GET /`、`/account/`、`/courses/new/`、`/courses/<C1>/`；再 `GET /register/`、`/login/` | 前四個導向 `/login/`；註冊頁與登入頁回應 200 | FR-2.5 | `test_acc13_anonymous_redirected_to_login` |
| TC-ACC-14 | S1 登入後連續 `GET /`、`/courses/<C1>/`、`/account/`；並讀取專案設定的登入逾期時間 | 三次都回應 200（維持登入）；登入逾期時間為兩週（1209600 秒，DD-6 沿用 Django 預設） | EIR-15.2 | `test_acc14_session_persists` |

#### 4.1.9 Assumptions and Constraints

- 密碼「切換顯示／隱藏」的實際效果需要瀏覽器，見第 3 章「未以自動化測試驗證的需求」。
- 密碼規則的錯誤訊息文字 SRS、SDS 未規定，只檢查密碼欄位有錯誤原因。

### 4.2 TC-CRS：課程、加入與退出、成員（courses）

#### 4.2.1 Test Objective

驗證建立與管理課程、課碼、課程列表與課程頁、以課碼加入與退出課程、成員名單與手動加入學生（FR-3、FR-4、FR-5、EIR-3～EIR-6）。

#### 4.2.2 Inter-Case Dependencies

- 補充：既有的 `src/tests/agent/test_course_codes.py`（HW5 Part B #11）另有 3 個測試，驗證課碼產生（課碼重複時重新產生、課碼格式、不足 7 位補 0，對應 FR-3.4、FR-3.5）。這 3 個測試不屬於本文件的測試案例。
- TC-CRS-20 需要 `assignments` 的 `Submission` 與 `board` 的 `Message` model。
- TC-CRS-14～TC-CRS-16 的檢查順序依 SDS 4.2.2。

#### 4.2.3 Test Items

`courses` 的 `Course`、`Enrollment`、`Course.generate_code`、`CourseCreateForm`、`CourseSettingsForm`、`JoinForm`、`AddStudentForm`，以及 `course_list`、`create_course`、`course_page`、`course_settings`、`manage_courses`、`join_course`、`withdraw`、`member_list`、`add_student`（SDS 4.2）。

#### 4.2.4 Prerequisite Conditions

4.0 的共同設定。每條測試案例以表格中指定的帳號登入。

#### 4.2.5 Input Specifications

見 4.2.8 的表格「輸入」欄。合法的建立課程資料為：課程名稱 `軟體工程`、課程說明 `期末專案`、系所代碼 `CS`。

#### 4.2.6 Expected Test Results

見 4.2.8 的表格「預期結果」欄。

#### 4.2.7 Pass/Fail Criteria

4.0 的共同標準。

#### 4.2.8 Test Procedure

建議測試檔：`test_courses_create.py`（TC-CRS-01～08）、`test_courses_pages.py`（TC-CRS-09～12、19）、`test_courses_join.py`（TC-CRS-13～18、20、25）、`test_courses_members.py`（TC-CRS-21～24）。

Table 4 - Test Procedure Steps for TC-CRS

| Test Case | 輸入／動作 | 預期結果 | Requirement(s) Tested | pytest 函式 |
| --- | --- | --- | --- | --- |
| TC-CRS-01 | T1 以合法資料 `POST /courses/new/`；S1 `GET` 與 `POST /courses/new/`；T1、S1 分別 `GET /` | T1 建立課程成功；S1 導回 `/` 且不建立課程；T1 的課程列表有「建立課程」按鈕，S1 的沒有 | FR-3.1、EIR-3.2、NFR-SEC-02 | `test_crs01_only_teacher_can_create_course` |
| TC-CRS-02 | T1 `GET /courses/new/` | 表單有課程名稱、課程說明、系所代碼欄位與「建立課程」按鈕 | FR-3.2、EIR-4.1 | `test_crs02_create_course_form_fields` |
| TC-CRS-03 | T1 以系所代碼 `cs`、`C`、`CSE`、`C1` 各建立一次；再以 `CS` 建立 | 前四次不建立課程，系所代碼欄位旁有錯誤原因；`CS` 建立成功 | FR-3.3、EIR-4.2 | `test_crs03_invalid_dept_code_rejected` |
| TC-CRS-04 | T1 以系所代碼 `CS` 建立課程 | 新課程的課碼符合「`CS` ＋ 7 位數字」（例：`CS1234567`）；建立課程後顯示的頁面包含這個課碼（SDS 4.2.3：「建立課程並顯示產生的課碼」） | FR-3.4、EIR-4.3 | `test_crs04_course_code_generated_and_shown` |
| TC-CRS-05 | 以 `C1` 的課碼直接建立第二筆 `Course` | 資料庫拒絕重複的課碼 | FR-3.5 | `test_crs05_course_code_unique` |
| TC-CRS-06 | T1 建立課程；T2 `GET /courses/<該課程>/settings/` | 課程的教師為 T1；T2 不是成員，導回 `/` | FR-3.6 | `test_crs06_course_has_single_teacher` |
| TC-CRS-07 | T1 `GET /courses/<C1>/settings/`；T1 `POST /courses/<C1>/settings/`，修改名稱與說明，並同時送出 `dept_code=EE`；S1、T2 送出相同請求 | 設定頁有課碼暫停／恢復控制項、課程名稱與課程說明的編輯控制項，以及「儲存」按鈕；T1：名稱與說明已更新，系所代碼與課碼不變，回到課程頁；S1 導回 C1 課程頁、T2 導回 `/`，資料不變 | FR-3.7、EIR-5.4、NFR-SEC-02 | `test_crs07_teacher_edits_course_info` |
| TC-CRS-08 | T1 `GET /courses/<C1>/settings/`；T1 在課程設定暫停課碼，再恢復課碼；S1 送出暫停 | `GET` 不改變課碼狀態；T1：`code_suspended` 依序變為暫停、恢復；S1 導回 C1 課程頁，狀態不變 | FR-3.8、EIR-5.4、EIR-12.1 | `test_crs08_teacher_suspends_and_resumes_code` |
| TC-CRS-09 | T1、S1、S2 分別 `GET /` | T1 看到 C1 的名稱與課碼、看不到 C2；S1 看到 C1 的名稱與課碼；S2 沒有任何課程 | FR-3.9、FR-3.10、EIR-3.1 | `test_crs09_course_list_shows_own_courses` |
| TC-CRS-10 | T1、S1 分別 `GET /courses/<C1>/` | 兩者都看到課程名稱、課程說明與課碼 | FR-3.10、EIR-5.1 | `test_crs10_course_page_shows_info_and_code` |
| TC-CRS-11 | T1、S1 分別 `GET /courses/<C1>/`；暫停課碼後 T1 再 `GET` 一次 | T1 看到課碼狀態「可使用」，暫停後為「已暫停」，並有「課程設定」入口；S1 看不到課碼狀態與「課程設定」入口 | FR-3.11、EIR-5.3、EIR-5.4 | `test_crs11_code_status_only_for_teacher` |
| TC-CRS-12 | S1、T1 分別 `GET /`；S1 `GET /courses/manage/`；T1 `GET /courses/manage/` | S1 的課程列表有「管理課程」入口，T1 的沒有；管理課程頁有課碼輸入欄位、加入按鈕，並列出 C1 與其退出按鈕；T1 導回 `/` | FR-4.1、FR-4.6、EIR-3.3、EIR-3.4 | `test_crs12_manage_courses_page` |
| TC-CRS-13 | S2 以 C1 的課碼 `POST /courses/manage/join/` | 建立 S2 的 `Enrollment`（不需教師審核）；導向 `/courses/manage/` 並顯示成功訊息；管理課程頁列出 C1 | FR-4.1、FR-4.2、EIR-3.6 | `test_crs13_join_with_valid_code` |
| TC-CRS-14 | S2 以不存在的課碼加入 | 不建立 `Enrollment`；課碼欄位旁顯示「查無此課程」 | FR-4.3、EIR-3.5、EIR-12.4、NFR-COM-02 | `test_crs14_join_code_not_found` |
| TC-CRS-15 | C1 課碼暫停後，S2 以 C1 的課碼加入 | 不建立 `Enrollment`；顯示「此課碼目前無法使用」 | FR-4.4、EIR-3.5、EIR-12.4、NFR-COM-02 | `test_crs15_join_suspended_code` |
| TC-CRS-16 | S1 以 C1 的課碼加入；C1 課碼暫停後，S1 再以 C1 的課碼加入 | 兩次都顯示「你已在此課程中」（已加入的檢查在暫停之前，SDS 4.2.2）；`Enrollment` 仍只有一筆 | FR-4.5、EIR-3.5、EIR-12.4、NFR-COM-02 | `test_crs16_join_already_member` |
| TC-CRS-17 | T2 以 C1 的課碼 `POST /courses/manage/join/` | 導回 `/`；不建立 `Enrollment` | FR-4.1、NFR-SEC-02 | `test_crs17_teacher_cannot_join_by_code` |
| TC-CRS-18 | S1 在 C1 有一份已評分的繳交；S1 `GET /courses/<C1>/withdraw/`，再 `POST` | `GET` 不刪除 `Enrollment`；`POST` 刪除 S1 在 C1 的 `Enrollment`，回到 `/courses/manage/` | FR-4.6、EIR-12.1 | `test_crs18_student_withdraws` |
| TC-CRS-19 | S2、T2 分別 `GET /courses/<C1>/`、`/courses/<C1>/members/`、C1 的留言板、C1 的作業列表；S1 `GET` 相同網址 | S2、T2 都導回 `/`；S1 回應 200 | FR-4.7、NFR-SEC-02 | `test_crs19_only_members_can_enter_course` |
| TC-CRS-20 | S1 在 C1 有一份繳交與一則留言；S1 退出 C1 | 該 `Submission` 與 `Message` 仍存在 | FR-4.8 | `test_crs20_withdraw_keeps_submissions_and_messages` |
| TC-CRS-21 | T1、S1 分別 `GET /courses/<C1>/members/` | 列出 T1 與 S1，每位成員都有姓名、帳號、身分（教師／學生） | FR-5.1、FR-5.2、EIR-6.1 | `test_crs21_member_list` |
| TC-CRS-22 | T1 `GET /courses/<C1>/members/`，再以 S2 的帳號 `POST /courses/<C1>/members/add/`；S1 `GET /courses/<C1>/members/` 與 `/courses/<C1>/members/add/` | T1 看到「新增學生」按鈕；建立 S2 的 `Enrollment` 並回到成員名單；S1 看不到「新增學生」按鈕，開啟新增網址時導回 C1 課程頁 | FR-5.3、EIR-6.2、NFR-SEC-02 | `test_crs22_teacher_adds_student` |
| TC-CRS-23 | T1 分別以不存在的帳號、T2 的帳號（教師）新增學生 | 都不建立 `Enrollment`；帳號欄位旁有錯誤原因 | FR-5.4、EIR-6.3 | `test_crs23_add_student_invalid_account` |
| TC-CRS-24 | T1 以 S1 的帳號新增學生 | 不建立新的 `Enrollment`；顯示「此學生已在課程中」 | FR-5.5、EIR-6.3、EIR-12.4、NFR-COM-02 | `test_crs24_add_student_already_member` |
| TC-CRS-25 | S1 `GET /courses/manage/` | 頁面包含退出課程的確認說明，說明已繳交的作業與已發表的留言會保留 | FR-4.6、FR-4.8、EIR-12.1、EIR-12.2 | `test_crs25_withdraw_confirmation_text` |

#### 4.2.9 Assumptions and Constraints

- 系所代碼錯誤、新增學生失敗（FR-5.4）的訊息文字 SRS、SDS 未規定，只檢查欄位有錯誤原因。
- 加入課程的成功訊息文字 SRS、SDS 未規定，只檢查頁面有成功訊息。
- 確認對話框的實際顯示與「取消」需要瀏覽器，見第 3 章。
- TC-CRS-25 檢查確認對話框的說明文字在頁面的 HTML 中。SD 已確認（#16 審查）：說明文字寫在頁面 HTML 中（例如表單的 `data-confirm` 屬性），共用的 JavaScript 只負責顯示（SDS 2.1：確認對話框放在頂層 `templates/`）。

### 4.3 TC-ANN：公告（announcements）

#### 4.3.1 Test Objective

驗證教師發布、編輯、刪除公告，課程頁的公告列表，以及學生不能操作公告（FR-6、EIR-5.2、EIR-7、EIR-15.5）。

#### 4.3.2 Inter-Case Dependencies

TC-ANN-03 經由 `courses` 的課程頁檢查公告列表。

#### 4.3.3 Test Items

`announcements` 的 `Announcement`、`create_announcement`、`edit_announcement`、`delete_announcement`；`courses.course_page` 的公告列表（SDS 4.3）。

#### 4.3.4 Prerequisite Conditions

4.0 的共同設定；TC-ANN-02、03、05、06 事先在 C1 建立公告，TC-ANN-06 另在 C2 建立公告。

#### 4.3.5 Input Specifications

公告標題 `期末考時間`、內容 `12/20 上課時間考試`。TC-ANN-03 在 C1 建立三則發布時間不同的公告。

#### 4.3.6 Expected Test Results

見 4.3.8 的表格「預期結果」欄。

#### 4.3.7 Pass/Fail Criteria

4.0 的共同標準。

#### 4.3.8 Test Procedure

建議測試檔：`test_announcements.py`。

Table 5 - Test Procedure Steps for TC-ANN

| Test Case | 輸入／動作 | 預期結果 | Requirement(s) Tested | pytest 函式 |
| --- | --- | --- | --- | --- |
| TC-ANN-01 | T1 開啟 C1 的發布公告表單，送出標題與內容 | 表單有「發布」按鈕；建立一則屬於 C1 的公告 | FR-6.1、EIR-7.2 | `test_ann01_teacher_posts_announcement` |
| TC-ANN-02 | T1 開啟編輯表單並儲存新內容；再以 `GET` 開啟刪除網址；最後以 `POST` 刪除 | 編輯表單有「儲存」按鈕，內容已更新；`GET` 不刪除公告；`POST` 後公告不存在 | FR-6.2、EIR-7.2、EIR-12.1 | `test_ann02_teacher_edits_and_deletes` |
| TC-ANN-03 | S1 `GET /courses/<C1>/` | 三則公告全部顯示，順序由新到舊；頁面有成員名單、留言板、作業的入口 | FR-6.3、EIR-5.2、EIR-7.1 | `test_ann03_announcements_newest_first` |
| TC-ANN-04 | T1 發布公告 | 沒有寄出任何電子郵件（Django 測試郵件匣為空） | FR-6.3、EIR-15.5、EIR-14.4 | `test_ann04_no_notification_sent` |
| TC-ANN-05 | S1 開啟 C1 課程頁；S1 送出發布、編輯、刪除公告的請求 | 課程頁沒有發布、編輯、刪除控制項；三個請求都導回 C1 課程頁，公告資料不變 | FR-6.4、EIR-7.2、NFR-SEC-02 | `test_ann05_student_cannot_manage_announcements` |
| TC-ANN-06 | T1 以 C1 的網址、C2 公告的編號送出編輯與刪除 | 導回 C1 課程頁；C2 的公告不變（SDS 4.6.2 第 4 項） | NFR-SEC-02 | `test_ann06_announcement_must_belong_to_course` |

#### 4.3.9 Assumptions and Constraints

- 公告子網址（`/courses/<id>/announcements/...`）依實作決定。
- TC-ANN-03 的時間順序以 `created_at` 判斷；建立三則公告時直接設定不同的 `created_at`。

### 4.4 TC-BRD：留言板（board）

#### 4.4.1 Test Objective

驗證留言板的顯示、發表、編輯、刪除與權限，包括已退出學生的限制（FR-7、FR-4.7、EIR-8、NFR-SEC-02）。

#### 4.4.2 Inter-Case Dependencies

TC-BRD-08 使用 `courses` 的退出課程功能（或直接刪除 `Enrollment`）。

#### 4.4.3 Test Items

`board` 的 `Message`、`board_page`、`post_message`、`edit_message`、`delete_message`；`common` 的 `member_required`、`message_author_required`、`message_author_or_course_teacher_required`（SDS 4.4、4.6）。

#### 4.4.4 Prerequisite Conditions

4.0 的共同設定。另建立學生 S3 並加入 C1。TC-BRD-03～09 事先在 C1 建立 S1 的留言 M1 與 S3 的留言 M3；TC-BRD-09 另在 C2 建立留言。

#### 4.4.5 Input Specifications

留言內容 `請問作業一的截止時間？`；編輯後內容 `已解決，謝謝`。

#### 4.4.6 Expected Test Results

見 4.4.8 的表格「預期結果」欄。

#### 4.4.7 Pass/Fail Criteria

4.0 的共同標準。

#### 4.4.8 Test Procedure

建議測試檔：`test_board.py`。

Table 6 - Test Procedure Steps for TC-BRD

| Test Case | 輸入／動作 | 預期結果 | Requirement(s) Tested | pytest 函式 |
| --- | --- | --- | --- | --- |
| TC-BRD-01 | S1 `GET /courses/<C1>/`，再開啟 C1 的留言板 | 課程頁有留言板入口；留言板回應 200 | FR-7.1、EIR-5.2 | `test_brd01_course_has_board` |
| TC-BRD-02 | S1、T1 各在 C1 發表一則留言，再 `GET` 留言板 | 建立兩則留言，作者分別為 S1、T1（由伺服器以登入帳號指定）；每則顯示作者姓名與發表時間；留言板有輸入欄位與「送出」按鈕 | FR-7.2、EIR-8.2、EIR-8.4 | `test_brd02_member_posts_message` |
| TC-BRD-03 | 在 C1 建立三則發表時間不同的留言，S1 `GET` 留言板 | 依發表時間由舊到新列出；頁面沒有回覆特定留言的控制項 | FR-7.3、EIR-8.1 | `test_brd03_messages_flat_oldest_first` |
| TC-BRD-04 | S1 開啟 M1 的編輯表單並儲存；再以 `GET` 開啟 M1 的刪除網址；最後以 `POST` 刪除 | 編輯表單有「儲存」按鈕，內容已更新；`GET` 不刪除；`POST` 後 M1 不存在 | FR-7.4、EIR-8.4、EIR-12.1 | `test_brd04_author_edits_and_deletes_own` |
| TC-BRD-05 | S3 送出 M1 的編輯與刪除 | 都導回 C1 課程頁；M1 內容不變且仍存在 | FR-7.4、NFR-SEC-02 | `test_brd05_student_cannot_modify_others` |
| TC-BRD-06 | T1 送出 M1 的編輯；T1 送出 M1 的刪除 | 編輯導回 C1 課程頁，內容不變；刪除後 M1 不存在 | FR-7.5 | `test_brd06_teacher_deletes_but_cannot_edit_others` |
| TC-BRD-07 | S1、S3、T1 分別 `GET` C1 留言板 | S1 只在 M1 上看到編輯與刪除；S3 只在 M3 上看到；T1 在 M1、M3 上都看到刪除，但都沒有編輯 | EIR-8.3 | `test_brd07_control_visibility` |
| TC-BRD-08 | S1 退出 C1 後，送出 M1 的編輯與刪除 | 都導回 `/`（已不是成員）；M1 內容不變且仍存在 | FR-4.7、FR-7.4、NFR-SEC-02 | `test_brd08_withdrawn_author_cannot_modify` |
| TC-BRD-09 | T1 以 C1 的網址、C2 留言的編號送出刪除 | 導回 C1 課程頁；C2 的留言仍存在 | NFR-SEC-02 | `test_brd09_message_must_belong_to_course` |

#### 4.4.9 Assumptions and Constraints

- 留言板子網址（`/courses/<id>/board/...`）依實作決定。
- TC-BRD-03 直接設定不同的 `created_at`。

### 4.5 TC-ASG：作業（assignments）

#### 4.5.1 Test Objective

驗證作業的建立、編輯、刪除、查看、繳交、遲交、重新繳交、下載、批改、發布成績與繳交狀況總表（FR-8、EIR-9～EIR-11、EIR-14.2、EIR-15.3、DD-1～DD-4、DD-10）。

#### 4.5.2 Inter-Case Dependencies

- TC-ASG-14 的 PDF 規則細節由 TC-COM-02 驗證，TC-ASG-14 只驗證上傳流程會套用這條規則。
- TC-ASG-13 使用 `courses` 的退出課程功能（或直接刪除 `Enrollment`）。

#### 4.5.3 Test Items

`assignments` 的 `Assignment`、`Submission`、`Submission.is_late`、`Submission.record_grade`、`Submission.published_grade`、`AssignmentForm`、`SubmissionForm`、`GradeForm`，以及 SDS 4.5.3 列出的所有 view。

#### 4.5.4 Prerequisite Conditions

4.0 的共同設定。另建立學生 S3 並加入 C1；TC-ASG-13 另建立學生 S4。上傳檔案存放於測試用的暫時資料夾。事先在 C1 建立作業 A1（滿分 100、截止時間為測試資料中的固定時間、附件為一個小型 PDF）。

#### 4.5.5 Input Specifications

| 名稱 | 內容 |
| --- | --- |
| 合法 PDF | 檔名 `hw1.pdf`，內容為幾個位元組的測試資料 |
| 非 PDF | 檔名 `hw1.docx` |
| 過大的 PDF | 檔名 `big.pdf`，大小超過 10,485,760 bytes（10 MB） |
| 分數 | 合法：0、85、100；不合法：-1、101（滿分 100） |

#### 4.5.6 Expected Test Results

見 4.5.8 的表格「預期結果」欄。

#### 4.5.7 Pass/Fail Criteria

4.0 的共同標準。檔案相關的測試另需確認：下載的內容與上傳的內容逐位元組相同；被刪除或覆蓋的檔案已不在暫時資料夾中。

#### 4.5.8 Test Procedure

建議測試檔：`test_assignments_manage.py`（TC-ASG-01～05、16～18）、`test_assignments_submit.py`（TC-ASG-06～09、14）、`test_assignments_grade.py`（TC-ASG-10～13、15）。

Table 7 - Test Procedure Steps for TC-ASG

| Test Case | 輸入／動作 | 預期結果 | Requirement(s) Tested | pytest 函式 |
| --- | --- | --- | --- | --- |
| TC-ASG-01 | T1 開啟 C1 的建立作業表單，送出標題、說明、截止時間、滿分與合法 PDF 附件 | 表單有標題、說明、截止時間、滿分、附件欄位與「建立作業」按鈕；建立屬於 C1 的作業 | FR-8.1、EIR-9.3 | `test_asg01_teacher_creates_assignment` |
| TC-ASG-02 | T1 建立不附附件的作業；S1 開啟該作業與 A1 的內容頁 | 不附附件也能建立；沒有附件的作業不顯示下載按鈕，A1 顯示下載按鈕（DD-4） | FR-8.1、FR-8.3、EIR-9.2 | `test_asg02_attachment_optional` |
| TC-ASG-03 | T1 開啟 A1 的編輯表單並儲存新標題；再以 `GET` 開啟刪除網址；最後以 `POST` 刪除 | 編輯表單有「儲存」按鈕，標題已更新；`GET` 不刪除；`POST` 後 A1 不存在 | FR-8.2、EIR-9.3、EIR-12.1 | `test_asg03_teacher_edits_and_deletes` |
| TC-ASG-04 | S1 在 A1 得 85 分；T1 把 A1 的滿分改為 80，再改為 85 | 改為 80：拒絕儲存，滿分欄旁有錯誤原因，滿分仍為 100；改為 85：儲存成功（DD-10） | FR-8.2、FR-8.9 | `test_asg04_max_score_not_below_given_scores` |
| TC-ASG-05 | S1 開啟 C1 的作業列表與 A1 的內容頁，並下載附件 | 列表顯示 A1 的標題與截止時間；內容頁顯示說明與滿分；下載的內容與上傳的附件相同 | FR-8.3、EIR-9.1、EIR-9.2、EIR-14.2、EIR-15.3 | `test_asg05_member_views_and_downloads` |
| TC-ASG-06 | S1 開啟 A1，並上傳合法 PDF 繳交 | 作業頁有檔案上傳控制項與繳交按鈕；建立一筆 S1 的 `Submission`，檔案存在 | FR-8.4、EIR-10.1、EIR-15.3 | `test_asg06_student_submits_pdf` |
| TC-ASG-07 | 分別建立繳交時間「晚於」「等於」「早於」截止時間的繳交；之後把截止時間延後到最晚的繳交之後；S1 開啟作業頁、T1 開啟繳交狀況總表 | 晚於：`is_late` 為真，學生端與教師端都顯示「遲交」；等於、早於：不是遲交（DD-2）；延後截止時間後，原本遲交的繳交不再顯示「遲交」 | FR-8.5、FR-8.2、EIR-10.2 | `test_asg07_late_submission` |
| TC-ASG-08 | S1 已繳交且 T1 已給 85 分；S1 在截止時間後重新繳交另一個 PDF | 仍只有一筆 `Submission`，檔案與繳交時間已更新，舊檔已刪除；分數仍為 85（DD-1）；新的繳交顯示「遲交」 | FR-8.6 | `test_asg08_resubmit_overwrites` |
| TC-ASG-09 | T1 下載 S1 的繳交檔案；S3 開啟同一個下載網址 | T1 下載的內容與 S1 上傳的相同；S3 導回 C1 課程頁 | FR-8.7、EIR-11.2、EIR-14.2、EIR-15.3 | `test_asg09_teacher_downloads_submission` |
| TC-ASG-10 | T1 對 S1 的繳交送出分數 85 與評語 `寫得很好` | 表單有「儲存」按鈕；該繳交的分數為 85、評語為 `寫得很好` | FR-8.8、EIR-11.2 | `test_asg10_teacher_grades` |
| TC-ASG-11 | T1 依序送出分數 -1、101、0、100 | -1、101 都拒絕儲存，分數欄旁有錯誤原因，分數不變；0、100 都儲存成功 | FR-8.9、EIR-11.3 | `test_asg11_score_out_of_range_rejected` |
| TC-ASG-12 | T1 給 S1 85 分與評語；S1 開啟作業頁；T1 以 `GET` 開啟發布成績的網址；T1 以 `POST` 發布成績；S1 再開啟作業頁；S1 對發布成績的網址送出 `POST` | 發布前 S1 看到「成績尚未發布」、看不到分數與評語；T1 以 `GET` 開啟時不發布；`POST` 發布後 S1 看到「85 / 100」與評語；T1 的作業頁有「發布成績」按鈕，S1 的沒有；S1 送出發布時導回 C1 課程頁，發布狀態不變 | FR-8.10、EIR-10.3、EIR-11.4、EIR-12.1 | `test_asg12_grades_visible_after_publish` |
| TC-ASG-13 | S1 已繳交並得 85 分；S3 未繳交；另一位學生 S4 繳交後退出 C1；T1 開啟 A1 的繳交狀況總表 | 列出 S1（已繳交、分數 85）與 S3（未繳交）；未給分者顯示「未評分」；不列出 S4（DD-3） | FR-8.11、EIR-11.1 | `test_asg13_status_table` |
| TC-ASG-14 | T1 以非 PDF、過大的 PDF 當附件建立作業；S1 以非 PDF、過大的 PDF 繳交 | 都拒絕：不建立作業、不建立或修改 `Submission`；上傳欄位旁有錯誤原因；上傳控制項標示只接受單一 PDF、上限 10 MB | FR-8.12、FR-8.13、EIR-9.4 | `test_asg14_upload_rejects_non_pdf_or_too_large` |
| TC-ASG-15 | 成績發布後，T1 把 S1 的分數改為 90、評語改為 `已更正`；S1 開啟作業頁 | S1 立即看到「90 / 100」與新評語，不需再次發布 | FR-8.14、EIR-10.3、EIR-11.2 | `test_asg15_edit_after_publish` |
| TC-ASG-16 | S1、S3 都已繳交且 S1 已評分；T1 刪除 A1 | A1 的所有 `Submission`（含分數與評語）都被刪除，暫時資料夾中的繳交檔案都已刪除 | FR-8.15 | `test_asg16_delete_removes_submissions` |
| TC-ASG-17 | S1 開啟建立作業、編輯、刪除、繳交狀況總表、批改的網址；T1 以 C1 的網址、C2 作業的編號開啟作業頁；S1 以 C1 的網址、C2 作業的編號繳交 | S1 都導回 C1 課程頁且資料不變，作業頁看不到建立、編輯、刪除控制項；T1 導回 C1 課程頁；S1 的繳交不被建立 | EIR-9.3、NFR-SEC-02 | `test_asg17_assignment_permissions` |
| TC-ASG-18 | T1 開啟 A1 的作業頁；S1 繳交後開啟 A1 的作業頁 | T1 的頁面包含刪除作業的確認說明，說明所有繳交檔案、分數與評語將一併刪除；S1 的頁面包含重新繳交（覆蓋已繳交檔案）的確認說明 | FR-8.2、FR-8.6、FR-8.15、EIR-12.1、EIR-12.2 | `test_asg18_confirmation_texts` |

#### 4.5.9 Assumptions and Constraints

- 作業子網址（`/courses/<id>/assignments/...`）依實作決定。
- 「10 MB」依團隊決定（PR #16 審查）為 10 × 1024 × 1024 = 10,485,760 bytes；臨界值由 TC-COM-02 測試，TC-ASG-14 的過大檔案取超過 10,485,760 bytes 的大小。
- TC-ASG-07 直接設定 `submitted_at` 與 `due_at`，不依賴執行當下的時間；時區依 DD-7 為 Asia/Taipei。
- 重新繳交的確認對話框顯示時機（只在已繳交時出現）需要瀏覽器，TC-ASG-18 只檢查頁面包含說明文字；說明文字寫在頁面的 HTML 中，與 TC-CRS-25 相同（SD 已確認，#16 審查）。

### 4.6 TC-COM：權限、PDF 檢查、密碼規則（common）

#### 4.6.1 Test Objective

驗證核心模組 `common`：密碼規則、PDF 檢查、權限函式與所有裝飾器的導向規則（NFR-SEC-01、NFR-SEC-02、FR-8.12、FR-8.13、DD-5、DD-8、DD-9）。本組是 Coverage 與 Mutation Score 的量測對象（workflow 第 5 節），因此每條測試案例都要涵蓋「通過」與「不通過」兩種結果，以及 4.6.5 列出的邊界輸入。

#### 4.6.2 Inter-Case Dependencies

無。TC-ACC-04、TC-ASG-14 與 4.2～4.5 的權限測試在整合層級使用本組驗證的函式。

#### 4.6.3 Test Items

`common` 的 `validate_password_rule`、`validate_pdf`、`is_teacher`、`is_course_teacher`、`is_member`、`teacher_required`、`student_required`、`member_required`、`course_teacher_required`、`message_author_required`、`message_author_or_course_teacher_required`（SDS 4.6、module-list.md）；專案設定的 `handler404`（SDS 4.6.2）。

#### 4.6.4 Prerequisite Conditions

4.0 的共同設定，另在 C1 建立 S1 的留言 M1、學生 S3（C1 成員）的留言 M3、公告與作業，並在 C2 建立公告、留言、作業與繳交。裝飾器的測試以 Django 的 `RequestFactory` 建立請求，套用在只回傳 200 的測試用 view 上，不依賴各 app 的 view。

#### 4.6.5 Input Specifications

| 名稱 | 內容 |
| --- | --- |
| 密碼 | `abc1234`（7 個字元）、`abcdefgh`（只有英文）、`12345678`（只有數字）、`abcd1234`（合法）、`password1`（合法）；`abcd1234` 與 `password1` 都在 Django 預設的常見密碼清單中，用來確認依 DD-5 沒有套用該規則 |
| 檔案 | `a.pdf`、`a.PDF`、`a.docx`、`a.pdf.exe`、剛好 10,485,760 bytes 的 PDF、10,485,761 bytes 的 PDF |
| 使用者 | T1、T2、S1、S2、S3（見 4.0、4.6.4） |

#### 4.6.6 Expected Test Results

見 4.6.8 的表格「預期結果」欄。導向目的地依 4.0 的共同標準與 SDS 4.6.2。

#### 4.6.7 Pass/Fail Criteria

4.0 的共同標準。另外，`common` 實作 PR 須附上 mutmut 結果（workflow 第 4 節）；分數偏低時，審查者可要求補測試後再合併。

#### 4.6.8 Test Procedure

建議測試檔：`test_common_password.py`（TC-COM-01）、`test_common_pdf.py`（TC-COM-02）、`test_common_permissions.py`（TC-COM-03～11）。

Table 8 - Test Procedure Steps for TC-COM

| Test Case | 輸入／動作 | 預期結果 | Requirement(s) Tested | pytest 函式 |
| --- | --- | --- | --- | --- |
| TC-COM-01 | 以 4.6.5 的五個密碼分別呼叫 `validate_password_rule` | `abc1234`、`abcdefgh`、`12345678` 拋出錯誤；`abcd1234`、`password1` 不拋出錯誤（DD-5：只使用 NFR-SEC-01 的規則） | NFR-SEC-01、FR-1.4 | `test_com01_password_rule` |
| TC-COM-02 | 以 4.6.5 的檔案分別呼叫 `validate_pdf` | `a.pdf`、`a.PDF`、10,485,760 bytes 的 PDF 不拋出錯誤；`a.docx`、`a.pdf.exe` 拋出「只接受 PDF 檔案」；10,485,761 bytes 的 PDF 拋出「檔案不可超過 10 MB」 | FR-8.12、FR-8.13、EIR-12.4、NFR-COM-02 | `test_com02_validate_pdf` |
| TC-COM-03 | 以 T1、T2、S1、S2 對 C1 呼叫 `is_teacher`、`is_course_teacher`、`is_member` | `is_teacher`：T1、T2 為真，S1、S2 為假；`is_course_teacher`：只有 T1 為真；`is_member`：T1、S1 為真，T2、S2 為假 | NFR-SEC-02、FR-4.7 | `test_com03_permission_functions` |
| TC-COM-04 | 以 T1、S1 呼叫套用 `teacher_required` 的測試 view | T1 回應 200；S1 導回 `/` | FR-3.1、NFR-SEC-02 | `test_com04_teacher_required` |
| TC-COM-05 | 以 S1、T1 呼叫套用 `student_required` 的測試 view | S1 回應 200；T1 導回 `/` | FR-4.1、NFR-SEC-02 | `test_com05_student_required` |
| TC-COM-06 | 以 T1、S1、T2、S2 呼叫套用 `member_required`、網址為 C1 的測試 view；再以 T1 呼叫網址為不存在課程編號的同一 view | T1、S1 回應 200；T2、S2 導回 `/`；課程不存在時導回 `/` | FR-4.7、NFR-SEC-02 | `test_com06_member_required` |
| TC-COM-07 | 以 T1、S1、T2 呼叫套用 `course_teacher_required`、網址為 C1 的測試 view | T1 回應 200；S1（成員但不是教師）導回 C1 課程頁；T2（不是成員）導回 `/` | NFR-SEC-02 | `test_com07_course_teacher_required` |
| TC-COM-08 | 以 S1、S3、T1 呼叫套用 `message_author_required`、網址為 C1 與 M1 的測試 view | S1（作者）回應 200；S3、T1（不是作者的成員）導回 C1 課程頁 | FR-7.4、NFR-SEC-02 | `test_com08_message_author_required` |
| TC-COM-09 | 以 S1、T1、S3 呼叫套用 `message_author_or_course_teacher_required`、網址為 C1 與 M1 的測試 view | S1（作者）、T1（課程教師）回應 200；S3 導回 C1 課程頁 | FR-7.4、FR-7.5、NFR-SEC-02 | `test_com09_author_or_course_teacher_required` |
| TC-COM-10 | 以 T1 呼叫網址為 C1、資料編號屬於 C2 的測試 view（公告、留言、作業各一次）；以 T1 呼叫網址為 C1 的作業、但繳交屬於另一份作業的測試 view；以 T1 呼叫資料編號不存在的測試 view；以 T2 呼叫網址為 C1、資料屬於 C2 的測試 view | 資料不屬於網址中的課程（或繳交不屬於網址中的作業）時，T1 導回 C1 課程頁；資料不存在時導回 `/`；T2 不是 C1 成員，導回 `/` | NFR-SEC-02 | `test_com10_resource_must_belong_to_course` |
| TC-COM-11 | 在 `DEBUG = False` 下，以 T1 `GET` 一個不存在的網址 | 導回 `/`（`handler404`，DD-9） | NFR-SEC-02 | `test_com11_unknown_url_redirects_to_course_list` |

#### 4.6.9 Assumptions and Constraints

- 「10 MB」SRS、SDS 未定義位元組數，依團隊決定（PR #16 審查）採用 10 × 1024 × 1024 = 10,485,760 bytes；TC-COM-02 以剛好 10,485,760 bytes（通過）與 10,485,761 bytes（不通過）測試臨界值。
- Django 只有在 `DEBUG = False` 時才使用 `handler404`，TC-COM-11 需在測試中覆寫這個設定。
- 人寫版（SD）與 Agent 版（QA）都依本組撰寫；Agent 版的指令須明確要求不讀 `tests/human/`（workflow 第 5 節）。

## Appendix A: Glossary

Table 9 - Glossary

| Term | Acronym | Definition |
| --- | --- | --- |
| Software Requirements Specification | SRS | 軟體需求規格書，`docs/SRS.md` |
| Software Design Specification | SDS | 軟體設計規格書，`docs/SDS.md` |
| Test Case Specification | STS | 本文件，`docs/STS.md` |
| Design Decision | DD | SRS 未明定、設計時決定的行為，見 architecture.md 第 7 章 |
| Test-Driven Development | TDD | 先寫會失敗的測試，再實作到測試通過 |
| Agent PR | — | AI Agent 自己 commit、自己開的 PR（workflow 第 8 節） |
| Fixture | — | 測試開始前建立的共同測試資料（4.0） |
| Mutation Score | — | 把程式做小幅修改（mutant）後，被測試抓到的比例；用來評估測試本身的品質 |
| 導回 | — | 伺服器以重新導向把使用者帶到另一個頁面，不顯示錯誤頁（DD-9） |

## Appendix B: Referenced Documents

Table 10 - Referenced Documents

| Document Name | Document Location and/or URL | Issuance Date |
| --- | --- | --- |
| Software Requirements Specification v1.0 | `docs/SRS.md` | 11/09/2026 |
| Software Design Specification v1.0 | `docs/SDS.md` | 12/10/2026 |
| Architecture（架構設計，含 DD-1～DD-10） | `docs/architecture.md` | 12/10/2026 |
| 模組清單（設計 v2） | `docs/module-list.md` | —（文件未標日期） |
| 工作流程（期末專案） | `docs/waterfall-workflow.md` | 12/13/2026 |
| HW5 Part B 課碼產生測試 | `src/tests/agent/test_course_codes.py` | 12/07/2026 |
| Test Case Specification 範本 | Moodle 課程頁（CMS TLC 範本） | — |
| 6_Testing、7_Refactoring 課程投影片 | Moodle 課程頁 | — |
