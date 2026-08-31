import asyncio

import asyncpg
from pgvector.asyncpg import register_vector

from app.config import get_settings

POOL_CONNECT_ATTEMPTS = 10
POOL_CONNECT_RETRY_SECONDS = 2.0


async def create_pool() -> asyncpg.Pool:
    settings = get_settings()

    async def init_connection(conn: asyncpg.Connection) -> None:
        await register_vector(conn)

    # A container's Docker DNS/network can lag a moment behind its process
    # starting (seen in practice as a `docker compose up` on a fresh network
    # failing with "Temporary failure in name resolution"), so retry the
    # initial connection instead of requiring a manual restart.
    for attempt in range(1, POOL_CONNECT_ATTEMPTS + 1):
        try:
            return await asyncpg.create_pool(
                dsn=settings.database_url,
                init=init_connection,
                min_size=1,
                max_size=10,
            )
        except (OSError, asyncpg.PostgresConnectionError):
            if attempt == POOL_CONNECT_ATTEMPTS:
                raise
            await asyncio.sleep(POOL_CONNECT_RETRY_SECONDS)

    raise AssertionError("unreachable")
