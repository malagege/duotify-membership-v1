# Tasks: 會員註冊流程

**Input**: Design documents from `/specs/001-member-registration/`
**Prerequisites**: plan.md (required), spec.md (required for user stories), research.md, data-model.md, contracts/

**⚠️ CONSTITUTION REQUIREMENT**: Task descriptions and user-facing content MUST be written in Traditional Chinese (zh-TW) as mandated by the project constitution. Technical file paths and code references MAY use English.

**Organization**: Tasks are grouped by user story to enable independent implementation and testing of each story.

## Format: `[ID] [P?] [Story] Description`
- **[P]**: Can run in parallel (different files, no dependencies)
- **[Story]**: Which user story this task belongs to (e.g., US1, US2, US3)
- Include exact file paths in descriptions

## Path Conventions
- **Web app**: `backend/app/`, `backend/tests/`
- All paths relative to repository root

---

## Phase 1: Setup (Shared Infrastructure)

**Purpose**: 專案初始化與基礎結構建立

- [ ] T001 建立專案目錄結構：backend/app/{models,routes,services,validators,templates/emails}, backend/tests/{contract,integration,unit}
- [ ] T002 建立 requirements.txt 並安裝相依套件：Flask 3.0+, SQLAlchemy 2.0+, Flask-Migrate, Flask-Mail, Flask-WTF, WTForms, pytest, pytest-flask, pytest-cov, python-dotenv
- [ ] T003 [P] 建立 .env 環境變數設定檔（FLASK_APP, FLASK_ENV, SECRET_KEY, DATABASE_URL, MAIL_SERVER）
- [ ] T004 [P] 建立 .gitignore 檔案（排除 venv/, *.pyc, .env, *.db, __pycache__/）
- [ ] T005 建立 backend/config.py 設定檔（Config class with database, mail, secret key configuration）
- [ ] T006 建立 backend/app/__init__.py Flask app factory（初始化 db, migrate, mail extensions）
- [ ] T007 建立 backend/run.py 應用程式進入點
- [ ] T008 [P] 建立所有模組的 __init__.py 檔案（models, routes, services, validators）

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: 核心基礎設施，必須在任何使用者故事實作前完成

**⚠️ CRITICAL**: 使用者故事無法在此階段完成前開始實作

- [ ] T009 初始化 Flask-Migrate: `flask db init`
- [ ] T010 [P] 實作 Member model 在 backend/app/models/member.py（參考 data-model.md 定義）
- [ ] T011 [P] 實作 VerificationCode model 在 backend/app/models/verification.py（參考 data-model.md 定義）
- [ ] T012 建立資料庫 migration: `flask db migrate -m "Create member and verification_code tables"`
- [ ] T013 執行 migration: `flask db upgrade`
- [ ] T014 [P] 實作台灣身分證字號驗證器在 backend/app/validators/taiwan_id.py（包含格式與檢查碼驗證）
- [ ] T015 [P] 設定 pytest 測試環境在 backend/tests/conftest.py（包含 app fixture, db fixture, client fixture）
- [ ] T016 [P] 建立 E-Mail 模板目錄結構與基礎樣式

**Checkpoint**: 基礎設施就緒 - 使用者故事實作現在可以並行開始

---

## Phase 3: User Story 1 - 完成帳號註冊與 E-Mail 驗證 (Priority: P1) 🎯 MVP

**Goal**: 讓新使用者能註冊帳號並透過 E-Mail 驗證碼完成驗證，這是整個流程的核心價值

**Independent Test**: 新使用者可以從頭開始註冊、收到驗證碼、輸入驗證碼後看到帳號已啟用的狀態

### 實作任務 - User Story 1

