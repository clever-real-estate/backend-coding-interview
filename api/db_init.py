import hashlib
import os

from database import get_pool


async def init_db() -> None:
    """
    Idempotent setup: creates tables, indexes, and triggers, then upserts the
    seed user defined in environment variables. Safe to call on every startup.
    """
    pool = get_pool()
    async with pool.acquire() as conn:

        # ── Trigger function ─────────────────────────────────────────────────
        await conn.execute("""
            CREATE OR REPLACE FUNCTION update_updated_at_column()
            RETURNS TRIGGER AS $$
            BEGIN
                NEW.updated_at = NOW();
                RETURN NEW;
            END;
            $$ LANGUAGE plpgsql;
        """)

        # ── Users table ──────────────────────────────────────────────────────
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id            UUID         PRIMARY KEY DEFAULT gen_random_uuid(),
                first_name    VARCHAR(255) NOT NULL,
                last_name     VARCHAR(255) NOT NULL,
                email         VARCHAR(255) NOT NULL,
                api_key_hash  VARCHAR(64)  NOT NULL,
                active        BOOLEAN      NOT NULL DEFAULT TRUE,
                created_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
                updated_at    TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
                CONSTRAINT uq_users_email        UNIQUE (email),
                CONSTRAINT uq_users_api_key_hash UNIQUE (api_key_hash)
            );
        """)

        await conn.execute("DROP TRIGGER IF EXISTS trg_users_updated_at ON users;")
        await conn.execute("""
            CREATE TRIGGER trg_users_updated_at
                BEFORE UPDATE ON users
                FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
        """)

        # ── pg_trgm extension (enables GIN indexes for partial-text LIKE) ────
        await conn.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm;")

        # ── Photos table ─────────────────────────────────────────────────────
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS photos (
                id                      BIGINT      PRIMARY KEY,
                width                   INTEGER     NOT NULL,
                height                  INTEGER     NOT NULL,
                url                     TEXT        NOT NULL,
                photographer            TEXT        NOT NULL,
                photographer_url        TEXT        NOT NULL,
                photographer_id         BIGINT      NOT NULL,
                avg_color               VARCHAR(7),
                src                     JSONB       NOT NULL,
                alt                     TEXT        NOT NULL,
                photographer_normalized TEXT        NOT NULL,
                alt_normalized          TEXT        NOT NULL,
                created_at              TIMESTAMPTZ NOT NULL DEFAULT NOW(),
                updated_at              TIMESTAMPTZ NOT NULL DEFAULT NOW()
            );
        """)

        # B-tree indexes for exact-match / range filters
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_photos_photographer_id "
            "ON photos(photographer_id);"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_photos_created_at ON photos(created_at);"
        )
        await conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_photos_updated_at ON photos(updated_at);"
        )

        # GIN trigram indexes for fast partial-text LIKE on normalized columns
        await conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_photos_photographer_trgm
                ON photos USING GIN (photographer_normalized gin_trgm_ops);
        """)
        await conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_photos_alt_trgm
                ON photos USING GIN (alt_normalized gin_trgm_ops);
        """)

        await conn.execute("DROP TRIGGER IF EXISTS trg_photos_updated_at ON photos;")
        await conn.execute("""
            CREATE TRIGGER trg_photos_updated_at
                BEFORE UPDATE ON photos
                FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();
        """)

        # ── Seed default user ─────────────────────────────────────────────────
        api_key = os.environ["API_KEY"]
        key_hash = hashlib.sha256(api_key.encode()).hexdigest()

        await conn.execute(
            """
            INSERT INTO users (first_name, last_name, email, api_key_hash)
            VALUES ($1, $2, $3, $4)
            ON CONFLICT (email) DO UPDATE
                SET api_key_hash = EXCLUDED.api_key_hash,
                    updated_at   = NOW();
            """,
            os.environ["SEED_FIRST_NAME"],
            os.environ["SEED_LAST_NAME"],
            os.environ["SEED_EMAIL"],
            key_hash,
        )

    print("✓ Database initialized and seed user upserted.")
