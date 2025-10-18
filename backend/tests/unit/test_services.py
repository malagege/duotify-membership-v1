import pytest
from datetime import datetime, timedelta
from werkzeug.security import check_password_hash
from app.services.registration import RegistrationService
from app.services.verification import VerificationService
from app.models.member import Member


class TestRegistrationService:
    """註冊服務測試"""
    
    def test_register_member_success(self, db_session, app):
        """測試成功註冊會員"""
        with app.app_context():
            member = RegistrationService.register_member(
                taiwan_id="A123456789",
                name="王小明",
                email="wang@example.com",
                password="Pass1234"
            )
            
            assert member.id is not None
            assert member.taiwan_id == "A123456789"
            assert member.name == "王小明"
            assert member.is_verified is False
            assert check_password_hash(member.password_hash, "Pass1234")
    
    def test_register_member_invalid_taiwan_id(self, app):
        """測試無效的身分證字號"""
        with app.app_context():
            with pytest.raises(ValueError, match="身分證字號"):
                RegistrationService.register_member(
                    taiwan_id="INVALID",
                    name="王小明",
                    email="wang@example.com",
                    password="Pass1234"
                )
    
    def test_register_duplicate_taiwan_id(self, db_session, app):
        """測試重複的身分證字號"""
        with app.app_context():
            # 註冊第一個會員
            RegistrationService.register_member(
                taiwan_id="A123456789",
                name="王小明",
                email="wang@example.com",
                password="Pass1234"
            )
            
            # 嘗試用相同身分證字號註冊
            with pytest.raises(ValueError, match="已註冊"):
                RegistrationService.register_member(
                    taiwan_id="A123456789",
                    name="李小華",
                    email="li@example.com",
                    password="Pass1234"
                )
    
    def test_get_member_by_taiwan_id(self, db_session, app):
        """測試透過身分證取得會員"""
        with app.app_context():
            member = RegistrationService.register_member(
                taiwan_id="A123456789",
                name="王小明",
                email="wang@example.com",
                password="Pass1234"
            )
            
            retrieved = RegistrationService.get_member_by_taiwan_id("A123456789")
            assert retrieved.id == member.id
    
    def test_mark_as_verified(self, db_session, app):
        """測試標記會員為已驗證"""
        with app.app_context():
            member = RegistrationService.register_member(
                taiwan_id="A123456789",
                name="王小明",
                email="wang@example.com",
                password="Pass1234"
            )
            
            updated = RegistrationService.mark_as_verified(member.id)
            assert updated.is_verified is True


class TestVerificationService:
    """驗證碼服務測試"""
    
    def test_generate_code(self, app):
        """測試產生驗證碼"""
        with app.app_context():
            code = VerificationService.generate_code()
            assert len(code) == 6
            assert code.isdigit()
    
    def test_create_verification_code(self, db_session, app):
        """測試建立驗證碼"""
        with app.app_context():
            member = RegistrationService.register_member(
                taiwan_id="A123456789",
                name="王小明",
                email="wang@example.com",
                password="Pass1234"
            )
            
            code = VerificationService.create_verification_code(member.id)
            assert code.member_id == member.id
            assert len(code.code) == 6
            assert code.is_used is False
    
    def test_verify_code_success(self, db_session, app):
        """測試成功驗證驗證碼"""
        with app.app_context():
            member = RegistrationService.register_member(
                taiwan_id="A123456789",
                name="王小明",
                email="wang@example.com",
                password="Pass1234"
            )
            
            code = VerificationService.create_verification_code(member.id)
            verified = VerificationService.verify_code(member.id, code.code)
            
            assert verified.is_used is True
            assert verified.used_at is not None
    
    def test_verify_code_invalid(self, db_session, app):
        """測試無效驗證碼"""
        with app.app_context():
            member = RegistrationService.register_member(
                taiwan_id="A123456789",
                name="王小明",
                email="wang@example.com",
                password="Pass1234"
            )
            
            with pytest.raises(ValueError, match="驗證碼錯誤"):
                VerificationService.verify_code(member.id, "000000")
    
    def test_verify_code_expired(self, db_session, app):
        """測試過期驗證碼"""
        with app.app_context():
            member = RegistrationService.register_member(
                taiwan_id="A123456789",
                name="王小明",
                email="wang@example.com",
                password="Pass1234"
            )
            
            from app import db
            from app.models.verification import VerificationCode
            
            # 建立過期的驗證碼
            code = VerificationCode(
                member_id=member.id,
                code="123456",
                created_at=datetime.utcnow() - timedelta(minutes=6)
            )
            db.session.add(code)
            db.session.commit()
            
            with pytest.raises(ValueError, match="已過期"):
                VerificationService.verify_code(member.id, "123456")
    
    def test_can_resend(self, db_session, app):
        """測試是否可以重新寄送驗證碼"""
        with app.app_context():
            member = RegistrationService.register_member(
                taiwan_id="A123456789",
                name="王小明",
                email="wang@example.com",
                password="Pass1234"
            )
            
            # 首次可以寄送
            assert VerificationService.can_resend(member.id) is True
            
            # 建立驗證碼
            VerificationService.create_verification_code(member.id)
            
            # 立即不可以寄送（小於 1 分鐘）
            assert VerificationService.can_resend(member.id) is False
            
            # 修改時間，使其超過 1 分鐘
            from app import db
            from app.models.verification import VerificationCode
            latest = VerificationCode.query.filter_by(member_id=member.id).order_by(
                VerificationCode.created_at.desc()
            ).first()
            latest.created_at = datetime.utcnow() - timedelta(minutes=2)
            db.session.commit()
            
            # 現在可以重新寄送
            assert VerificationService.can_resend(member.id) is True