- [ ] T017 [P] [US1] 實作註冊服務層在 backend/app/services/registration.py（包含：建立會員、密碼加密、身分證查重）
- [ ] T018 [P] [US1] 實作驗證碼服務層在 backend/app/services/verification.py（包含：產生驗證碼、檢查過期、標記已使用）
- [ ] T019 [P] [US1] 實作 E-Mail 寄送服務在 backend/app/services/email.py（使用 Flask-Mail 寄送驗證碼）
- [ ] T020 [US1] 實作註冊 API 路由在 backend/app/routes/auth.py - POST /api/register（呼叫 registration service）
- [ ] T021 [US1] 實作驗證 API 路由在 backend/app/routes/auth.py - POST /api/verify（呼叫 verification service）
- [ ] T022 [US1] 實作重新寄送驗證碼 API 在 backend/app/routes/auth.py - POST /api/resend-code（包含 1 分鐘間隔限制）
- [ ] T023 [US1] 實作登入 API 路由在 backend/app/routes/auth.py - POST /api/login（回傳驗證狀態與功能限制資訊）
- [ ] T024 [P] [US1] 建立註冊表單 HTML 模板在 backend/app/templates/register.html（包含身分證、姓名、E-Mail、密碼欄位）
- [ ] T025 [P] [US1] 建立驗證頁面 HTML 模板在 backend/app/templates/verify.html（包含 6 位數驗證碼輸入）
- [ ] T026 [P] [US1] 建立驗證碼 E-Mail HTML 模板在 backend/app/templates/emails/verification.html（包含驗證碼與說明）
- [ ] T027 [US1] 在 backend/app/__init__.py 註冊 auth blueprint

### 測試任務 - User Story 1

**NOTE: 測試應先於實作撰寫，確保紅燈後再實作讓測試變綠燈**

- [ ] T028 [P] [US1] 單元測試：台灣身分證驗證器在 backend/tests/unit/test_validators.py（測試有效/無效格式、檢查碼）
- [ ] T029 [P] [US1] 單元測試：Member model 在 backend/tests/unit/test_models.py（測試欄位驗證、關聯）
- [ ] T030 [P] [US1] 單元測試：VerificationCode model 在 backend/tests/unit/test_models.py（測試過期判斷、狀態轉換）
- [ ] T031 [P] [US1] 單元測試：註冊服務在 backend/tests/unit/test_services.py（測試建立會員、密碼加密、身分證查重）
- [ ] T032 [P] [US1] 單元測試：驗證碼服務在 backend/tests/unit/test_services.py（測試產生、驗證、過期處理）
- [ ] T033 [P] [US1] 契約測試：註冊 API 在 backend/tests/contract/test_registration_api.py（測試 request/response schema 符合 OpenAPI 規格）
- [ ] T034 [P] [US1] 契約測試：驗證 API 在 backend/tests/contract/test_registration_api.py（測試驗證流程的 API 契約）
- [ ] T035 [P] [US1] 整合測試：完整註冊流程在 backend/tests/integration/test_registration_flow.py（從註冊到收到驗證碼）
- [ ] T036 [P] [US1] 整合測試：完整驗證流程在 backend/tests/integration/test_verification_flow.py（從輸入驗證碼到帳號啟用）
- [ ] T037 [US1] 整合測試：未驗證帳號登入在 backend/tests/integration/test_registration_flow.py（測試功能限制提示）

**Checkpoint**: 此時 User Story 1 應完全可運作且可獨立測試，構成 MVP

---

## Phase 4: User Story 2 - 防止重複註冊 (Priority: P2)

**Goal**: 確保每個身分證字號只能註冊一個帳號，維護資料正確性與安全性

**Independent Test**: 嘗試用已註冊的身分證字號再次註冊，系統應阻擋並顯示錯誤訊息

**NOTE**: 此功能大部分已整合在 US1 的註冊服務中，此階段主要是加強測試覆蓋率與邊界情況處理

### 實作任務 - User Story 2

- [ ] T038 [US2] 強化註冊服務的身分證查重邏輯在 backend/app/services/registration.py（加入更詳細的錯誤訊息）
- [ ] T039 [US2] 在註冊 API 加入 409 Conflict 狀態碼處理（當身分證已註冊時回傳）

### 測試任務 - User Story 2

