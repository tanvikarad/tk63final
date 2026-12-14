from datetime import datetime, timedelta, timezone
import os
import uuid

import bcrypt
from jose import jwt
from sqlalchemy import Column, String, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from app.database import Base


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password_hash: str, password: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (TypeError, ValueError):
        return False


class User(Base):
    __tablename__ = 'users'

    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False
    )

    username = Column(
        String(50),
        unique=True,
        nullable=False,
        index=True
    )

    first_name = Column(String(50), nullable=True)
    last_name = Column(String(50), nullable=True)

    email = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    password_hash = Column(String(255), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    last_login = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
        nullable=False
    )


    calculations = relationship(
        "Calculation",
        back_populates="user",
        cascade="all, delete-orphan"
    )

    def __init__(self, *args, password=None, password_hash=None, **kwargs):
        super().__init__(*args, **kwargs)
        if password_hash:
            self.password_hash = password_hash
        elif password:
            if password.startswith("$2"):
                self.password_hash = password
            else:
                self.password_hash = hash_password(password)
        if "is_active" not in kwargs:
            self.is_active = True
        if "is_verified" not in kwargs:
            self.is_verified = False

    @property
    def password(self):
        return self.password_hash

    @password.setter
    def password(self, value):
        self.password_hash = hash_password(value) if value else None

    @staticmethod
    def hash_password(password: str) -> str:
        return hash_password(password)

    def verify_password(self, password: str) -> bool:
        return bool(self.password_hash and verify_password(self.password_hash, password))

    @classmethod
    def register(cls, db, data):
        password = data.get("password")
        if not password or len(password) < 6:
            raise ValueError("Password must be at least 6 characters long")

        existing = db.query(cls).filter(
            (cls.username == data.get("username")) | (cls.email == data.get("email"))
        ).first()
        if existing:
            raise ValueError("Username or email already exists")

        user = cls(
            username=data.get("username"),
            email=data.get("email"),
            first_name=data.get("first_name"),
            last_name=data.get("last_name"),
            password=password,
        )
        db.add(user)
        return user

    @classmethod
    def authenticate(cls, db, username_or_email, password):
        user = db.query(cls).filter(
            (cls.username == username_or_email) | (cls.email == username_or_email)
        ).first()
        if not user or not user.verify_password(password):
            return None
        user.last_login = datetime.utcnow()
        db.commit()
        token = cls.create_access_token({"sub": str(user.id)})
        return {
            "access_token": token,
            "token_type": "bearer",
            "user": user,
        }

    @staticmethod
    def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
        to_encode = data.copy()
        expire = datetime.now(timezone.utc) + (
            expires_delta or timedelta(minutes=30)
        )
        to_encode.update({"exp": expire})
        secret = os.getenv("JWT_SECRET_KEY", "dev-secret-key")
        return jwt.encode(to_encode, secret, algorithm="HS256")

    @staticmethod
    def verify_token(token: str):
        try:
            secret = os.getenv("JWT_SECRET_KEY", "dev-secret-key")
            payload = jwt.decode(token, secret, algorithms=["HS256"])
            subject = payload.get("sub")
            return uuid.UUID(subject) if subject else None
        except Exception:
            return None

    def __repr__(self):
        if self.first_name is not None or self.last_name is not None:
            name = f"{self.first_name or ''} {self.last_name or ''}".strip()
            return f"<User(name={name}, email={self.email})>"
        return f"<User(username={self.username}, email={self.email})>"
