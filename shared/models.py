from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    ForeignKey,
    DateTime,
    JSON
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class RequestStatus(Base):
    __tablename__ = "requests_status"

    id = Column(Integer, primary_key=True, index=True)
    status = Column(String(20), nullable=False)
    result = Column(Text)


class TelegramUser(Base):
    __tablename__ = "telegram_users"

    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    first_name = Column(String(100))
    created_at = Column(DateTime, default=datetime.utcnow)

    games = relationship("Game", back_populates="user")


class Game(Base):
    __tablename__ = "games"

    id = Column(Integer, primary_key=True)
    telegram_user_id = Column(Integer, ForeignKey("telegram_users.id"), nullable=False)

    status = Column(String(20), default="in_progress", nullable=False)
    score = Column(Integer, default=0, nullable=False)
    current_question_index = Column(Integer, default=0, nullable=False)

    quiz_json = Column(JSON, nullable=False)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        default=datetime.utcnow,
        onupdate=datetime.utcnow
    )

    user = relationship("TelegramUser", back_populates="games")
    answers = relationship("Answer", back_populates="game", cascade="all, delete-orphan")


class Answer(Base):
    __tablename__ = "answers"

    id = Column(Integer, primary_key=True)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)

    question_index = Column(Integer, nullable=False)
    chosen_answer = Column(String(255), nullable=False)
    is_correct = Column(Boolean, nullable=False)

    answered_at = Column(DateTime, default=datetime.utcnow)

    game = relationship("Game", back_populates="answers")
