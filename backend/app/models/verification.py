from datetime import datetime, timedelta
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
        expiry_time = self.created_at + timedelta(minutes=5)
        return datetime.utcnow() > expiry_time
    
    def __repr__(self):
        return f'<VerificationCode {self.code} for Member {self.member_id}>'
