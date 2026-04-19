from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker

from pitstop_ai_orchestrator.db.models import SessionMemoryRecord
from pitstop_ai_orchestrator.db.session import get_session_factory


class SessionMemory:
    def __init__(self, session_factory: async_sessionmaker[AsyncSession] | None = None) -> None:
        self._session_factory = session_factory or get_session_factory()

    async def save_summary(self, conversation_id: str, summary: str, facts: list[str] | None = None) -> None:
        async with self._session_factory() as session:
            record = await session.get(SessionMemoryRecord, conversation_id)
            if record is None:
                session.add(
                    SessionMemoryRecord(
                        conversation_id=conversation_id,
                        summary=summary,
                        facts=facts or [],
                    )
                )
            else:
                record.summary = summary
                record.facts = facts or []
            await session.commit()

    async def get_summary(self, conversation_id: str) -> str | None:
        async with self._session_factory() as session:
            record = await session.get(SessionMemoryRecord, conversation_id)
            if record is None:
                return None
            return record.summary
