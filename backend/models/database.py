"""
SQLAlchemy database models for RefineAI.
Schema is designed for SQLite (dev) and PostgreSQL (production).
"""
from datetime import datetime
from typing import Optional
from sqlalchemy import (
    create_engine, Column, Integer, String, Float, Boolean,
    DateTime, Text, ForeignKey, JSON
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./refineai.db")

# SQLite-specific connect_args for thread safety
connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(DATABASE_URL, connect_args=connect_args, echo=False)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


class Workflow(Base):
    __tablename__ = "workflows"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(200), nullable=False, index=True)
    category = Column(String(50), nullable=False)          # operations/infrastructure/business/customer/sustainability
    workflow_type = Column(String(50), nullable=False)     # execution/efficiency/exception/expansion
    status = Column(String(20), default="active")          # active/paused/error/running
    description = Column(Text, nullable=True)
    ai_implementation_notes = Column(Text, nullable=True)
    data_sources = Column(JSON, nullable=True)             # list of data source names
    metrics = Column(JSON, nullable=True)                  # dict of metric_name: value
    decisions = Column(JSON, nullable=True)                # list of decision objects
    last_run = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    alerts = relationship("Alert", back_populates="workflow")


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    severity = Column(String(20), nullable=False)          # CRITICAL/WARNING/INFO
    message = Column(Text, nullable=False)
    source = Column(String(100), nullable=True)            # which agent/sensor generated this
    workflow_id = Column(Integer, ForeignKey("workflows.id"), nullable=True)
    sensor_id = Column(String(50), nullable=True)
    resolved = Column(Boolean, default=False)
    resolved_at = Column(DateTime, nullable=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    workflow = relationship("Workflow", back_populates="alerts")


class AgentExecution(Base):
    __tablename__ = "agent_executions"

    id = Column(Integer, primary_key=True, index=True)
    agent_name = Column(String(100), nullable=False, index=True)
    query = Column(Text, nullable=False)
    response_json = Column(JSON, nullable=True)
    execution_time_ms = Column(Integer, nullable=True)
    is_demo_mode = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)


class SensorReading(Base):
    __tablename__ = "sensor_readings"

    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(String(50), nullable=False, index=True)
    sensor_type = Column(String(50), nullable=False)       # temperature/pressure/flow/h2s/health/energy
    value = Column(Float, nullable=False)
    unit = Column(String(20), nullable=False)
    location = Column(String(100), nullable=True)
    is_anomaly = Column(Boolean, default=False)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)


def create_tables():
    Base.metadata.create_all(bind=engine)
