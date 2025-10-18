import pytest
from datetime import datetime, timedelta
from app.models.member import Member
from app.models.verification import VerificationCode
from app import db


class TestMemberModel:
    """Member model 測試"""
    
    def test_create_member(self, db_session):
        """測試建立會員"""
        member = Member(
            taiwan_id="A123456789",
            name="王小明",
            email="wang@example.com",
            password_hash="pbkdf2:sha256:...",
            is_verified=False
        )
        db_session.add(member)
        db_session.commit()
        
        retrieved = Member.query.filter_by(taiwan_id="A123456789").first()
        assert retrieved is not None
        assert retrieved.name == "王小明"
        assert retrieved.is_verified is False
    
    def test_member_unique_taiwan_id(self, db_session):
        """測試身分證字號唯一性"""
        member1 = Member(
            taiwan_id="A123456789",
            name="王小明",
            email="wang@example.com",
            password_hash="pbkdf2:sha256:..."
        )
        db_session.add(member1)
        db_session.commit()
        
        # 嘗試建立相同身分證的會員
        member2 = Member(
            taiwan_id="A123456789",
            name="李小華",
            email="li@example.com",
            password_hash="pbkdf2:sha256:..."
        )
        db_session.add(member2)
        
        with pytest.raises(Exception):  # SQLAlchemy integrity error
            db_session.commit()
    
    def test_member_relationship_with_verification_codes(self, db_session):
        """測試會員與驗證碼的關聯"""
        member = Member(
            taiwan_id="A123456789",
            name="王小明",
            email="wang@example.com",
            password_hash="pbkdf2:sha256:..."
        )
        db_session.add(member)
        db_session.flush()
        
        code = VerificationCode(
            member_id=member.id,
            code="123456"
        )
        db_session.add(code)
        db_session.commit()
        
        assert len(member.verification_codes) == 1
        assert member.verification_codes[0].code == "123456"


class TestVerificationCodeModel:
    """VerificationCode model 測試"""
    
    def test_create_verification_code(self, db_session):
        """測試建立驗證碼"""
        member = Member(
            taiwan_id="A123456789",
            name="王小明",
            email="wang@example.com",
            password_hash="pbkdf2:sha256:..."
        )
        db_session.add(member)
        db_session.flush()
        
        code = VerificationCode(
            member_id=member.id,
            code="123456",
            is_used=False
        )
        db_session.add(code)
        db_session.commit()
        
        retrieved = VerificationCode.query.filter_by(code="123456").first()
        assert retrieved is not None
        assert retrieved.is_used is False
    
    def test_is_expired_not_expired(self, db_session):
        """測試新建立的驗證碼未過期"""
        member = Member(
            taiwan_id="A123456789",
            name="王小明",
            email="wang@example.com",
            password_hash="pbkdf2:sha256:..."
        )
        db_session.add(member)
        db_session.flush()
        
        code = VerificationCode(
            member_id=member.id,
            code="123456",
            created_at=datetime.utcnow()
        )
        db_session.add(code)
        db_session.commit()
        
        assert code.is_expired() is False
    
    def test_is_expired_expired(self, db_session):
        """測試過期驗證碼判斷"""
        member = Member(
            taiwan_id="A123456789",
            name="王小明",
            email="wang@example.com",
            password_hash="pbkdf2:sha256:..."
        )
        db_session.add(member)
        db_session.flush()
        
        # 建立 6 分鐘前的驗證碼
        code = VerificationCode(
            member_id=member.id,
            code="123456",
            created_at=datetime.utcnow() - timedelta(minutes=6)
        )
        db_session.add(code)
        db_session.commit()
        
        assert code.is_expired() is True
