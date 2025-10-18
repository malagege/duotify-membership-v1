# Quickstart: 會員註冊流程開發指南

**Feature**: 001-member-registration  
**Date**: 2025-10-18  
**For**: 開發人員

## 目的

本文件提供會員註冊流程的快速開發指南，讓開發人員能快速了解如何設定環境、執行測試與實作功能。

## 前置需求

### 系統需求

- Python 3.11 或更高版本
- pip (Python 套件管理工具)
- SQLite (通常 Python 已內建)
- Git

### 確認 Python 版本

```bash
python --version
# 應顯示 Python 3.11.x 或更高
```

## 環境設定

### 1. 建立虛擬環境

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 2. 安裝相依套件

建立 `requirements.txt`:

```txt
Flask==3.0.0
Flask-SQLAlchemy==3.1.1
Flask-Migrate==4.0.5
Flask-Mail==0.9.1
Flask-WTF==1.2.1
WTForms==3.1.1
email-validator==2.1.0
pytest==7.4.3
pytest-flask==1.3.0
pytest-cov==4.1.0
python-dotenv==1.0.0
```

安裝：

```bash
pip install -r requirements.txt
```

### 3. 環境變數設定

建立 `.env` 檔案：

```bash
# Flask 設定
FLASK_APP=run.py
FLASK_ENV=development
SECRET_KEY=your-secret-key-change-in-production

# 資料庫設定
DATABASE_URL=sqlite:///dev.db

# E-Mail 設定（開發環境使用 Mailtrap 或 Console）
MAIL_SERVER=localhost
MAIL_PORT=1025
MAIL_USE_TLS=False
MAIL_USE_SSL=False
MAIL_USERNAME=
MAIL_PASSWORD=
MAIL_DEFAULT_SENDER=noreply@duotify.local
```

## 專案結構建立

### 1. 建立目錄結構

```bash
# Windows PowerShell
mkdir backend\app\models, backend\app\routes, backend\app\services, backend\app\validators, backend\app\templates\emails, backend\tests\contract, backend\tests\integration, backend\tests\unit

# macOS/Linux
mkdir -p backend/app/{models,routes,services,validators,templates/emails}
mkdir -p backend/tests/{contract,integration,unit}
```

### 2. 建立空的 `__init__.py` 檔案

```bash
# Windows PowerShell
New-Item backend\app\__init__.py, backend\app\models\__init__.py, backend\app\routes\__init__.py, backend\app\services\__init__.py, backend\app\validators\__init__.py

# macOS/Linux
touch backend/app/__init__.py
touch backend/app/models/__init__.py
touch backend/app/routes/__init__.py
touch backend/app/services/__init__.py
touch backend/app/validators/__init__.py
```

## 核心檔案建立

### 1. Flask App Factory (`backend/app/__init__.py`)

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_mail import Mail
from config import Config

db = SQLAlchemy()
migrate = Migrate()
mail = Mail()

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # 初始化擴充功能
    db.init_app(app)
    migrate.init_app(app, db)
    mail.init_app(app)
    
    # 註冊 blueprints
    from app.routes.auth import auth_bp
    app.register_blueprint(auth_bp, url_prefix='/api')
    
    return app
```

### 2. 設定檔 (`backend/config.py`)

```python
import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///dev.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Mail 設定
    MAIL_SERVER = os.environ.get('MAIL_SERVER', 'localhost')
    MAIL_PORT = int(os.environ.get('MAIL_PORT', 1025))
    MAIL_USE_TLS = os.environ.get('MAIL_USE_TLS', 'False') == 'True'
    MAIL_USE_SSL = os.environ.get('MAIL_USE_SSL', 'False') == 'True'
    MAIL_USERNAME = os.environ.get('MAIL_USERNAME')
    MAIL_PASSWORD = os.environ.get('MAIL_PASSWORD')
    MAIL_DEFAULT_SENDER = os.environ.get('MAIL_DEFAULT_SENDER', 'noreply@duotify.local')
