"""Alembic environment configuration."""

from logging.config import fileConfig
from sqlalchemy import engine_from_config, pool
from alembic import context
import os
import sys
from flask import current_app

# Add the backend directory to Python path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app import db  # noqa: E402

# Alembic Config object
config = context.config

# Load logging config only if the file actually exists
if config.config_file_name and os.path.exists(config.config_file_name):
    fileConfig(config.config_file_name)

# Prefer Flask app's metadata if available; fallback to db.metadata
try:
    target_metadata = current_app.extensions["migrate"].db.metadata  # type: ignore[attr-defined]
except Exception:
    target_metadata = db.metadata


def _get_sqlalchemy_url() -> str:
    """Resolve SQLAlchemy URL prioritizing Flask config, then env var, finally sqlite file."""
    try:
        url = current_app.config.get("SQLALCHEMY_DATABASE_URI")  # type: ignore[attr-defined]
        if url:
            return str(url)
    except Exception:
        pass
    return os.environ.get("DATABASE_URL", "sqlite:///app.db")


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = _get_sqlalchemy_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode."""
    configuration = config.get_section(config.config_ini_section) or {}
    configuration["sqlalchemy.url"] = _get_sqlalchemy_url()

    connectable = engine_from_config(
        configuration,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
