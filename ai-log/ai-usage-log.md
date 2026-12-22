# AI Usage Log

> 「階段」欄使用 `docs/waterfall-workflow.md` 階段總覽的名稱（另有「工作流」「SRS 變更」「共同項目」）；「PR」欄填 PR 編號，Agent PR 填 `#編號（Agent）`，沒有 PR 填「—」。

| 日期 | 階段 | PR | 工具/模型 | 詢問內容 | 採用內容 | 修改或拒絕內容 | 理由 | 人工審查者 | 時間影響(估計) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10/28 | 需求獲取 | — | Claude | 起草需求獲取問卷題目 | 七個區段、32 題架構 | 刪除 Email 登入與忘記密碼；新增「一個帳號能否有多種身分」 | 系統不寄信；參考 Agile 組設計 | RA；PR 由 QA、SD 審查 | 節省約2小時 |
| 10/30 | 需求獲取 | — | Claude | 統計問卷票數並起草需求決定表 | 票數統計、5 項矛盾的標記 | D-11 推翻票面多數；D-06 新增系所代碼；D-12 加入學生退出 | 以「實作最簡單、先做出可用系統」為原則由 RA 決定。D-02 原標記為票面矛盾，審查時 SD 更正選項，最終 2:1 採帳號層級固定身分 | RA；PR 由 QA、SD 審查 | 節省約1小時 |
| 10/31 | SRS | — | Claude | 依決定表起草第 1 章 Introduction | 1.1～1.5 的架構與內容 | — | 1.2 產品價值沒有問卷來源，屬 AI 自行產生；RA 審閱後採用 | RA | 節省約1小時 |
| 10/31 | SRS | — | Claude | 依決定表起草第 2 章 FR | 50 條 FR，含 15 條「補充」的錯誤處理與邊界情況 | 原 FR-8.6（分數範圍檢查）一度刪除，11/4 檢查時恢復為 FR-8.9 | 恢復原因：當時誤解滿分定義；其餘補充項目確認後保留，來源標為「補充」以區分問卷來源 | RA | 節省約4小時 |
| 10/31 | SRS | — | Claude | 填寫 FR 優先度 | — | AI 未填優先度 | 課程投影片指出優先度不可交給 AI；由 RA 自訂規則並填寫 | RA | 無明顯節省 |
| 10/31 | SRS | — | Claude | 詢問課碼如何產生、學生如何取得 | 新增 FR-3.10 | AI 起草的 FR 遺漏「教師在哪裡看到課碼」 | RA 追問時發現需求不完整 | RA | 節省約15分鐘 |
| 10/31 | SRS | — | Claude | 學生加入後能否看到課碼 | AI 列出兩種做法的差別 | FR-3.10 改為向所有成員顯示課碼，課碼狀態另立 FR-3.11 只給教師 | RA 決定學生也看得到，方便轉告同學；被濫用時可暫停課碼 | RA | 節省約15分鐘 |
| 10/31 | SRS | — | Claude | 起草第 5 章 Assumptions and Dependencies | 7 條假設、5 條相依性 | AS-1 依審查意見補上「團隊接受此限制」與「教師驗證機制列為未來功能」 | 決定表 PR 審查時 QA、SD 要求記錄 D-01 的風險 | RA；QA、SD 審查 | 節省約1小時 |
| 10/31 | SRS | — | Claude | 起草第 6 章 Definitions and Acronyms | 依前幾章用詞整理名詞與縮寫 | 無 | — | RA | 節省約1小時 |
| 11/4 | SRS | — | Claude | 檢查第 1 章 | 1.1 補上教師驗證機制、助教角色為未來功能 | — | RA 發現審查後新增的未來功能沒有同步到第 1 章 | RA | 節省約5分鐘 |
| 11/4 | SRS | — | Claude | 潤飾 RA 自寫的 1.2 產品價值 | 用詞統一（老師→教師）、補上好處說明 | 修正「教師與同學都可編輯留言」 | 與 D-21、FR-7.4、FR-7.5 衝突；RA 最後刪除權限細節，只保留到「都看得到」 | RA | 節省約5分鐘 |
| 11/4 | SRS | — | Claude | 檢查第 2 章 | 補上 FR-8.3（學生查看作業）、FR-8.7（教師下載繳交檔案）；修正重新繳交（現 FR-8.6）與 D-25 不一致、FR-4.7 與 FR-7.1 優先度矛盾、2 處來源標示 | — | AI 起草時遺漏作業功能；RA 依「實作最簡單」原則決定另外 5 項未定義情況（留言排序、截止後重交、退出後資料保留、作業編輯刪除、重複手動加入） | RA | 節省約30分鐘 |
| 11/4 | SRS | — | Claude | 優先度規則 | — | 拒絕 AI 的「補充為 Medium／Low，權限類例外」寫法 | RA 改為「補充需求由 RA 個別決定」，規則較簡單且不需逐條列例外；RA 自行調整 FR-2.4、FR-3.5、FR-4.7 | RA | 無明顯節省 |
| 11/07 | SRS | — | Claude | 依第 2 章 FR 起草 3.1 使用者介面需求 | 依畫面分組、來源欄對應 FR、確認對話框清單 | 密碼欄位加顯示／隱藏切換；登出改放帳號資訊頁；教師端也顯示遲交標記 | 減少版面雜亂與誤觸；與 FR-2.2 一致 | SD；PR 由 RA、QA 審查 | 節省約2小時 |
| 11/07 | SRS | — | Claude | 起草 3.2 硬體、3.3 軟體、3.4 通訊介面 | 單一 EIR- 編號；3.2 至 3.4 採通用寫法；優先度沿用來源 FR 最高者 | EIR-12.3、13.1、13.2、15.4 優先度改為 Medium | 技術選型未定；登入逾期與 HTTPS 留到第 4 章 | SD；PR 由 RA、QA 審查 | 節省約1.5小時 |
| 11/08 | SRS | — | Claude | 處理 PR #3、#4 衝突，整理 SD 的 4 個需求問題選項 | 以 PR #4 為主、關閉 #3；各選項的實作難度比較 | AI 原建議 QA 的 PR 保留第 4 章，RA 指出與分工衝突，改為關閉 #3；FR 寫法改為原 FR 不動、新增 FR-8.12～8.15 | 4 題由 RA 依「實作最簡單」原則決定 | RA；QA 審查 PR #4 | 節省約 1 小時 |
| 11/08 | SRS | — | Claude | 解讀 RA 回覆，並依新增的 FR-4.6、FR-8.12 至 FR-8.15 修改 EIR | EIR-3.4、9.4、11.2、12.1、12.2 引用新 FR；EIR-14.3 改為只寫 Chrome 最新穩定版 | EIR-10.3 為 AI 額外建議，RA 回覆未列出 | 讓 FR-8.14 有對應的介面需求 | SD；PR 由 RA、QA 審查 | 節省約15分鐘 |
| 11/08 | SRS | — | Claude | 對照 QA 的第 3 章草稿，找出 EIR 缺少的內容並更新 | 新增 EIR-1.5、2.4、3.6；EIR-3.1、14.3 補充內容；課程頁改為顯示最新 3 則公告 | EIR-1.5、2.4 的來源 FR 與優先度 AI 推測有誤，已改為 FR-1.8（Low）、FR-2.3（Medium）；3 則公告為 SD 決定 | 補上 QA 草稿有、本版沒有的內容 | SD；PR 由 RA、QA 審查 | 節省約30分鐘 |
| 11/08 | SRS | — | Claude | 參考 QA 的第 4 章草稿撰寫 NFR | 保留 QA 的 5 條 NFR，補上優先度並移除狀態欄 | NFR-COM-01、COM-02 改為與 EIR-14.3、12.4 一致；NFR-SEC-02 來源改為具體 FR | 來源需可追溯；FR-1.4 改為引用 NFR-SEC-01 | SD；PR 由 RA、QA 審查 | 節省約45分鐘 |
| 11/08 | SRS | — | Claude | 從需求範圍審查 PR #4 第 3、4 章 | 找出 EIR-5.2 與 FR-6.3 不一致、EIR-12.3 超出範圍、六處表單缺按鈕 | RA 決定 EIR-5.2 顯示全部公告、刪除 EIR-12.3 | 不納入 FR 未要求的行為 | RA；QA 複查 | 節省約 30 分鐘 |
| 11/08 | SRS | — | Claude | 依 RA 審查意見修改第 3 章 | EIR-5.2、7.1 改為顯示全部公告；刪除 EIR-12.3；EIR-4.1、5.4、7.2、9.3、11.2 補上送出／儲存按鈕，新增 EIR-8.4 | AI 先前建議的「課程頁只顯示最新 3 則公告」被 RA 否決；按鈕名稱由 SD 決定 | 與 FR-6.3 一致；減少實作量；FR 要求的建立、編輯功能需要按鈕 | SD；PR 由 RA、QA 審查 | 節省約15分鐘 |
| 11/09 | SRS | — | Codex | 協助根據 GitHub PR 紀錄整理 SRS 的 Version History、Review History 與 Approval History | 採用版本與審查紀錄的摘要草稿 | Approval History 暫留空白 | PR Approve 不等於 SRS v1.0 簽核，須等三人實際確認後再填 | QA | 節省約15分鐘 |
| 11/10 | UML | — | Claude | 依 SRS v1.0 起草使用案例圖、類別圖、作業流程活動圖（PlantUML） | 三張圖的整體結構與流程 | 刪除「驗證教師驗證碼」（SRS 列為未來功能）；移除 FR 編號；修正語法錯誤；調整版面 | 與 SRS v1.0 範圍一致；圖更易閱讀 | SD 對照 SRS 檢查；PR 由 RA、QA 審查 | 節省約30分鐘 |
| 11/11 | 架構雛形 | — | Claude | 技術選型、SRS 未明定情況的處理、起草架構文件 | Django、SQLite；架構文件與設計決定 DD-1～DD-9 | 不採用 Flask；遲交改為顯示時計算；PDF 只檢查副檔名；沒有權限時直接導回 | 容易理解、實作最簡單、不超出 SRS | SD；PR 由 QA 審查 | 節省約1小時 |
| 11/11 | 架構雛形 | — | Claude | 依設計決定修改類別圖、活動圖，新增請求流程圖 | 遲交改為計算值、附件改為選填；請求流程圖 | 圖片由 SD 自行匯出 | 與架構文件一致 | SD；PR 由 QA 審查 | 節省約30分鐘 |
| 12/5 | 設計 | — | Claude | 對照 SRS 與架構文件檢查 UML；起草模組架構圖與模組清單（HW5 用）；依 PR 審查意見修改 | 類別圖、活動圖、請求流程圖的修正；architecture.puml、module-list.md；view 簽章補上 course_id、複合權限檢查 | AI 建議附件改為必填，已改回選填；permissions 改回 common 並補上對各 app 的相依 | 已是設計決定 DD-4；與架構文件一致；依審查意見修正 | SD；PR 由 QA、RA 審查 | 節省約2小時 |
| 12/05 | 設計 | — | Claude | 依 SDS 範本、SRS v1.0、architecture.md、module-list.md（PR #8）起草 SDS 骨架、第 1 章、4.2、4.6、第 5、6 章，以及「以課碼加入課程」循序圖（PlantUML） | 全部章節骨架（範本每個模組 6 小節、N/A 寫法）；4.2 的資料模型、加入課程檢查順序、課碼產生演算法、介面表與需求對應；4.6 的權限檢查流程與驗證函式；SOUP 表；第 6 章標 N/A | 刪除 4.2.1「日後其他需要課碼的地方共用」；4.6.5 改標 N/A 並刪除 AI 分析的威脅表，4.1～4.5 的 x.5 改為引用 4.6.4；刪除負責人註解；AI 起草的 4.3、4.4 移出（屬於其他組員） | 4.2.1 的理由為 AI 自行產生、沒有根據；common 的函式不是對外介面，4.6.5 適用 N/A | RA；PR 由 QA 審查 | 節省約2小時 |
| 12/05 | 設計 | — | Claude | 檢查草稿中哪些內容沒有文件來源 | 列出 12 項推斷；其中裝飾器、網址、檢查順序、form 職責、導向頁面、確認對話框位置 6 項列入 PR 待 SD 確認 | 保留課碼補 0、副檔名不分大小寫、`ValidationError` | 屬於 SD 設計範圍的項目由 SD 決定 | RA | 節省約1小時 |
| 12/06 | 設計 | — | Claude | 依 QA 對 PR #9 的審查意見（第 2～4 點）提出修改建議，經 RA 同意後修改 SDS | 4.1.4、4.5.4 由 N/A 改為說明安全設計；`CourseForm` 拆成建立與設定兩個 Form；4.2.3 補上 Form 的非欄位輸入 | AI 提供「拆成兩個 Form」與「只註明不可修改 `dept_code`」兩種做法，RA 採用拆分 | 拆分後設定頁的 Form 沒有系所代碼欄位，不會誤改 | RA；PR 由 QA 審查 | 節省約30分鐘 |
| 12/07 | 設計 | — | Claude | 依合併後的 #8 與 SD 在 PR #9 的回覆，提出 QA 審查第 1、5 點的修改方案，經 RA 確認後修改 SDS 與循序圖 | 同步 #8：permissions 相依、`validate_pdf` 呼叫者、刪除留言複合裝飾器；依 SD 決定修改網址、檢查順序、成功後導向、確認對話框位置；重新產生循序圖 | AI 另提出 6 項補充修改（如檢查順序理由、權限檢查適用範圍），RA 確認來源與理由後採用 | 避免 SDS 與 #8 的設計不一致，減少 QA 複查時重複指出問題 | RA；PR 由 QA 審查 | 節省約1小時 |
| 12/07 | 設計 | — | Claude | 依 HW5 說明、[R2]、[R3]、[R4] 與 SDS 第 4 章起草 SDS 第 2、3 章 | 2.1～2.3、DD-A～DD-C | 刪除初稿中沒有文件來源的內容：一般知識說明、`config/` 的設定內容、各決策的替代做法、DD-D（文件中沒有 Trade-off） | 第 2、3 章應只描述已定案的設計，不加入推測 | QA；PR 由 SD 審查 | 節省約 1 小時 |
| 12/07 | 設計 | — | OpenAI Codex | 依 SRS v1.0、模組清單和 SDS 草稿寫帳號、公告、留言板和作業四節，並畫登入與繳交作業循序圖。 | 四節和兩張圖放進 PR，供組內審查。 | 先整理兩節和登入圖，之後補齊留言板、作業和繳交圖。把較長的敘述拆成短句。 | 先核對流程、介面和需求編號，再請組員複查。 | 吳定栩；PR #10 由 SD 審查，修正後 Approve | 尚未估計 |
| 12/08 | 設計 | — | OpenAI Codex | 依 PR #10 的 SD 審查意見修正留言刪除權限。 | 在 SDS 4.4、4.6 和模組清單補上成員資格檢查，讓三處的寫法一致。 | — | 退出課程後仍保留留言，但已退出的學生沒有刪除權限。 | SD 複查 PR #10 後 Approve | 尚未估計 |
| 12/09 | 設計 | — | Claude Opus 5.5 | 對照 GitHub 分支與簡報，檢查設計審查 log 的 Evidence 是否確實存在，並提出修改方式 | 檢查 12 條決定中 10 列有 Evidence 的項目，修正 SDS、architecture.md、module-list.md、UML 之間不一致之處；刪除 `__pycache__`、新增 `.gitignore`；PR 說明 | 不採用「把 TEMP.md 內容併入 prompt.md」，改為對照原始對話確認；DD-10 由 SD 從 AI 列出的三種做法中選 A；#12 不採用 AI 原建議的 view 簽名改法 | 附錄只能記錄實際送出的 prompt；DD-10 是設計決定，保留給組員；改簽名會影響 SDS 所有 view | SD；PR 由組員審查 | 節省約 2 小時 |
| 12/10 | 設計 | — | Claude Opus 5.5 | 依 PR #9～#12 的審查紀錄與 commit 歷史起草 SDS 的 Review History 與 Approval History，並依 PR 範本起草簽核 PR 說明 | Review History 的格式與各列內容；Version History 1.0 列的補充；PR 說明 | PR #11 頁面 AI 無法讀取，該列由 SD 依自己的審查留言改寫並補上連結；PR #8 沒有審查紀錄，不列入；AI 建議簽核日期留空、Approve 後再補，SD 決定先填 12/10，日期不符再修改 | 審查紀錄必須對應 PR 上的實際內容，由 SD 逐列對照 PR 頁面確認 | SD；PR 由 RA、QA 審查 | 節省約 30 分鐘 |
| 12/12～12/13 | 工作流 | #15 | Claude | 依期末專案說明與組內決定規劃期末分工與工作流；找出過時內容；起草 workflow、PR 模板、README、STS 骨架與 PR 說明，修改 ai-usage-log、architecture.md、module-list.md | 整學期階段總覽；PR 拆法；CI 在 `common` 實作合併後才設為必要檢查；`common` 實作 PR 附 mutmut 結果；STS 骨架；ai-usage-log 加 PR 欄並統一階段名稱 | 不採用 AI 建議的 pending 清單，改為延後 CI 必要檢查；log 不重複記 STS 測試案例 ID；RA 刪減 workflow 中多餘的說明 | 文件只寫必要規則，避免和其他章節重複；分工與流程由 RA 決定，並透過本 PR 讓組內確認 | RA；PR 由 SD、QA 審查 | 節省1小時 |
| 12/13 | STS | #16 | Claude Opus 5.5 | 依 SRS v1.0、SDS v1.0、architecture.md、module-list.md 與 STS 範本起草 STS | 83 條測試案例、追溯矩陣、6 組測試細節、未自動化需求清單 | QA 要求逐條核對後，刪改 21 處沒有文件依據或不精確的內容（如 TC-ASG-16 的「附件也一併刪除」、子網址「由負責人決定」、302 狀態碼） | STS 只能依 SRS、SDS、architecture.md、module-list.md 撰寫，不加入推測 | QA；PR 由 RA、SD 審查 | 節省約 3 小時 |
| 12/13 | STS | #16 | Claude Opus 5.5 | 依 RA 在 PR #16 的審查意見與團隊決定修改 STS | EIR-12.1、EIR-5.4、EIR-3.1 的補測；TC-CRS-05 改為只對應一個函式；EIR-14.1、EIR-15.1 移出未自動化表；寫入未自動化需求的驗證方式、10 MB = 10,485,760 bytes、CSS class 由 SD 決定；新增 Review History | 無 | 內容皆依 RA 的審查意見與團隊決定 | QA；PR 由 RA 複查 | 節省約 30 分鐘 |
| 12/14 | STS | #17 | Claude Opus 5.5 | 讀取 #16 的 RA、SD 審查，依 SRS、SDS 前例準備 STS v1.0 簽核內容 | 版本改為 1.0；Version History、Review History（RA 複查、SD 審查）、Approval History；4.2.9、4.5.9 的假設改為 SD 已確認 | — | 內容皆依 #16 的審查紀錄 | QA；PR 由 RA、SD 簽核 | 節省約 5 分鐘 |
| 12/16 | 實作 | #18 | Claude Opus 5.5 | 依 architecture.md 第 1、3、4、7 章、SDS 2.1～2.3 與 4.1、module-list.md、workflow 第 3、6 節建立 Django 骨架與 CI | Django 專案（config、六個 app、共用 templates/base.html）、自訂 User 與第一個 migration、settings（LoginRequiredMiddleware、關閉預設密碼規則、台灣時間、繁體中文）、pytest.ini、tests 的 __init__.py、GitHub Actions、README 執行方式 | QA 要求逐項對照文件後，刪除沒有文件依據且非必要的內容（環境變數讀取 SECRET_KEY／DEBUG、自訂 ALLOWED_HOSTS、User 的 __str__ 與 REQUIRED_FIELDS、各 app 的 apps.py、空的 migrations 與 .gitkeep、CI 中 workflow 沒有寫的檢查步驟、README 的虛擬環境步驟） | 骨架只依 architecture.md、SDS、module-list.md、UML、workflow 撰寫，不加入推測；handler404 與 common 的實作留給 common 實作 PR（STS TC-COM-11） | QA | 節省約 5 小時 |
| 12/18 | 實作 | #19（Agent） | Claude Code／Claude Opus 5.5 | 依 STS 4.6 起草 common 的 Agent 版測試 | 依 STS 4.6、SDS 4.6、module-list.md 撰寫 TC-COM-01～TC-COM-11 共 11 個測試與測試資料 fixture，並在 PR 說明列出每個測試失敗的原因與文件沒有寫明的地方；測試檔：`test_common_password.py`、`test_common_pdf.py`、`test_common_permissions.py`（另有 `conftest.py`），都在 `src/tests/agent/` | 依 RA 審查補測三處：C1 成員在 C2 的留言（TC-COM-10）、其他三個裝飾器的課程不存在（TC-COM-07～09）、is_member(s1, c2)（TC-COM-03） | 對照 STS 4.6、SDS 4.6、module-list.md 逐條審查；以照文件寫的參考實作執行，14 個測試全部通過；20 種刻意寫錯的實作都被測試抓到 | QA；PR 由 RA 審查 | 節省約 3 小時 |
| 12/18 | 實作 | #19 | Claude Opus 5.5 | 依 STS 4.6、SDS 4.6、module-list.md 審查 #19 的 Agent 版測試 | 逐條對照文件；以照文件寫的參考實作執行測試（14 個通過），並以 20 種刻意寫錯的實作確認測試都會失敗；判斷 Agent 列出的 9 點，第 1 點（驗證函式的匯入位置）需與 SD 決定 | RA 複審時發現 AI 審查漏掉三個測試缺口，依 RA 意見補測 | 參考實作只在暫存區執行，不放進 repo | QA | 節省約 1 小時 |
| 12/19 | 實作 | #20 | Claude（聊天）／Claude Opus 5.5、Claude Code／Claude Opus 5.5 | 依 module-list.md、class.puml 整理所有 Model 的欄位規格；Claude Code 依規格寫出 Model 並執行 makemigrations | courses、announcements、board、assignments 的 models.py 與 0001_initial migration | 方法不放本 PR（TDD）；作業說明改為選填；公告、留言排序寫在 Meta | 外鍵、時間欄位、分數型別、空附件等文件未規定的部分由 SD 決定（見 PR 注意事項） | SD 審 diff；PR 由 QA 審查 | 節省約 1 小時 |
| 12/21～12/22 | 實作 | #21 | Claude（聊天）／Claude Opus 5.5 | 學習撰寫 `common` 人寫版測試所需的 pytest／pytest-django 用法（`pytest.raises`、fixture、`db`、`RequestFactory`、`client`、`settings`）；依 STS 4.0、4.6 審查 SD 自己寫的測試 | 無測試程式碼採用自 AI；AI 只解說用法（以與 TC-COM 無關的範例）並指出問題，由 SD 自行修改。測試檔：`test_common_password.py`、`test_common_pdf.py`、`test_common_permissions.py`、`conftest.py`，都在 `src/tests/human/` | SD 原本想請 Claude Code 起草測試，AI 指出依期末 PDF 這樣會算 Agent 撰寫，改為只用 AI 解說與審查；AI 一開始讓 `common` 的匯入寫在檔案開頭，執行全部測試時發現會造成收集錯誤、中斷整次執行，改為在測試函式內匯入 | 人寫版與 Agent 版必須獨立，才能比較兩者的 Coverage 與 Mutation Score（workflow 第 5 節）；AI 審查發現的問題（函式名稱與 STS 不一致、TC-COM-11 使用者與 STS 不同、TC-COM-10 缺少通過的對照組）由 SD 確認後修改 | SD；PR 由 QA 審查 | 節省約 4 ~ 5 小時 |

