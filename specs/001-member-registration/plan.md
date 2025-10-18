# Implementation Plan: 會員註冊流程

**Branch**: `001-member-registration` | **Date**: 2025-10-18 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-member-registration/spec.md`

**⚠️ CONSTITUTION REQUIREMENT**: This implementation plan MUST be written in Traditional Chinese (zh-TW) as mandated by the project constitution.

**Note**: This template is filled in by the `/speckit.plan` command. See `.specify/templates/commands/plan.md` for the execution workflow.

## Summary

本功能實作會員註冊流程，讓新使用者能透過填寫身分證字號、姓名、E-Mail 與密碼來建立帳號，並透過 E-Mail 驗證碼（6 位數，5 分鐘有效期）完成帳號驗證。系統使用 Python Flask 框架搭配 SQLAlchemy ORM 與 SQLite 資料庫，提供註冊表單驗證、防重複註冊檢查、驗證碼產生與寄送、以及未驗證帳號的功能限制機制。

## Technical Context

**Language/Version**: Python 3.11+  
**Primary Dependencies**: Flask 3.0+, SQLAlchemy 2.0+, Flask-Mail, WTForms  
**Storage**: SQLite (開發與測試), 可遷移至 PostgreSQL (生產環境)  
**Testing**: pytest, pytest-flask  
**Target Platform**: Web Application (跨瀏覽器支援)
**Project Type**: Web Application (Flask backend + HTML templates)  
**Performance Goals**: 註冊請求 < 2 秒, 身分證查重 < 1 秒, E-Mail 寄送 < 1 分鐘  
**Constraints**: 密碼必須加密儲存, 驗證碼 5 分鐘過期, 重新寄送間隔 1 分鐘  
**Scale/Scope**: 預期支援數千位使用者同時註冊

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

**Language Requirement (NON-NEGOTIABLE)**: 
- ✅ All specifications and plans are written in Traditional Chinese (zh-TW)
- ✅ User-facing documentation uses Traditional Chinese
- ✅ Technical implementation details may use English for clarity

**Status**: ✅ PASS - 所有規格與計畫文件均使用繁體中文撰寫

## Project Structure

### Documentation (this feature)

```
specs/001-member-registration/
├── plan.md              # This file (/speckit.plan command output)
├── spec.md              # Feature specification
├── research.md          # Phase 0 output (/speckit.plan command)
├── data-model.md        # Phase 1 output (/speckit.plan command)
├── quickstart.md        # Phase 1 output (/speckit.plan command)
├── contracts/           # Phase 1 output (/speckit.plan command)
│   └── registration-api.yaml
└── checklists/
    └── requirements.md
```

### Source Code (repository root)

```
backend/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── models/
│   │   ├── __init__.py
│   │   ├── member.py         # 會員帳號 model
│   │   └── verification.py   # 驗證碼記錄 model
│   ├── routes/
│   │   ├── __init__.py
│   │   └── auth.py           # 註冊與驗證相關路由
│   ├── services/
│   │   ├── __init__.py
│   │   ├── registration.py   # 註冊業務邏輯
│   │   ├── verification.py   # 驗證碼業務邏輯
│   │   └── email.py          # E-Mail 寄送服務
│   ├── validators/
│   │   ├── __init__.py
│   │   └── taiwan_id.py      # 台灣身分證字號驗證
│   └── templates/
│       ├── register.html      # 註冊表單頁面
│       ├── verify.html        # 驗證碼輸入頁面
│       └── emails/
│           └── verification.html  # 驗證碼 E-Mail 模板
├── tests/
│   ├── contract/
│   │   └── test_registration_api.py
│   ├── integration/
│   │   ├── test_registration_flow.py
│   │   └── test_verification_flow.py
│   └── unit/
│       ├── test_models.py
│       ├── test_validators.py
│       └── test_services.py
├── config.py                  # 應用程式設定
├── requirements.txt           # Python 套件相依性
└── run.py                     # 應用程式進入點
```

**Structure Decision**: 採用 Flask Web Application 結構，因為需求明確指出這是 Flask Web 專案。使用 backend/ 目錄作為主要應用程式目錄，內含 app/ 模組包含 models、routes、services、validators 等分層架構。此結構支援 SQLAlchemy First workflow，將 models 獨立出來作為資料層的核心。

## Complexity Tracking

*Fill ONLY if Constitution Check has violations that must be justified*

無違反事項 - 此專案符合所有憲法要求。

