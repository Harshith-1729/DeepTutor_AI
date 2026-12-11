"""Database connection and schema for persistent, user-scoped application state."""

from __future__ import annotations

import os
from pathlib import Path

from sqlalchemy import Column, DateTime, Integer, MetaData, String, Table, Text, create_engine
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.engine import Engine
from sqlalchemy.types import JSON


DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/app.db")
if DATABASE_URL.startswith("postgres://"):
    DATABASE_URL = DATABASE_URL.replace("postgres://", "postgresql://", 1)

if DATABASE_URL.startswith("sqlite"):
    Path("data").mkdir(parents=True, exist_ok=True)

engine: Engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {},
)

metadata = MetaData()
json_type = JSONB if DATABASE_URL.startswith("postgresql") else JSON

users = Table(
    "users",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("email", String(320), unique=True, nullable=False),
    Column("password_hash", Text, nullable=False),
    Column("created_at", DateTime, nullable=False),
)

sessions = Table(
    "conversation_sessions",
    metadata,
    Column("id", String(64), primary_key=True),
    Column("user_id", Integer, nullable=False),
    Column("name", String(80), nullable=False),
    Column("messages", json_type, nullable=False),
    Column("display", json_type, nullable=False),
    Column("updated_at", DateTime, nullable=False),
)

progress = Table(
    "progress",
    metadata,
    Column("id", Integer, primary_key=True),
    Column("user_id", Integer, nullable=False),
    Column("subject", String(80), nullable=False),
    Column("concept", String(160), nullable=False),
    Column("correct", Integer, nullable=False, default=0),
    Column("attempts", Integer, nullable=False, default=0),
    Column("last_updated", DateTime, nullable=False),
)

metadata.create_all(engine)
