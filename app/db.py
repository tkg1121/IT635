"""Database connection helpers for the CMDB application."""

from __future__ import annotations

import os
from dataclasses import dataclass

import psycopg
from psycopg.rows import dict_row


@dataclass(frozen=True)
class DatabaseSettings:
    database: str
    user: str
    password: str
    host: str
    port: int

    @classmethod
    def from_env(cls) -> "DatabaseSettings":
        return cls(
            database=os.getenv("CMDB_DB_NAME", "cmdb"),
            user=os.getenv("CMDB_DB_USER", "cmdb_app"),
            password=os.getenv("CMDB_DB_PASSWORD", "cmdb_app"),
            host=os.getenv("CMDB_DB_HOST", "127.0.0.1"),
            port=int(os.getenv("CMDB_DB_PORT", "5432")),
        )


def get_connection() -> psycopg.Connection:
    settings = DatabaseSettings.from_env()
    return psycopg.connect(
        dbname=settings.database,
        user=settings.user,
        password=settings.password,
        host=settings.host,
        port=settings.port,
        row_factory=dict_row,
    )
