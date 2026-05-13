"""
Import BIRD Mini-Dev PostgreSQL dump into a local Postgres database.

The MINIDEV_postgresql folder contains a single ``BIRD_dev.sql`` dump that
creates **all 11 databases** in one shot.  This script creates a target
database (default ``bird_minidev``) and runs ``psql`` to load the dump.

    python -m scripts.benchmark.convert_bird
    python -m scripts.benchmark.convert_bird --overwrite
    python -m scripts.benchmark.convert_bird --bird-root data/minidev --dbname bird_minidev

After loading, each BIRD DB lives in its own **schema** inside the target
database.  For example, the ``formula_1`` database is accessible as schema
``formula_1`` in Postgres database ``bird_minidev``.

Requirements
------------
``psql`` must be on PATH (it ships with every Postgres installation).  No
Docker needed — we drive Postgres directly.
"""
from __future__ import annotations

import argparse
import logging
import subprocess
import sys
from pathlib import Path

import psycopg

from src.core.configs import config

logger = logging.getLogger(__name__)

DEFAULT_BIRD_ROOT = Path("data/minidev")
DEFAULT_DBNAME = "bird_minidev"


# ---------------------------------------------------------------------------
# Postgres helpers
# ---------------------------------------------------------------------------


def _admin_conninfo() -> str:
    return (
        f"host={config.POSTGRES_HOST} port={config.POSTGRES_PORT} "
        f"user={config.POSTGRES_USER} password={config.POSTGRES_PASSWORD} "
        f"dbname=postgres"
    )


def ensure_database(dbname: str) -> None:
    """Create ``dbname`` if it does not exist (idempotent)."""
    with psycopg.connect(_admin_conninfo(), autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname,))
            if cur.fetchone():
                logger.info("Database '%s' already exists", dbname)
                return
            logger.info("Creating database '%s' …", dbname)
            cur.execute(f'CREATE DATABASE "{dbname}"')


def drop_database(dbname: str) -> None:
    """Drop ``dbname``, terminating any open sessions first."""
    with psycopg.connect(_admin_conninfo(), autocommit=True) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
                "WHERE datname = %s AND pid <> pg_backend_pid()",
                (dbname,),
            )
            cur.execute(f'DROP DATABASE IF EXISTS "{dbname}"')
            logger.info("Dropped database '%s'", dbname)


# ---------------------------------------------------------------------------
# Main conversion logic
# ---------------------------------------------------------------------------


def import_bird(
    bird_root: Path,
    dbname: str,
    *,
    overwrite: bool = False,
) -> None:
    """
    Load ``MINIDEV_postgresql/BIRD_dev.sql`` into Postgres database ``dbname``.

    The SQL dump uses ``SET search_path`` to switch between schemas, so every
    BIRD DB ends up as its own schema inside ``dbname``.
    """
    sql_path = (bird_root / "MINIDEV_postgresql" / "BIRD_dev.sql").resolve()
    if not sql_path.exists():
        raise FileNotFoundError(
            f"BIRD PostgreSQL dump not found: {sql_path}\n"
            f"Expected layout: {bird_root}/MINIDEV_postgresql/BIRD_dev.sql"
        )

    if overwrite:
        drop_database(dbname)
    ensure_database(dbname)

    print(f"Loading {sql_path} → database '{dbname}' …")
    print("This may take several minutes (the dump is ~1 GB).\n")

    # Build psql connection DSN
    env_overrides = {
        "PGPASSWORD": config.POSTGRES_PASSWORD,
    }
    import os
    env = {**os.environ, **env_overrides}

    cmd = [
        "psql",
        "--host", config.POSTGRES_HOST,
        "--port", str(config.POSTGRES_PORT),
        "--username", config.POSTGRES_USER,
        "--dbname", dbname,
        "--file", str(sql_path),
        "--echo-errors",          # only print errors, not every statement
        "--single-transaction",   # wrap in one transaction for atomicity
    ]

    logger.info("Running: %s", " ".join(cmd))
    result = subprocess.run(cmd, env=env, text=True, capture_output=True)

    if result.stdout:
        print(result.stdout)
    if result.stderr:
        # psql writes progress to stderr even on success; only treat as fatal
        # if the return code is non-zero.
        print(result.stderr, file=sys.stderr)

    if result.returncode != 0:
        raise RuntimeError(
            f"psql failed (exit {result.returncode}). "
            f"Check the output above for details."
        )

    print(f"\n✅  BIRD Mini-Dev loaded into database '{dbname}'.")
    print("    Each BIRD DB is a separate schema, e.g. 'formula_1', 'card_games', …")
    print(
        "\nVerify in psql:\n"
        f"  psql -h {config.POSTGRES_HOST} -p {config.POSTGRES_PORT} "
        f"  -U {config.POSTGRES_USER} -d {dbname} -c '\\dn'"
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Import BIRD Mini-Dev PostgreSQL dump into a local Postgres DB."
    )
    parser.add_argument(
        "--bird-root",
        type=Path,
        default=DEFAULT_BIRD_ROOT,
        help=(
            "Path to the minidev directory that contains 'MINIDEV_postgresql/'. "
            f"Default: {DEFAULT_BIRD_ROOT}"
        ),
    )
    parser.add_argument(
        "--dbname",
        default=DEFAULT_DBNAME,
        help=f"Target Postgres database name. Default: {DEFAULT_DBNAME}",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Drop the target database before importing (destructive!).",
    )
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    import_bird(args.bird_root, args.dbname, overwrite=args.overwrite)


if __name__ == "__main__":
    main()
