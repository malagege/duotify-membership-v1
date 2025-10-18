from datetime import datetime
from werkzeug.security import generate_password_hash
from app import db
from app.models.member import Member
from app.validators.taiwan_id import validate_taiwan_id


class RegistrationService:
    """會員註冊服務"""
    
    @staticmethod
    def register_member(taiwan_id: str, name: str, email: str, password: str) -> Member:
        """
        註冊新會員
        
        Args:
            taiwan_id: 台灣身分證字號
            name: 會員姓名
            email: 電子郵件地址
            password: 密碼（明文）
            
        Returns:
            新建立的 Member 物件
            
        Raises:
            ValueError: 當身分證已存在或格式無效時
        """
        # 驗證身分證格式
        if not validate_taiwan_id(taiwan_id):
            raise ValueError("身分證字號格式錯誤或檢查碼無效")
        
        # 檢查身分證是否已註冊
        existing = Member.query.filter_by(taiwan_id=taiwan_id.upper()).first()
        if existing:
            raise ValueError("此身分證字號已註冊")
        
        # 建立新會員
        member = Member(
            taiwan_id=taiwan_id.upper(),
            name=name,
            email=email,
            password_hash=generate_password_hash(password, method='pbkdf2:sha256'),
            is_verified=False,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.session.add(member)
        db.session.commit()
        
        return member
    
    @staticmethod
    def get_member_by_id(member_id: int) -> Member:
        """取得會員資訊"""
        return Member.query.get(member_id)
    
    @staticmethod
    def get_member_by_taiwan_id(taiwan_id: str) -> Member:
        """透過身分證字號取得會員"""
        return Member.query.filter_by(taiwan_id=taiwan_id.upper()).first()
    
    @staticmethod
    def get_member_by_email(email: str) -> Member:
        """透過 E-Mail 取得會員"""
        return Member.query.filter_by(email=email).first()
    
    @staticmethod
    def get_member_by_identifier(identifier: str) -> Member:
        """
        透過身分證字號或 E-Mail 取得會員
        
        Args:
            identifier: 身分證字號或 E-Mail
            
        Returns:
            找到的 Member 物件或 None
        """
        # 先試著當作身分證字號
        member = RegistrationService.get_member_by_taiwan_id(identifier)
        if member:
            return member
        
        # 再試著當作 E-Mail
        return RegistrationService.get_member_by_email(identifier)
    
    @staticmethod
    def mark_as_verified(member_id: int) -> Member:
        """標記會員為已驗證"""
        member = Member.query.get(member_id)
        if not member:
            raise ValueError("找不到此會員")
        
        member.is_verified = True
        member.updated_at = datetime.utcnow()
        db.session.commit()
        
        return member
