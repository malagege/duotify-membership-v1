# Research: 會員註冊流程技術決策

**Feature**: 001-member-registration  
**Date**: 2025-10-18  
**Status**: Complete

## 研究目標

本文件記錄會員註冊流程的技術選型與最佳實踐研究結果。

## 決策記錄

### 1. Python 版本選擇

**Decision**: Python 3.11+

**Rationale**:
- Python 3.11 提供顯著的效能提升（相較 3.10 快 10-60%）
- 更好的錯誤訊息與除錯體驗
- 支援最新的 type hints 特性，提升程式碼品質
- Flask 3.0+ 與 SQLAlchemy 2.0+ 完全支援

**Alternatives Considered**:
- Python 3.10: 穩定但效能較差
- Python 3.12: 太新，部分套件可能尚未完全支援

### 2. ORM 框架：SQLAlchemy 2.0+

**Decision**: 使用 SQLAlchemy 2.0+ 作為 ORM 框架

**Rationale**:
- SQLAlchemy First workflow 符合專案需求
- 2.0 版本提供更好的型別提示支援
- 支援 async/await（未來擴展需求）
- 強大的 migration 工具（Alembic）
- 與 Flask-SQLAlchemy 無縫整合

**Best Practices**:
- 使用 declarative base 定義 models
- 每個 model 獨立檔案，提升可維護性
- 使用 relationship 定義關聯，避免手動 JOIN
- 啟用 lazy loading 策略最佳化查詢效能

**Alternatives Considered**:
- Django ORM: 需要整個 Django 框架，過於龐大
- Peewee: 輕量但功能較少，不適合複雜需求

### 3. 資料庫選擇：SQLite → PostgreSQL

**Decision**: 開發使用 SQLite，生產環境建議 PostgreSQL

**Rationale**:
- SQLite: 零設定，適合開發與測試
- PostgreSQL: 生產級特性（ACID、併發控制、效能）
- SQLAlchemy 抽象層讓資料庫遷移容易

**Best Practices**:
- 使用環境變數切換資料庫連線
- Migration 腳本必須在兩種資料庫測試
- 避免使用資料庫特定功能

**Alternatives Considered**:
- MySQL: 功能足夠但 PostgreSQL JSON 支援更好
- MongoDB: NoSQL 不適合關聯式資料需求

### 4. 密碼加密：Werkzeug Security

**Decision**: 使用 Werkzeug 的 `generate_password_hash` 與 `check_password_hash`

**Rationale**:
- Flask 內建，無需額外相依性
- 預設使用 pbkdf2:sha256（安全且經過驗證）
- 自動處理 salt 與 hash
- 簡單易用的 API

**Best Practices**:
```python
from werkzeug.security import generate_password_hash, check_password_hash

# 儲存密碼
hashed = generate_password_hash(password, method='pbkdf2:sha256')

# 驗證密碼
is_valid = check_password_hash(hashed, password)
```

**Alternatives Considered**:
- bcrypt: 需要額外安裝，但 Werkzeug 已足夠安全
- passlib: 功能強大但對此需求過於複雜

### 5. E-Mail 寄送：Flask-Mail

**Decision**: 使用 Flask-Mail 套件

**Rationale**:
- Flask 生態系標準方案
- 支援 SMTP、Sendgrid、AWS SES 等多種後端
- 簡單的 API，易於測試
- 支援 HTML 與純文字 E-Mail

**Best Practices**:
```python
from flask_mail import Mail, Message

mail = Mail(app)

msg = Message(
    '您的驗證碼',
    sender='noreply@example.com',
    recipients=[user.email]
)
msg.html = render_template('emails/verification.html', code=code)
mail.send(msg)
```

**Configuration**:
- 開發環境: SMTP (Gmail/Mailtrap)
- 生產環境: Sendgrid/AWS SES（建議）

**Alternatives Considered**:
- 直接使用 smtplib: 太底層，需手動處理很多細節
- Celery + email: 對此需求過於複雜（未來若需非同步可考慮）

### 6. 表單驗證：WTForms

**Decision**: 使用 WTForms + Flask-WTF

**Rationale**:
- Flask 生態系標準表單處理方案
- 內建 CSRF 保護
- 豐富的驗證器（validators）
- 支援自訂驗證邏輯

**Best Practices**:
```python
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Email, Length, Regexp

class RegistrationForm(FlaskForm):
    taiwan_id = StringField('身分證字號', validators=[
        DataRequired(),
        Regexp(r'^[A-Z][12]\d{8}$', message='身分證字號格式錯誤')
    ])
    password = PasswordField('密碼', validators=[
        DataRequired(),
        Length(min=8, max=20),
        Regexp(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).+$', 
               message='密碼必須包含大小寫英文與數字')
    ])
```

**Alternatives Considered**:
- Marshmallow: 更適合 API 序列化，對表單處理較複雜
- 手動驗證: 容易出錯且缺乏 CSRF 保護

### 7. 台灣身分證字號驗證

**Decision**: 實作自訂驗證器，包含格式與檢查碼驗證

**Rationale**:
- 台灣身分證字號有特定演算法（加權計算檢查碼）
- 僅驗證格式不足以防止錯誤輸入
- 提升資料品質

