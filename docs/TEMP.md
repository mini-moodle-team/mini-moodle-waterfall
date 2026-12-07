# HW5 Part B：設計審查 prompt

使用方式：在新的對話裡附上下列檔案，再貼上「Prompt」那一段。
附件：`docs/architecture.md`、`docs/SRS.md`、`uml/puml/class.puml`、`uml/puml/architecture.puml`
（可選：`uml/puml/use_case.puml`、`uml/puml/activity.puml`）

對話結束後，把整段對話匯出（或複製全文）存成 `ai-log/hw5-design-review-transcript.md`，作業附錄要用。

---

## Prompt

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