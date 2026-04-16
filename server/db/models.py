"""SQLAlchemy models for Google Workspace AI Controller."""

from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, Index
from sqlalchemy.orm import relationship, declarative_base
from cryptography.fernet import Fernet
import os
import base64

Base = declarative_base()


class EncryptionMixin:
    """Mixin for handling field encryption."""

    _cipher = None

    @classmethod
    def get_cipher(cls):
        """Get or create Fernet cipher instance."""
        if cls._cipher is None:
            key = os.environ.get("ENCRYPTION_KEY")
            if not key:
                # Generate a key if not set (for development)
                key = base64.urlsafe_b64encode(os.urandom(32)).decode()
                os.environ["ENCRYPTION_KEY"] = key
            cls._cipher = Fernet(key.encode() if isinstance(key, str) else key)
        return cls._cipher

    @classmethod
    def encrypt(cls, value: str) -> str:
        """Encrypt a string value."""
        if not value:
            return value
        cipher = cls.get_cipher()
        return cipher.encrypt(value.encode()).decode()

    @classmethod
    def decrypt(cls, value: str) -> str:
        """Decrypt a string value."""
        if not value:
            return value
        cipher = cls.get_cipher()
        return cipher.decrypt(value.encode()).decode()


class User(Base):
    """User model for storing user information."""

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    google_id = Column(String(255), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)

    # Relationships
    settings = relationship("Settings", back_populates="user", uselist=False, cascade="all, delete-orphan")
    google_tokens = relationship("GoogleToken", back_populates="user", cascade="all, delete-orphan")
    chat_messages = relationship("ChatMessage", back_populates="user", cascade="all, delete-orphan")
    activity_logs = relationship("ActivityLog", back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User(id={self.id}, email={self.email})>"


class Settings(Base, EncryptionMixin):
    """Settings model for storing user-specific configuration."""

    __tablename__ = "settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    ai_api_url = Column(String(512))
    ai_model = Column(String(255))
    ai_api_key_encrypted = Column(Text)
    google_client_id = Column(String(512))
    google_client_secret_encrypted = Column(Text)

    # Relationship
    user = relationship("User", back_populates="settings")

    def set_ai_api_key(self, value: str):
        """Set encrypted AI API key."""
        self.ai_api_key_encrypted = self.encrypt(value) if value else None

    def get_ai_api_key(self) -> str:
        """Get decrypted AI API key."""
        return self.decrypt(self.ai_api_key_encrypted) if self.ai_api_key_encrypted else None

    def set_google_client_secret(self, value: str):
        """Set encrypted Google client secret."""
        self.google_client_secret_encrypted = self.encrypt(value) if value else None

    def get_google_client_secret(self) -> str:
        """Get decrypted Google client secret."""
        return self.decrypt(self.google_client_secret_encrypted) if self.google_client_secret_encrypted else None

    def __repr__(self):
        return f"<Settings(id={self.id}, user_id={self.user_id})>"


class GoogleToken(Base, EncryptionMixin):
    """Google OAuth token storage with encryption."""

    __tablename__ = "google_tokens"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    access_token_encrypted = Column(Text, nullable=False)
    refresh_token_encrypted = Column(Text)
    expires_at = Column(DateTime, nullable=False, index=True)
    scopes = Column(Text)  # JSON array stored as text

    # Relationship
    user = relationship("User", back_populates="google_tokens")

    def set_access_token(self, value: str):
        """Set encrypted access token."""
        self.access_token_encrypted = self.encrypt(value)

    def get_access_token(self) -> str:
        """Get decrypted access token."""
        return self.decrypt(self.access_token_encrypted)

    def set_refresh_token(self, value: str):
        """Set encrypted refresh token."""
        self.refresh_token_encrypted = self.encrypt(value) if value else None

    def get_refresh_token(self) -> str:
        """Get decrypted refresh token."""
        return self.decrypt(self.refresh_token_encrypted) if self.refresh_token_encrypted else None

    def __repr__(self):
        return f"<GoogleToken(id={self.id}, user_id={self.user_id}, expires_at={self.expires_at})>"

    __table_args__ = (
        Index("ix_google_tokens_user_expires", "user_id", "expires_at"),
    )


class ChatMessage(Base):
    """Chat message history storage."""

    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    role = Column(String(50), nullable=False)  # 'user', 'assistant', 'system'
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)

    # Relationship
    user = relationship("User", back_populates="chat_messages")

    def __repr__(self):
        return f"<ChatMessage(id={self.id}, user_id={self.user_id}, role={self.role})>"

    __table_args__ = (
        Index("ix_chat_messages_user_timestamp", "user_id", "timestamp"),
    )


class ActivityLog(Base):
    """Activity log for tracking user actions and system events."""

    __tablename__ = "activity_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    type = Column(String(100), nullable=False, index=True)  # 'email_sent', 'calendar_event', 'doc_created', etc.
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False, index=True)
    title = Column(String(512))
    details_json = Column(Text)  # JSON object stored as text
    status = Column(String(50), default="success")  # 'success', 'failed', 'pending'

    # Relationship
    user = relationship("User", back_populates="activity_logs")

    def __repr__(self):
        return f"<ActivityLog(id={self.id}, user_id={self.user_id}, type={self.type}, status={self.status})>"

    __table_args__ = (
        Index("ix_activity_logs_user_timestamp", "user_id", "timestamp"),
        Index("ix_activity_logs_user_type", "user_id", "type"),
    )
