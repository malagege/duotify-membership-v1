import secrets
from datetime import datetime, timedelta
from app import db
from app.models.member import Member
from app.models.verification import VerificationCode


class VerificationService:
    """驗證碼服務"""
    
    @staticmethod
    def generate_code() -> str:
        """產生 6 位數驗證碼"""
        return ''.join([str(secrets.randbelow(10)) for _ in range(6)])
    
    @staticmethod
    def create_verification_code(member_id: int) -> VerificationCode:
        """
        為會員產生新的驗證碼
        
        Args:
            member_id: 會員 ID
            
        Returns:
            新建立的 VerificationCode 物件
            
        Raises:
            ValueError: 當會員不存在時
        """
        member = Member.query.get(member_id)
        if not member:
            raise ValueError("找不到此會員")
        
        code = VerificationService.generate_code()
        
        verification_code = VerificationCode(
            member_id=member_id,
            code=code,
            created_at=datetime.utcnow(),
            is_used=False
        )
        
        db.session.add(verification_code)
        db.session.commit()
        
        return verification_code
    
    @staticmethod
    def get_latest_code(member_id: int) -> VerificationCode:
        """取得會員最新的驗證碼"""
        return VerificationCode.query.filter_by(member_id=member_id).order_by(
            VerificationCode.created_at.desc()
        ).first()
    
    @staticmethod
    def verify_code(member_id: int, code: str) -> VerificationCode:
        """
        驗證提供的驗證碼
        
        Args:
            member_id: 會員 ID
            code: 提供的 6 位數驗證碼
            
        Returns:
            使用過的 VerificationCode 物件
            
        Raises:
            ValueError: 當驗證碼無效、已過期、或已使用時
        """
        # 查詢驗證碼
        verification_code = VerificationCode.query.filter_by(
            member_id=member_id,
            code=code,
            is_used=False
        ).first()
        
        if not verification_code:
            raise ValueError("驗證碼錯誤")
        
        # 檢查是否過期
        if verification_code.is_expired():
            raise ValueError("驗證碼已過期")
        
        # 標記為已使用
        verification_code.is_used = True
        verification_code.used_at = datetime.utcnow()
        db.session.commit()
        
        return verification_code
    
    @staticmethod
    def can_resend(member_id: int) -> bool:
        """
        檢查是否可以重新寄送驗證碼（距上次寄送超過 1 分鐘）
        
        Args:
            member_id: 會員 ID
            
        Returns:
            True 如果可以寄送，False 如果需要等待
        """
        latest_code = VerificationService.get_latest_code(member_id)
        if not latest_code:
            return True
        
        # 檢查距上次寄送是否超過 1 分鐘
        elapsed = datetime.utcnow() - latest_code.created_at
        return elapsed >= timedelta(minutes=1)
    
    @staticmethod
    def get_next_resend_time(member_id: int) -> datetime:
        """取得下次可寄送的時間"""
        latest_code = VerificationService.get_latest_code(member_id)
        if not latest_code:
            return datetime.utcnow()
        
        return latest_code.created_at + timedelta(minutes=1)