```

### 3. 應用程式進入點 (`backend/run.py`)

```python
from app import create_app, db
from app.models.member import Member
from app.models.verification import VerificationCode

app = create_app()

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'Member': Member, 'VerificationCode': VerificationCode}

if __name__ == '__main__':
    app.run(debug=True)
```

## 資料庫初始化

### 1. 初始化 Flask-Migrate

```bash
cd backend
flask db init
```

### 2. 建立 Models（參考 data-model.md）

實作 `backend/app/models/member.py` 與 `backend/app/models/verification.py`

### 3. 建立 Migration

```bash
flask db migrate -m "Create member and verification_code tables"
```

### 4. 執行 Migration

```bash
flask db upgrade
```

## 開發工作流程

### 1. 實作順序建議

依照 User Story 優先順序實作：

**Phase 1: P1 - 完成帳號註冊與 E-Mail 驗證**

1. ✅ 資料模型（已在 data-model.md 定義）
2. 實作 Models (`member.py`, `verification.py`)
3. 實作驗證器 (`taiwan_id.py`)
4. 實作服務層：
   - `registration.py`: 註冊邏輯
   - `verification.py`: 驗證碼邏輯
   - `email.py`: E-Mail 寄送
5. 實作 API 路由 (`auth.py`)
6. 實作前端模板 (`register.html`, `verify.html`)
7. 撰寫測試

**Phase 2: P2 - 防止重複註冊**
- 已整合在 P1 的註冊邏輯中

**Phase 3: P3 - 驗證碼過期處理**
- 已整合在 P1 的驗證邏輯中

### 2. 測試驅動開發（TDD）

**先寫測試，確保失敗，再實作**

範例測試 (`backend/tests/unit/test_validators.py`):

```python
import pytest
from app.validators.taiwan_id import validate_taiwan_id

def test_valid_taiwan_id():
    assert validate_taiwan_id('A123456789') == True

def test_invalid_format():
    assert validate_taiwan_id('123456789') == False
    assert validate_taiwan_id('A12345678') == False

def test_invalid_checksum():
    assert validate_taiwan_id('A123456780') == False
```

執行測試：

```bash
pytest backend/tests/unit/test_validators.py -v
```

### 3. 本地開發伺服器

啟動開發伺服器：

```bash
cd backend
flask run
```

或使用 Python：

```bash
python run.py
```

存取: http://localhost:5000

### 4. E-Mail 測試

**選項 1: Console Backend（開發環境）**

修改 `config.py`:

```python
# 在開發環境印出 E-Mail 到 console
if os.environ.get('FLASK_ENV') == 'development':
    MAIL_SUPPRESS_SEND = True
```

**選項 2: Mailtrap（推薦）**

1. 註冊 [Mailtrap](https://mailtrap.io/)
2. 取得 SMTP 設定
3. 更新 `.env`:

```bash
MAIL_SERVER=smtp.mailtrap.io
MAIL_PORT=2525
MAIL_USERNAME=your-mailtrap-username
MAIL_PASSWORD=your-mailtrap-password
```

## 測試執行

### 單元測試

```bash
pytest backend/tests/unit/ -v
```

### 整合測試

```bash
pytest backend/tests/integration/ -v
```

### 契約測試

```bash
pytest backend/tests/contract/ -v
```

### 測試覆蓋率

```bash
pytest backend/tests/ --cov=app --cov-report=html
```

查看報告: 開啟 `htmlcov/index.html`

## 常見問題

### Q1: 如何重置資料庫？

```bash
cd backend
flask db downgrade base
flask db upgrade
```

或刪除 `dev.db` 後重新 migrate:

```bash
rm dev.db
flask db upgrade
```

### Q2: 如何測試台灣身分證驗證？

使用以下測試身分證字號（格式正確且通過檢查碼）：

- A123456789
- B234567890
- F131234567

### Q3: 密碼驗證規則？

- 長度: 8-20 字元
- 必須包含: 至少 1 個大寫、1 個小寫、1 個數字
- 有效範例: `Pass1234`, `Secure99`, `Test1234`

### Q4: 驗證碼在哪裡查看？

開發環境:
- Console output（如使用 MAIL_SUPPRESS_SEND）
- Mailtrap inbox（如使用 Mailtrap）
- 或直接查詢資料庫:

```bash
sqlite3 dev.db "SELECT code FROM verification_code ORDER BY created_at DESC LIMIT 1;"
```

## 除錯技巧

### 1. 啟用 Flask Debug Mode

`.env`:
```bash
FLASK_ENV=development
FLASK_DEBUG=True
```

### 2. SQLAlchemy Query Log

`config.py`:
```python
SQLALCHEMY_ECHO = True  # 印出所有 SQL 查詢
```

### 3. 使用 Flask Shell

```bash
flask shell