- [ ] T040 [P] [US2] 單元測試：身分證查重在 backend/tests/unit/test_services.py（測試已存在與不存在的情況）
- [ ] T041 [P] [US2] 契約測試：重複註冊 409 回應在 backend/tests/contract/test_registration_api.py（測試錯誤回應格式）
- [ ] T042 [US2] 整合測試：重複註冊阻擋在 backend/tests/integration/test_registration_flow.py（測試完整流程與錯誤訊息）

**Checkpoint**: User Story 1 和 2 都應該獨立運作

---

## Phase 5: User Story 3 - 驗證碼過期處理 (Priority: P3)

**Goal**: 提升安全性，確保驗證碼在 5 分鐘後自動失效

**Independent Test**: 等待驗證碼超過 5 分鐘後嘗試輸入，系統應顯示過期訊息

**NOTE**: 過期邏輯已在 VerificationCode model 的 is_expired() 方法實作，此階段主要是測試與 UI 提示

### 實作任務 - User Story 3

- [ ] T043 [US3] 在驗證 API 加入過期檢查與 410 Gone 狀態碼在 backend/app/routes/auth.py（檢查 is_expired() 並回傳適當錯誤）
- [ ] T044 [US3] 在驗證頁面加入過期提示與重新寄送按鈕在 backend/app/templates/verify.html（顯示友善的過期訊息）

### 測試任務 - User Story 3

- [ ] T045 [P] [US3] 單元測試：驗證碼過期判斷在 backend/tests/unit/test_models.py（使用 mock datetime 測試過期邏輯）
- [ ] T046 [P] [US3] 契約測試：過期驗證碼 410 回應在 backend/tests/contract/test_registration_api.py（測試過期錯誤格式）
- [ ] T047 [US3] 整合測試：過期驗證碼處理在 backend/tests/integration/test_verification_flow.py（使用 mock time 或等待測試過期流程）

**Checkpoint**: 所有使用者故事現在應該都獨立運作

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: 改善與橫跨多個使用者故事的增強功能

- [ ] T048 [P] 加入請求驗證與錯誤處理中介層在 backend/app/routes/auth.py（統一的 error handling）
- [ ] T049 [P] 實作日誌記錄在所有服務層（記錄註冊、驗證、登入事件）
- [ ] T050 [P] 加入 API 速率限制（防止暴力攻擊與濫用）
- [ ] T051 [P] 建立資料庫清理腳本在 backend/scripts/cleanup_old_codes.py（清理過期驗證碼）
- [ ] T052 撰寫開發文件在 specs/001-member-registration/README.md（補充實作細節）
- [ ] T053 執行完整測試套件並產生覆蓋率報告: `pytest backend/tests/ --cov=app --cov-report=html`
- [ ] T054 驗證 quickstart.md 中的所有步驟可正常執行
- [ ] T055 程式碼格式化與 linting 檢查（使用 black, flake8）

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: 無相依性 - 可立即開始
- **Foundational (Phase 2)**: 依賴 Setup 完成 - **阻擋所有使用者故事**
- **User Stories (Phase 3-5)**: 全部依賴 Foundational phase 完成
  - User Story 1 (P1): Foundational 完成後可開始 - 無其他故事相依性
  - User Story 2 (P2): Foundational 完成後可開始 - 實際上整合在 US1 中
  - User Story 3 (P3): Foundational 完成後可開始 - 實際上整合在 US1 中
- **Polish (Phase 6)**: 依賴所有需要的使用者故事完成

### User Story Dependencies

**重要**: 所有使用者故事的核心功能都整合在 US1 中，US2 和 US3 主要是加強測試與邊界處理

- **User Story 1 (P1)**: Foundational 完成後可開始 - 這是 MVP，包含完整註冊與驗證流程
- **User Story 2 (P2)**: 身分證查重邏輯已在 US1 實作，此階段主要強化錯誤處理
- **User Story 3 (P3)**: 過期邏輯已在 US1 實作，此階段主要強化 UI 提示

### Within Each User Story

