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