>>> from app.models.member import Member
>>> Member.query.all()
>>> # 互動式測試 models
```

## API 測試工具

### 使用 curl

**註冊**:
```bash
curl -X POST http://localhost:5000/api/register \
  -H "Content-Type: application/json" \
  -d '{
    "taiwan_id": "A123456789",
    "name": "王小明",
    "email": "wang@example.com",
    "password": "Pass1234"
  }'
```

**驗證**:
```bash
curl -X POST http://localhost:5000/api/verify \
  -H "Content-Type: application/json" \
  -d '{
    "member_id": 1,
    "code": "123456"
  }'
```

### 使用 Postman

1. Import `specs/001-member-registration/contracts/registration-api.yaml`
2. 使用範例 requests 測試

## 效能檢查

### 資料庫索引驗證

```bash
sqlite3 dev.db ".schema member"
# 確認 taiwan_id 有 UNIQUE INDEX
```

### 查詢效能分析

```python
from flask import Flask
from app import db

# 在查詢前啟用
from sqlalchemy import event
from sqlalchemy.engine import Engine
import time

@event.listens_for(Engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    conn.info.setdefault('query_start_time', []).append(time.time())

@event.listens_for(Engine, "after_cursor_execute")
def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    total = time.time() - conn.info['query_start_time'].pop(-1)
    print(f"Query took {total:.4f}s: {statement}")
```

## 部署準備

### 生產環境檢查清單

- [ ] 更換 `SECRET_KEY` 為安全的隨機值
- [ ] 使用 PostgreSQL 取代 SQLite
- [ ] 設定真實的 E-Mail 服務（Sendgrid/AWS SES）
- [ ] 啟用 HTTPS
- [ ] 設定 CORS（如需前端分離）
- [ ] 使用 Gunicorn 或 uWSGI 作為 WSGI 伺服器
- [ ] 設定 Nginx 作為反向代理
- [ ] 啟用日誌記錄與監控
- [ ] 定期備份資料庫
- [ ] 實作 Rate Limiting（防止濫用）

## 參考資源

### 專案文件

- [Specification](./spec.md) - 功能規格
- [Data Model](./data-model.md) - 資料模型定義
- [API Contract](./contracts/registration-api.yaml) - API 規格
- [Research](./research.md) - 技術決策

### 外部資源

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy Documentation](https://docs.sqlalchemy.org/)
- [Flask-Mail Documentation](https://flask-mail.readthedocs.io/)
- [WTForms Documentation](https://wtforms.readthedocs.io/)

## 取得協助

如遇到問題：

1. 查閱本文件的「常見問題」章節
2. 檢查 `research.md` 的技術決策說明
3. 查看 API 契約 `contracts/registration-api.yaml`
4. 執行測試確認環境設定正確

## 下一步

環境設定完成後，請執行 `/speckit.tasks` 產生詳細的實作任務清單。
