# Data Model: 會員註冊流程

**Feature**: 001-member-registration  
**Date**: 2025-10-18  
**Status**: Complete

## 概述

本文件定義會員註冊流程所需的資料模型，包含實體定義、欄位規格、關聯關係與驗證規則。

## Entity Relationship Diagram

```
┌─────────────────────┐
│      Member         │
│  (會員帳號)          │
├─────────────────────┤
│ id (PK)             │
│ taiwan_id (UNIQUE)  │───┐
│ name                │   │
│ email               │   │
│ password_hash       │   │
│ is_verified         │   │
│ created_at          │   │
│ updated_at          │   │
└─────────────────────┘   │
                          │ 1:N
                          │
                          ▼
        ┌──────────────────────────┐
        │  VerificationCode        │
        │  (驗證碼記錄)             │
        ├──────────────────────────┤
        │ id (PK)                  │
        │ member_id (FK)           │
        │ code                     │
        │ created_at               │
        │ is_used                  │
        │ used_at                  │
        └──────────────────────────┘
```

## Entity: Member (會員帳號)

### 用途
儲存會員的基本資料與驗證狀態。

### 欄位定義

| 欄位名稱 | 資料型別 | 約束條件 | 說明 |
|---------|---------|---------|------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | 會員唯一識別碼 |
| taiwan_id | String(10) | UNIQUE, NOT NULL | 台灣身分證字號（唯一） |
| name | String(100) | NOT NULL | 會員姓名 |
| email | String(255) | NOT NULL | E-Mail 地址 |
| password_hash | String(255) | NOT NULL | 加密後的密碼 |
| is_verified | Boolean | NOT NULL, DEFAULT FALSE | 是否已完成 E-Mail 驗證 |
| created_at | DateTime | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 註冊時間（UTC） |
| updated_at | DateTime | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 最後更新時間（UTC） |

### 索引設計

```sql
CREATE UNIQUE INDEX idx_member_taiwan_id ON member(taiwan_id);
CREATE INDEX idx_member_email ON member(email);
CREATE INDEX idx_member_verified ON member(is_verified);
```

**Rationale**:
- `taiwan_id`: UNIQUE 索引確保不重複，加速查重
- `email`: 加速登入查詢
- `is_verified`: 加速功能權限檢查

### 驗證規則

#### 欄位層級驗證

**taiwan_id**:
- 格式: 1 個英文大寫字母 + 1 個數字（1 或 2）+ 8 個數字
- 正規表達式: `^[A-Z][12]\d{8}$`
- 檢查碼驗證: 必須通過台灣身分證字號檢查碼演算法
- 唯一性: 系統內不可重複

**name**:
- 長度: 1-100 字元
- 不可為空白

**email**:
- 格式: 標準 E-Mail 格式
- 正規表達式: `^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$`

**password** (明文，儲存前加密):
- 長度: 8-20 字元
- 必須包含: 至少 1 個英文大寫、1 個英文小寫、1 個數字
- 正規表達式: `^(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{8,20}$`

**password_hash**:
- 使用 Werkzeug `generate_password_hash` 產生
- 格式: `pbkdf2:sha256:<salt>$<hash>`

#### 商業邏輯驗證

- 註冊時: `taiwan_id` 不可與現有會員重複
- 登入時: `email` 或 `taiwan_id` 必須存在且密碼正確
- 功能限制: `is_verified=False` 的會員無法使用特定功能

### 狀態轉換

```
[未註冊] 
    │
    ▼ (填寫表單並送出)
[已註冊 / 未驗證] (is_verified=False)
    │
    ▼ (輸入正確驗證碼)
[已註冊 / 已驗證] (is_verified=True)
```

### SQLAlchemy Model 定義

```python
from datetime import datetime
from sqlalchemy import Boolean, DateTime, String, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app import db

class Member(db.Model):
    __tablename__ = 'member'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    taiwan_id: Mapped[str] = mapped_column(String(10), unique=True, nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, 
        nullable=False, 
        default=datetime.utcnow, 
        onupdate=datetime.utcnow
    )
    
    # Relationships
    verification_codes: Mapped[list["VerificationCode"]] = relationship(
        back_populates="member",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self):
        return f'<Member {self.taiwan_id}>'
```

## Entity: VerificationCode (驗證碼記錄)

### 用途
儲存發送給會員的 E-Mail 驗證碼，追蹤使用狀態與過期時間。

### 欄位定義

| 欄位名稱 | 資料型別 | 約束條件 | 說明 |
|---------|---------|---------|------|
| id | Integer | PRIMARY KEY, AUTO_INCREMENT | 驗證碼記錄唯一識別碼 |
| member_id | Integer | FOREIGN KEY (member.id), NOT NULL | 關聯的會員 ID |
| code | String(6) | NOT NULL | 6 位數驗證碼 |
| created_at | DateTime | NOT NULL, DEFAULT CURRENT_TIMESTAMP | 產生時間（UTC） |
| is_used | Boolean | NOT NULL, DEFAULT FALSE | 是否已使用 |
| used_at | DateTime | NULL | 使用時間（UTC） |

### 索引設計

```sql
CREATE INDEX idx_verification_member_created ON verification_code(member_id, created_at DESC);
CREATE INDEX idx_verification_code ON verification_code(code);
```

