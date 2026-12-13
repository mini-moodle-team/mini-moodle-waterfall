# Mini Moodle Waterfall 組：工作流程

> 最後修改：2026/12/13（期末專案）
> 本文件以 PR 送審，三人在 PR 中 Approve 或留言表示同意、QA 審查後 Merge，即為期末的分工與工作流定案。

## 1. 階段總覽

原則上每個階段結束後才進入下一階段（Waterfall）。

| 順序 | 階段 | 時間 | 內容與產出 | 結束方式 | 狀態 |
| --- | --- | --- | --- | --- | --- |
| **期中專案** | | | | | |
| 1 | 需求獲取 | 10/28～11/1 | 問卷、需求決定表（`docs/elicitation-notes/`） | 決定表 PR 審查（#1） | 完成 |
| 2 | SRS | 10/31～11/9 | `docs/SRS.md` v1.0 | 三人簽核（11/9，#5） | 完成 |
| 3 | UML | 11/10 | 使用案例圖、類別圖、活動圖 | PR 審查（#6） | 完成 |
| 4 | 架構雛形 | 11/11 | `docs/architecture.md`（技術選型、設計決定 DD-1～DD-9）、請求流程圖 | PR 審查（#7） | 架構文件完成；雛形程式未實作，併入期末實作 |
| **HW5** | | | | | |
| 5 | 設計 | 12/5～12/10 | UML 修正、模組架構圖、`docs/module-list.md`、`docs/SDS.md` v1.0、AI 設計審查（新增 DD-10） | SDS 三人簽核（12/10，#14） | 完成 |
| **期末專案** | | | | | |
| 6 | STS | | 依 Moodle 範本寫測試規格；每條測試案例對到一個 SRS 需求 ID，且是自動化測試 | 三人簽核 | 未開始 |
| 7 | 實作 | | 照 STS 先寫會失敗的測試 → Agent 實作 → 人審 → Merge | 所有測試通過 | 未開始 |
| 8 | 測試 | | 執行所有測試，量核心模組 `common` 的 Coverage 與 Mutation Score，人寫與 Agent 寫的測試分開計算 | 數據整理完 | 未開始 |
| 9 | 重構 | | 至少 3 個 Code Smell；一個用 IDE 手動重構、一個用 Agent 重構 | 完成且測試通過 | 未開始 |
| 10 | SDS 更新 | | 依實際實作修改 SDS 並升版，記入 Version History | 三人簽核 | 未開始 |
| — | 共同項目 | | 報告、簡報、Demo、one page ai-usage-log、AI in our process、Agent PR 統計、附錄、組員分工表 | — | 未開始 |

「測試」階段（第 8 階段）是在實作完成後，統一量測 `common` 的 Coverage 與 Mutation Score，並比較人寫與 Agent 寫的測試。**撰寫測試屬於實作階段（第 7 階段）**：依 STS 先寫測試，再由 Agent 實作；實作期間 CI 每次都會執行測試。

## 2. 分工

| 角色 | 工作 | 負責模組 |
| --- | --- | --- |
| RA | 定工作流；SRS 更新（有需求變更時）；審 STS 並簽核；審 SDS 更新並簽核；整理所有 Agent PR（含被拒絕的） | `announcements`、`courses`、`assignments` |
| SD | Django 骨架＋CI；所有 Model；`common` 人寫測試；審 STS 並簽核；重構；更新 SDS | `accounts`、`common` |
| QA | 寫 STS；`common` Agent 測試；PR 主要審查者；測試階段（量 `common` 的 Coverage、Mutation Score）；審 SDS 更新並簽核 | `board` |

**負責模組**：該 Django app 從測試到合併進 main，由負責人推動與把關（叫 Agent 寫測試 → 審 → 叫 Agent 實作 → 審 diff → 開 PR → 處理審查 → 記錄）。不必每行自己寫，但完成後是該模組的聯絡人。

## 3. 工作順序

