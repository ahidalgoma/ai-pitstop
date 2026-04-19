from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

from pitstop_ai_orchestrator.core.config import get_settings

SCHEMA_NAME = get_settings().db_schema


class Base(DeclarativeBase):
    metadata = MetaData(schema=SCHEMA_NAME)
