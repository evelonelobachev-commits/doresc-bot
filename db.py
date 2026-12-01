import logging
import os
import sqlite3
from pathlib import Path

logger = logging.getLogger("locator_bot.db")

BASE_DIR = Path(__file__).resolve().parent
SQLITE_PATH = BASE_DIR / "users.db"
DATABASE_URL = os.getenv("DATABASE_URL", "").strip()

_pg_pool = None


async def init_db() -> None:
    global _pg_pool
    if DATABASE_URL:
        import asyncpg

        _pg_pool = await asyncpg.create_pool(
            DATABASE_URL,
            min_size=1,
            max_size=5,
            max_inactive_connection_lifetime=60,
            statement_cache_size=0,
        )
        async with _pg_pool.acquire() as conn:
            await conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id BIGINT PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    lang TEXT DEFAULT 'ro',
                    created_at TIMESTAMPTZ DEFAULT NOW()
                )
                """
            )
            await conn.execute(
                "ALTER TABLE users ADD COLUMN IF NOT EXISTS lang TEXT DEFAULT 'ro'"
            )
            await conn.execute(
                """
                CREATE TABLE IF NOT EXISTS promo_clicks (
                    user_id BIGINT NOT NULL,
                    event TEXT NOT NULL,
                    created_at TIMESTAMPTZ DEFAULT NOW(),
                    PRIMARY KEY (user_id, event)
                )
                """
            )
        logger.info("Baza de date PostgreSQL inițializată.")
    else:
        with sqlite3.connect(SQLITE_PATH) as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    lang TEXT DEFAULT 'ro',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cols = [r[1] for r in conn.execute("PRAGMA table_info(users)").fetchall()]
            if "lang" not in cols:
                conn.execute("ALTER TABLE users ADD COLUMN lang TEXT DEFAULT 'ro'")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS promo_clicks (
                    user_id INTEGER NOT NULL,
                    event TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    PRIMARY KEY (user_id, event)
                )
                """
            )
            conn.commit()
        logger.info("Baza de date SQLite inițializată (%s).", SQLITE_PATH.name)


async def close_db() -> None:
    global _pg_pool
    if _pg_pool is not None:
        await _pg_pool.close()
        _pg_pool = None


async def save_user(user_id: int, username: str | None, full_name: str) -> None:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO users (user_id, username, full_name)
                VALUES ($1, $2, $3)
                ON CONFLICT (user_id) DO UPDATE
                SET username = EXCLUDED.username,
                    full_name = EXCLUDED.full_name
                """,
                user_id,
                username,
                full_name,
            )
    else:
        with sqlite3.connect(SQLITE_PATH) as conn:
            conn.execute(
                """
                INSERT INTO users (user_id, username, full_name)
                VALUES (?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = excluded.username,
                    full_name = excluded.full_name
                """,
                (user_id, username, full_name),
            )
            conn.commit()


async def save_user_lang(user_id: int, lang: str) -> None:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            await conn.execute(
                "UPDATE users SET lang = $2 WHERE user_id = $1",
                user_id,
                lang,
            )
    else:
        with sqlite3.connect(SQLITE_PATH) as conn:
            conn.execute("UPDATE users SET lang = ? WHERE user_id = ?", (lang, user_id))
            conn.commit()


async def get_all_user_langs() -> dict[int, str]:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            rows = await conn.fetch("SELECT user_id, lang FROM users WHERE lang IS NOT NULL")
            return {int(r["user_id"]): str(r["lang"]) for r in rows}
    with sqlite3.connect(SQLITE_PATH) as conn:
        rows = conn.execute("SELECT user_id, lang FROM users WHERE lang IS NOT NULL").fetchall()
        return {int(r[0]): str(r[1]) for r in rows}


async def get_all_user_ids() -> list[int]:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            rows = await conn.fetch("SELECT user_id FROM users")
            return [int(row["user_id"]) for row in rows]
    with sqlite3.connect(SQLITE_PATH) as conn:
        rows = conn.execute("SELECT user_id FROM users").fetchall()
        return [int(row[0]) for row in rows]


async def get_recent_users(limit: int = 20) -> list[tuple[int, str | None, str | None]]:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT user_id, username, full_name FROM users ORDER BY created_at DESC LIMIT $1",
                limit,
            )
            return [(int(r["user_id"]), r["username"], r["full_name"]) for r in rows]
    with sqlite3.connect(SQLITE_PATH) as conn:
        rows = conn.execute(
            "SELECT user_id, username, full_name FROM users ORDER BY created_at DESC LIMIT ?",
            (limit,),
        ).fetchall()
        return [(int(r[0]), r[1], r[2]) for r in rows]


async def get_all_users() -> list[tuple[int, str | None, str | None, str]]:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT user_id, username, full_name, created_at FROM users ORDER BY created_at DESC"
            )
            return [
                (int(r["user_id"]), r["username"], r["full_name"], str(r["created_at"])[:19])
                for r in rows
            ]
    with sqlite3.connect(SQLITE_PATH) as conn:
        rows = conn.execute(
            "SELECT user_id, username, full_name, created_at FROM users ORDER BY created_at DESC"
        ).fetchall()
        return [(int(r[0]), r[1], r[2], str(r[3])[:19]) for r in rows]


async def track_promo_click(user_id: int, event: str) -> None:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            await conn.execute(
                """
                INSERT INTO promo_clicks (user_id, event)
                VALUES ($1, $2)
                ON CONFLICT (user_id, event) DO NOTHING
                """,
                user_id,
                event,
            )
    else:
        with sqlite3.connect(SQLITE_PATH) as conn:
            conn.execute(
                """
                INSERT OR IGNORE INTO promo_clicks (user_id, event)
                VALUES (?, ?)
                """,
                (user_id, event),
            )
            conn.commit()


async def get_promo_stats() -> dict[str, int]:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            rows = await conn.fetch(
                "SELECT event, COUNT(*) AS cnt FROM promo_clicks GROUP BY event"
            )
            return {str(r["event"]): int(r["cnt"]) for r in rows}
    with sqlite3.connect(SQLITE_PATH) as conn:
        rows = conn.execute(
            "SELECT event, COUNT(*) FROM promo_clicks GROUP BY event"
        ).fetchall()
        return {str(r[0]): int(r[1]) for r in rows}


async def clear_promo_stats() -> None:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            await conn.execute("DELETE FROM promo_clicks")
    else:
        with sqlite3.connect(SQLITE_PATH) as conn:
            conn.execute("DELETE FROM promo_clicks")
            conn.commit()


async def count_users() -> int:
    if _pg_pool is not None:
        async with _pg_pool.acquire() as conn:
            val = await conn.fetchval("SELECT COUNT(*) FROM users")
            return int(val or 0)
    with sqlite3.connect(SQLITE_PATH) as conn:
        row = conn.execute("SELECT COUNT(*) FROM users").fetchone()
        return int(row[0] if row else 0)