1. **STS 與骨架（同時進行）**：QA 寫 STS，RA、SD 審查並簽核；SD 建 Django 骨架與 CI（自訂 `User` 要在第一次 migrate 前定好，並一併更新 `src/pytest.ini`）
2. **基礎（STS 簽核後）**：`common` 的兩套測試 → 所有 Model → `common` 實作
3. **模組（基礎完成後同時進行）**：各負責人完成自己的模組；等待基礎期間，可先照 STS 準備自己模組的測試
4. **測試與重構**：QA 量測、SD 重構（重構 `common` 前先記下重構前的數據）
5. **SDS 更新**：SD 撰寫，RA、QA 審查並簽核
6. **整理 Agent PR、共同項目**

## 4. 實作流程（TDD）

依期末投影片：人寫或審查會失敗的測試 → Agent 在 branch 實作到通過 → 人審 diff → Merge。

- **Agent 不得修改或刪除測試**。實作過程中 Agent 改了測試，就 revert 重做
- PR 要小：一個模組一個 PR（`common` 例外，見下表），太大再拆
- 測試依 STS 撰寫，一條 STS 測試案例對應一個 pytest 測試函式，函式的 docstring 或名稱註明 STS 測試案例 ID
- **核心模組先看 Mutation Score 再審查**：`common` 實作 PR 由 SD 跑一次 mutmut（只量 `common/`），結果附在 PR 說明；分數偏低（由審查者判斷）代表測試抓不到錯，審查者可要求補測試後再合併

### 測試與實作的 PR 拆法

| | `common`（核心模組） | 其他模組 |
| --- | --- | --- |
| 做法 | 分開：人寫測試 PR、Agent 測試 PR 先合併，再開實作 PR | 同一個 PR、兩個 commit：先 commit 測試 → 負責人在 Agent 實作前審過 → Agent 實作再 commit |
| 原因 | 兩套測試來自不同人，要分開比較，且都要在實作前完成 | 測試與實作由同一個負責人推動；`common` 實作合併後 CI 已是必要檢查，只有測試的 PR 無法合併 |
| 審查時確認 | 實作 PR 的 Files changed 沒有 `tests/` | 實作那個 commit 沒有修改 `tests/` |

## 5. 核心模組與測試

- **核心模組：`common`**。所有模組的權限檢查與安全規則（NFR-SEC-01 密碼規則、NFR-SEC-02 權限、FR-8.12～FR-8.13 上傳檔案檢查）集中於此，任何錯誤都會影響整個系統；邏輯多為判斷式，適合量 Mutation Score
- **`common` 兩套測試**
  - 人寫版：SD 撰寫
  - Agent 版：QA 用 Agent 起草，開成 Agent PR；不得參考人寫版，給 Agent 的指令要明確要求不讀 `tests/human/`
  - 兩套都照同一批 STS 測試案例，在 `common` 實作前完成
- **其他模組**：Agent 照 STS 起草測試，模組負責人審查（符合「人寫或審查」），不另寫人寫版
- **測試資料夾**

  ```text
  src/tests/
  ├── human/    人寫的測試（例如 test_common_password.py）
  └── agent/    AI 起草的測試（就算人改過也算；HW5 的 test_course_codes.py 含 AI 起草的測試，放這裡）
  ```

  檔名依 app 與功能命名：`test_<app>_<功能>.py`
  同一個測試檔只能有一種來源；人要補測試時另開 `human/` 的檔案，AI 要補測試時另開 `agent/` 的檔案（期末 PDF 要求兩種測試放在不同檔案）
- **量測範圍**：Coverage 與 mutmut 只量 `common/`，人寫與 Agent 測試分開跑（例如 `pytest tests/human --cov=common`）
- 測試階段若需要補測試，**先記下原始數據**，報告寫「補測前 → 補測後」

## 6. CI