**Implementation**:
```python
def validate_taiwan_id(id_number: str) -> bool:
    """驗證台灣身分證字號格式與檢查碼"""
    if not re.match(r'^[A-Z][12]\d{8}$', id_number):
        return False
    
    # 英文字母對應數字
    letter_map = {
        'A': 10, 'B': 11, 'C': 12, 'D': 13, 'E': 14, 'F': 15,
        'G': 16, 'H': 17, 'I': 34, 'J': 18, 'K': 19, 'L': 20,
        'M': 21, 'N': 22, 'O': 35, 'P': 23, 'Q': 24, 'R': 25,
        'S': 26, 'T': 27, 'U': 28, 'V': 29, 'W': 32, 'X': 30,
        'Y': 31, 'Z': 33
    }
    
    # 檢查碼計算
    letter_value = letter_map[id_number[0]]
    checksum = (letter_value // 10) + (letter_value % 10) * 9
    
    weights = [8, 7, 6, 5, 4, 3, 2, 1, 1]
    for i, weight in enumerate(weights):
        checksum += int(id_number[i + 1]) * weight
    
    return checksum % 10 == 0
```

**Reference**: 內政部身分證字號編碼原則

### 8. 驗證碼產生

**Decision**: 使用 `secrets` 模組產生 6 位數數字驗證碼

**Rationale**:
- `secrets` 模組提供密碼學等級的隨機數
- 比 `random` 模組更安全
- Python 3.6+ 標準函式庫

**Implementation**:
```python
import secrets

def generate_verification_code() -> str:
    """產生 6 位數驗證碼"""
    return ''.join([str(secrets.randbelow(10)) for _ in range(6)])
```

**Alternatives Considered**:
- random.randint: 不適合安全性需求
- uuid: 太長且包含非數字字元

### 9. 驗證碼過期處理

**Decision**: 使用資料庫欄位記錄產生時間，應用層判斷過期

**Rationale**:
- 不使用 Redis（依使用者需求）
- SQLite/PostgreSQL 的 DATETIME 欄位足以處理
- 應用層邏輯清晰易懂

**Implementation**:
```python
from datetime import datetime, timedelta

def is_code_expired(created_at: datetime) -> bool:
    """檢查驗證碼是否過期（5 分鐘）"""
    expiry_time = created_at + timedelta(minutes=5)
    return datetime.utcnow() > expiry_time
```

**Best Practices**:
- 使用 UTC 時間避免時區問題
- 定期清理過期驗證碼（可用 cron job 或背景任務）

### 10. 測試策略

**Decision**: pytest + pytest-flask + pytest-cov

**Rationale**:
- pytest: Python 最流行的測試框架
- pytest-flask: 提供 Flask 測試夾具（fixtures）
- pytest-cov: 程式碼覆蓋率報告

**Test Structure**:
```
tests/
├── conftest.py              # 共用 fixtures
├── contract/                # API 契約測試
│   └── test_registration_api.py
├── integration/             # 整合測試
│   ├── test_registration_flow.py
│   └── test_verification_flow.py
└── unit/                    # 單元測試
    ├── test_models.py
    ├── test_validators.py
    └── test_services.py
```

**Best Practices**:
- 每個測試獨立資料庫（使用 SQLite in-memory）
- Mock E-Mail 寄送避免實際發信
- 測試覆蓋率目標 > 80%

## 效能考量

### 1. 資料庫查詢最佳化

- 身分證字號建立唯一索引（UNIQUE INDEX）
- E-Mail 建立索引加速查詢
- 使用 SELECT FOR UPDATE 防止競爭條件

### 2. E-Mail 寄送

- 開發環境: 同步寄送（簡單）
- 生產環境建議: 背景任務（Celery/RQ）避免阻塞請求

### 3. 驗證碼查詢

- 使用複合索引（member_id + created_at）
- 定期清理過期記錄減少表格大小

## 安全性考量

### 1. 密碼安全
- ✅ 使用 pbkdf2:sha256 加密
- ✅ 永不記錄明文密碼
- ✅ 密碼強度規則（8-20 字元，大小寫+數字）

### 2. CSRF 保護
- ✅ Flask-WTF 自動處理 CSRF token

### 3. 驗證碼安全
- ✅ 使用 secrets 模組產生
- ✅ 5 分鐘過期限制
- ✅ 1 分鐘重新寄送間隔

### 4. SQL Injection 防護
- ✅ SQLAlchemy ORM 自動參數化查詢

### 5. XSS 防護
- ✅ Jinja2 模板自動跳脫（escape）

## 部署建議

### 開發環境
```bash
export FLASK_ENV=development
export DATABASE_URL=sqlite:///dev.db
export MAIL_SERVER=localhost
export MAIL_PORT=1025  # Mailtrap
```

### 生產環境
```bash
export FLASK_ENV=production
export DATABASE_URL=postgresql://user:pass@host/db
export MAIL_SERVER=smtp.sendgrid.net
export MAIL_USERNAME=apikey
export MAIL_PASSWORD=<sendgrid-api-key>
```

## 結論

所有技術決策已完成，無待釐清項目（NEEDS CLARIFICATION）。可進入 Phase 1 設計階段。
