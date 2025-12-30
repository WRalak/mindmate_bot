from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import os

Base = declarative_base()

class User(Base):
    __tablename__ = 'users'
    
    id = Column(Integer, primary_key=True)
    telegram_id = Column(Integer, unique=True, nullable=False)
    username = Column(String(100))
    first_name = Column(String(100))
    last_name = Column(String(100))
    join_date = Column(DateTime, default=datetime.utcnow)
    timezone = Column(String(50), default='UTC')
    preferences = Column(JSON, default={
        'daily_reminder': True,
        'reminder_time': '20:00',
        'theme': 'light',
        'language': 'en'
    })
    
class MoodEntry(Base):
    __tablename__ = 'mood_entries'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    mood_score = Column(Integer, nullable=False)  # 1-10 scale
    emotions = Column(JSON)  # ['happy', 'anxious', 'calm']
    note = Column(Text)
    timestamp = Column(DateTime, default=datetime.utcnow)
    tags = Column(JSON)
    
class JournalEntry(Base):
    __tablename__ = 'journal_entries'
    
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False)
    content = Column(Text, nullable=False)
    ai_insights = Column(JSON)  # AI-generated analysis
    sentiment_score = Column(Float)
    timestamp = Column(DateTime, default=datetime.utcnow)
    is_anonymous = Column(Integer, default=0)  # For community sharing