- GitHub Actions 在每次 PR 與新 commit 自動執行 repo 內所有 pytest（人寫與 Agent 測試一起跑），結果顯示在 PR 頁面
- CI 只執行既有測試；Mutation Score（mutmut）執行太慢，不放進 CI，只在 `common` 實作 PR 與測試階段手動執行
- **CI 何時成為必要檢查**：`common` 實作 PR 合併之後
  - 在此之前，審查者自行查看 CI 結果
  - `common` 測試合併後到 `common` 實作合併前，main 上的 `common` 測試會失敗，這段期間的 PR CI 會是紅叉；審查者確認失敗的只有 `common` 測試即可

## 7. 審查與簽核

### 審查

- main 需至少一人 Approve 才能 Merge；**只有人可以 Merge**
- QA 以外的人開的 PR（包括他們叫 Agent 開的 Agent PR）原則上由 QA 審查；QA 自己開的或叫 Agent 開的 PR ，依情況由 RA 或 SD 審查
- 審查者在 PR 審查中寫明決定與理由（Agent PR 必填，供統計拒絕原因）

### AI 輔助審查

- 可以：讓 AI 先讀 diff、列出可能的問題、對照 STS／SDS、起草審查意見
- 必須由人做：確認問題是否成立、寫下決定與理由、Approve、Merge
- 不要用寫程式的同一個 Agent 對話來審查
- 審查使用 AI 也要記入 `ai-usage-log.md`

### 簽核

- 只有 **STS** 與 **SDS 更新**需要簽核，三人都簽（作者也簽），與 SRS v1.0、SDS v1.0 相同
- STS 與 SRS、SDS 一樣放 Version History、Review History、Approval History 三張表
- 實作、測試、重構、整理 PR 走 PR 審查＋CI，不需簽核

## 8. AI 使用紀錄與 Agent PR

### 名詞

- **AI 使用**：所有用到 AI 的情況
- **Agent PR**：Agent 工具**自己 commit、自己開的 PR**，不論哪個階段。請 AI 在聊天中起草、由人自己開的 PR 不算

### 紀錄放在哪裡

| 位置 | 內容 |
| --- | --- |
| `ai-log/ai-usage-log.md` | 所有 AI 使用，包括 Agent PR |
| 報告與簡報（共用文件） | Agent PR 統計、AI in our process、one page ai-usage-log |
| 報告附錄 | 每個 Agent PR 的 prompt 與對話紀錄 |

AI 起草測試時（不論是否為 Agent PR），log 那一列的「採用內容」寫出測試檔名。

### Agent PR 規則

- **標記**：加 `agent` label，分支用 `agent/` 前綴並依內容命名（例如 `agent/courses-join`，不用人名）
- **紀錄**：Agent 在同一個 PR 起草 `ai-usage-log.md` 的那一列（日期、階段、PR、工具、詢問內容、採用內容先寫 Agent 做了什麼，審查後由人修正）；「修改或拒絕內容」「理由」「人工審查者」「時間影響」由人填寫
- **對話紀錄**：開 PR 當下就匯出並保存（報告附錄要用），以 PR 編號命名（`PR-15.md`；同一個 PR 有多段對話時，用 `PR-15-1.md`、`PR-15-2.md`）
- - **PR 說明**：叫 Agent 開 PR 時，要求它照 `.github/pull_request_template.md` 撰寫 ；「測試與實作」由負責人勾選；人可以勾選或在後面補充，但不要刪改 Agent 寫的內容

### 被拒絕的 Agent PR

被關閉、未合併的 Agent PR，紀錄不會進 main。實作與重構結束後、寫報告前，由 RA 開一個整理 PR，補上這些 PR 在 `ai-usage-log.md` 的紀錄。

## 9. 需求變更（沿用 SRS v1.0 簽核後的規則）

- 決定表為需求獲取階段的紀錄，不再更新
- 需求變更直接修改 SRS 並開 PR 送審；新增或修改的需求，來源寫「變更：PR #編號」
- 變更原因記錄在 SRS Version History 的「修改原因」欄
- 變更影響 SDS、STS 或測試時，在 PR 描述中說明影響範圍

## 附錄：期中紀錄

期中的 SRS 分工、UML 與架構雛形分工見本文件 2026/11/4 版本的 Git 歷史。