## AI 出錯的例子

- AI 一開始宣稱需求追溯矩陣是必交項目，查證作業 PDF 後發現只是建議的 AI 用途，並非必要
- AI 宣稱 Waterfall 要求每個 PR 都由所有非作者審查，實際上審查規則由團隊自訂（我們定為每個 PR 1 位審查者，階段簽核時 3 人）
- AI 只對照 SRS 檢查 UML，誤判「附件選填」為不一致；實為架構文件的設計決定 DD-4
- AI 起草的 FR 遺漏「教師在哪裡看到課碼」（→ FR-3.10），以及「學生查看作業」「教師下載繳交檔案」（→ FR-8.3、FR-8.7），導致作業功能無法運作；RA 追問與檢查時才發現
- AI 審查 PR #4 時回報 NFR-SEC-02 有亂碼，RA 要求重新檢查後發現是 AI 讀取工具的顯示問題，檔案內容正常
- AI 建議同時使用 Django 與 Flask，但兩者功能重疊，最後只採用 Django
- AI 審查 PR #19 時，以 20 種刻意寫錯的實作驗證 Agent 測試，宣稱測試完整；但只測了「整個功能寫錯」，沒測「單一裝飾器漏寫」或「篩選條件少一個」。RA 複審發現 3 個缺口，依 RA 意見補測（#19）。