**Rationale**:
- 複合索引 `(member_id, created_at)`: 查詢特定會員的最新驗證碼
- `code`: 加速驗證碼查詢與驗證

### 驗證規則

#### 欄位層級驗證

**code**:
- 格式: 6 位數字
- 正規表達式: `^\d{6}$`
- 產生方式: 使用 `secrets` 模組的密碼學等級隨機數

**member_id**:
- 必須是有效的 Member.id
- 外鍵約束確保參照完整性

#### 商業邏輯驗證

- **過期判斷**: `created_at + 5 分鐘 < 現在時間` → 過期
- **重複使用防止**: `is_used=True` 的驗證碼不可再次使用
- **重新寄送限制**: 同一會員最後一次驗證碼寄送時間 < 1 分鐘前，不可再次寄送

### 狀態轉換

```
[產生驗證碼]
    │ (is_used=False, created_at=now)
    │
    ▼
[已寄送 / 未使用]
    │
    ├─▶ (超過 5 分鐘) → [已過期]
    │
    └─▶ (使用者輸入正確驗證碼) → [已使用] (is_used=True, used_at=now)
```

### 生命週期管理

- **產生**: 使用者送出註冊表單或點擊重新寄送時產生
- **驗證**: 使用者輸入驗證碼時查詢並驗證
- **清理**: 建議每日清理超過 24 小時的舊記錄（cron job）

```python
# 清理腳本範例
from datetime import datetime, timedelta

def cleanup_old_verification_codes():
    threshold = datetime.utcnow() - timedelta(hours=24)
    VerificationCode.query.filter(
        VerificationCode.created_at < threshold
    ).delete()
    db.session.commit()
```

### SQLAlchemy Model 定義

```python
from datetime import datetime
from sqlalchemy import Boolean, DateTime, String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app import db

class VerificationCode(db.Model):
    __tablename__ = 'verification_code'
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    member_id: Mapped[int] = mapped_column(Integer, ForeignKey('member.id'), nullable=False, index=True)
    code: Mapped[str] = mapped_column(String(6), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=datetime.utcnow, index=True)
    is_used: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    used_at: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    
    # Relationships
    member: Mapped["Member"] = relationship(back_populates="verification_codes")
    
    def is_expired(self) -> bool:
        """檢查驗證碼是否過期（5 分鐘）"""
        from datetime import timedelta
        expiry_time = self.created_at + timedelta(minutes=5)
        return datetime.utcnow() > expiry_time
    
    def __repr__(self):
        return f'<VerificationCode {self.code} for Member {self.member_id}>'
```

## 資料庫 Migration

使用 Flask-Migrate (Alembic) 管理 schema 變更：

```bash
# 初始化 migration
flask db init

# 建立 migration
flask db migrate -m "Create member and verification_code tables"

# 執行 migration
flask db upgrade
```

## 資料完整性

### 參照完整性

- `VerificationCode.member_id` → `Member.id`: ON DELETE CASCADE
  - 刪除會員時自動刪除相關驗證碼

### 交易管理

所有涉及多個資料表的操作必須使用交易：

```python
from app import db

try:
    # 建立會員
    member = Member(...)
    db.session.add(member)
    db.session.flush()  # 取得 member.id
    
    # 建立驗證碼
    code = VerificationCode(member_id=member.id, ...)
    db.session.add(code)
    
    # 提交交易
    db.session.commit()
except Exception as e:
    db.session.rollback()
    raise
```

## 效能考量

### 查詢最佳化

**最常見查詢**:

1. 檢查身分證字號是否存在:
   ```python
   Member.query.filter_by(taiwan_id=taiwan_id).first()
   # 使用 UNIQUE 索引，O(log n)
   ```

2. 取得會員最新驗證碼:
   ```python
   VerificationCode.query.filter_by(member_id=member_id)\
       .order_by(VerificationCode.created_at.desc())\
       .first()
   # 使用複合索引 (member_id, created_at)
   ```

3. 驗證碼驗證:
   ```python
   VerificationCode.query.filter_by(code=code, is_used=False).first()
   # 使用 code 索引
   ```

### 預估資料量

- **Member**: 假設 10,000 使用者
  - 每筆約 500 bytes
  - 總計約 5 MB

- **VerificationCode**: 每個會員平均 2-3 筆（包含重新寄送）
  - 30,000 筆 × 200 bytes = 6 MB
  - 定期清理後維持在較小規模

## 資料範例

### Member 範例資料

```python
{
    "id": 1,
    "taiwan_id": "A123456789",
    "name": "王小明",
    "email": "wang@example.com",
    "password_hash": "pbkdf2:sha256:260000$8oaB...",
    "is_verified": True,
    "created_at": "2025-10-18T12:00:00Z",
    "updated_at": "2025-10-18T12:05:00Z"
}
```

### VerificationCode 範例資料

```python
{
    "id": 1,
    "member_id": 1,
    "code": "123456",
    "created_at": "2025-10-18T12:01:00Z",
    "is_used": True,
    "used_at": "2025-10-18T12:05:00Z"
}
```

## 總結

資料模型設計完成，涵蓋：
- ✅ 2 個主要實體（Member, VerificationCode）
- ✅ 所有必要欄位與約束
- ✅ 適當的索引設計
- ✅ 完整的驗證規則
- ✅ SQLAlchemy ORM 定義
- ✅ 效能與完整性考量