- 實作任務可以並行（models, services 可同時開發）
- 測試應先於或同時進行（TDD 方法）
- 路由實作依賴 services 完成
- 整合測試依賴所有實作完成

### Parallel Opportunities

- Phase 1 Setup: T003, T004, T008 可並行
- Phase 2 Foundational: T010-T011, T014-T016 可並行（不同檔案）
- Phase 3 US1 實作: T017-T019, T024-T026 可並行（不同檔案）
- Phase 3 US1 測試: T028-T032, T033-T034, T035-T037 各組可並行
- Phase 4-5: 測試任務可並行
- Phase 6: T048-T051 可並行

---

## Parallel Example: User Story 1 Implementation

```bash
# 可同時開發的任務（不同檔案）:
Task T017: registration.py
Task T018: verification.py
Task T019: email.py
Task T024: register.html
Task T025: verify.html
Task T026: verification.html (email template)

# 可同時撰寫的測試:
Task T028-T032: 單元測試（不同測試檔案或不同測試類別）
Task T033-T034: 契約測試
Task T035-T037: 整合測試
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. 完成 Phase 1: Setup
2. 完成 Phase 2: Foundational（**關鍵** - 阻擋所有故事）
3. 完成 Phase 3: User Story 1（包含實作與測試）
4. **停止並驗證**: 獨立測試 User Story 1
5. 準備部署/展示（這就是可運作的 MVP！）

### Incremental Delivery

1. 完成 Setup + Foundational → 基礎就緒
2. 新增 User Story 1 → 獨立測試 → 部署/展示（MVP！）
3. 新增 User Story 2 強化 → 獨立測試 → 部署/展示
4. 新增 User Story 3 強化 → 獨立測試 → 部署/展示
5. 每個故事都增加價值而不破壞既有功能

### Parallel Team Strategy

若有多位開發人員：

1. 團隊一起完成 Setup + Foundational
2. Foundational 完成後：
   - 開發者 A: User Story 1 實作（T017-T027）
   - 開發者 B: User Story 1 測試（T028-T037）
   - 開發者 C: 可開始準備 US2/US3 的測試案例
3. 故事獨立完成並整合

---

## Task Statistics

### Total Task Count
- **Setup (Phase 1)**: 8 tasks
- **Foundational (Phase 2)**: 8 tasks
- **User Story 1 (Phase 3)**: 21 tasks (11 implementation + 10 tests)
- **User Story 2 (Phase 4)**: 5 tasks (2 implementation + 3 tests)
- **User Story 3 (Phase 5)**: 5 tasks (2 implementation + 3 tests)
- **Polish (Phase 6)**: 8 tasks
- **Total**: 55 tasks

### Parallel Opportunities Identified
- Phase 1: 3 parallel tasks
- Phase 2: 6 parallel tasks
- Phase 3: 15 parallel tasks (US1)
- Phase 4: 2 parallel tasks (US2)
- Phase 5: 2 parallel tasks (US3)
- Phase 6: 4 parallel tasks
- **Total Parallel**: 32 tasks (58% 可並行執行)

### MVP Scope (User Story 1 Only)
- Setup: 8 tasks
- Foundational: 8 tasks
- User Story 1: 21 tasks
- **MVP Total**: 37 tasks

---

## Notes

- [P] 標記的任務可並行執行（不同檔案、無相依性）
- [Story] 標籤將任務對應到特定使用者故事以便追蹤
- 每個使用者故事應可獨立完成與測試
- 測試應先於實作撰寫（TDD 方法）
- 在任何 checkpoint 停下來驗證故事獨立性
- 提交應在每個任務或邏輯群組後進行
- 避免：模糊的任務、相同檔案衝突、破壞獨立性的跨故事相依性

---

## Format Validation

✅ All tasks follow required format:
- ✅ Checkbox prefix: `- [ ]`
- ✅ Task ID: T001-T055 (sequential)
- ✅ [P] marker: Only for parallelizable tasks
- ✅ [Story] label: US1, US2, US3 for user story phases
- ✅ Description: Clear action with file paths
- ✅ All 55 tasks validated ✓
