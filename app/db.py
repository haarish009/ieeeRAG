import asyncpg
from pgvector.asyncpg import register_vector

from app.config import get_settings


async def create_pool() -> asyncpg.Pool:
    settings = get_settings()

    async def init_connection(conn: asyncpg.Connection) -> None:
        await register_vector(conn)

    return await asyncpg.create_pool(
        dsn=settings.database_url,
        init=init_connection,
        min_size=1,
        max_size=10,
    )
