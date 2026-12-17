# Mini Moodle（Waterfall + AI）

模仿 Moodle 的課程網站。本 repo 為軟體工程課程 **Waterfall + AI** 組（隊名 YE）的工作區：期中專案完成需求獲取、SRS、UML 與架構文件，HW5 完成 SDS，期末依設計撰寫測試規格、實作、重構並更新 SDS。

## 文件導覽

| 路徑 | 內容 |
| --- | --- |
| `docs/waterfall-workflow.md` | 階段總覽、分工、工作順序、審查與 AI 使用規則 |
| `docs/SRS.md` | 軟體需求規格書（Software Requirements Specification） |
| `docs/SDS.md` | 軟體設計規格書（Software Design Specification） |
| `docs/STS.md` | 軟體測試規格書（Software Test Specification，期末撰寫） |
| `docs/architecture.md` | 架構設計：技術選型、專案結構、資料模型、設計決定 DD-1～DD-10 |
| `docs/module-list.md` | 各模組的 Model 欄位與 view 簽章 |
| `docs/elicitation-notes/` | 需求獲取問卷回覆與需求決定表（SRS 需求的來源） |
| `uml/` | UML 原始碼（`uml/puml/`，PlantUML）與匯出的圖（`uml/images/`） |
| `src/` | 程式碼與測試（`src/tests/human/` 人寫、`src/tests/agent/` AI 起草） |
| `ai-log/` | AI 使用紀錄（`ai-usage-log.md`）與 HW5 設計審查紀錄 |

## 工作流程

每個階段結束後才進入下一階段：

```
期中專案：需求獲取 → SRS（簽核）→ UML → 架構雛形（只完成架構文件）
HW5：     設計 SDS（簽核）
期末專案：STS（簽核）→ 實作 → 測試 → 重構 → SDS 更新（簽核）
```

實作採 TDD：先寫會失敗的測試，再由 AI Agent 實作到通過，Agent 不得修改測試。詳細流程與分工見 [`docs/waterfall-workflow.md`](docs/waterfall-workflow.md)。

## 執行方式

技術：Python 3.12、Django 5.2 LTS、SQLite、pytest＋pytest-django。

以下指令都在 `src/` 下執行：

```bash
cd src
pip install -r requirements.txt

python manage.py migrate      # 建立資料表（db.sqlite3，不放進 Git）
python manage.py runserver    # 啟動伺服器：http://127.0.0.1:8000/

pytest                        # 執行所有測試（與 CI 相同）
pytest tests/human --cov=common   # 只跑人寫測試並量 common 的 Coverage（workflow 第 5 節）
```

每次 PR 與新 commit，GitHub Actions 會自動執行所有測試（`.github/workflows/ci.yml`）。

## AI 使用規則

- AI 與 AI Agent 可以起草文件、測試和程式碼；**只有組員可以決定採用，只有組員可以 Merge**。
- 每次使用 AI 都記錄在 `ai-log/ai-usage-log.md`：詢問內容、採用內容、修改或拒絕內容、理由、人工審查者、時間影響、相關 PR。
- Agent 自己 commit、開的 PR（Agent PR）加 `agent` label、使用 `agent/` 分支，並保存對話紀錄。
- 不在 prompt 中放入個資或機密資料。
