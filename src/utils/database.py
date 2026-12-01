from sqlalchemy.ext.asyncio import AsyncEngine, create_async_engine, async_sessionmaker, AsyncSession

from config.config import settings

engine:AsyncEngine | None = None
session_factory:async_sessionmaker[AsyncSession] | None = None

def init_sqlalchemy_engine():
    global engine,session_factory
    engine = create_async_engine(
        settings.database_url, # 必须
        echo=True, # 可选的
    )

    session_factory = async_sessionmaker(engine)

async def close_db_engine():
    await engine.dispose()




