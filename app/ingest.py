"""Functions for ingesting normalized CMDB snapshots into PostgreSQL."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any


TWOPLACES = Decimal("0.01")


def load_snapshot(path: Path) -> dict[str, Any]:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def parse_timestamp(value: Any) -> datetime:
    if isinstance(value, datetime):
        return value
    if not value:
        return datetime.now(timezone.utc)
    return datetime.fromisoformat(str(value).replace("Z", "+00:00"))


def as_decimal(value: Any, default: str = "0.00") -> Decimal:
    if value in (None, ""):
        return Decimal(default).quantize(TWOPLACES)
    try:
        return Decimal(str(value)).quantize(TWOPLACES)
    except (InvalidOperation, ValueError):
        return Decimal(default).quantize(TWOPLACES)


def normalize_host(raw_host: dict[str, Any], generated_at: datetime) -> dict[str, Any]:
    storage_volumes = raw_host.get("storage_volumes", [])
    total_storage_gb = raw_host.get("total_storage_gb")

    if total_storage_gb is None:
        total_storage_gb = sum(as_decimal(item.get("total_gb", 0)) for item in storage_volumes)

    return {
        "hostname": raw_host["hostname"],
        "primary_ip": raw_host["primary_ip"],
        "operating_system": raw_host["operating_system"],
        "os_family": raw_host["os_family"],
        "kernel_version": raw_host.get("kernel_version"),
        "virtualization_type": raw_host.get("virtualization_type"),
        "virtualization_role": raw_host.get("virtualization_role"),
        "total_storage_gb": as_decimal(total_storage_gb),
        "last_seen": parse_timestamp(raw_host.get("last_seen") or generated_at),
        "users": raw_host.get("users", []),
        "storage_volumes": storage_volumes,
    }


def upsert_host(conn: Any, host: dict[str, Any]) -> int:
    with conn.cursor() as cur:
        cur.execute(
            """
            INSERT INTO hosts (
                hostname,
                primary_ip,
                operating_system,
                os_family,
                kernel_version,
                virtualization_type,
                virtualization_role,
                total_storage_gb,
                last_seen
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
            ON CONFLICT (hostname)
            DO UPDATE
            SET
                primary_ip = EXCLUDED.primary_ip,
                operating_system = EXCLUDED.operating_system,
                os_family = EXCLUDED.os_family,
                kernel_version = EXCLUDED.kernel_version,
                virtualization_type = EXCLUDED.virtualization_type,
                virtualization_role = EXCLUDED.virtualization_role,
                total_storage_gb = EXCLUDED.total_storage_gb,
                last_seen = EXCLUDED.last_seen,
                updated_at = NOW()
            RETURNING host_id
            """,
            (
                host["hostname"],
                host["primary_ip"],
                host["operating_system"],
                host["os_family"],
                host["kernel_version"],
                host["virtualization_type"],
                host["virtualization_role"],
                host["total_storage_gb"],
                host["last_seen"],
            ),
        )
        row = cur.fetchone()
        if row is None:
            raise RuntimeError(f"Failed to upsert host: {host['hostname']}")
        return int(row["host_id"])


def replace_users(conn: Any, host_id: int, users: list[dict[str, Any]], collected_at: datetime) -> None:
    with conn.cursor() as cur:
        cur.execute("DELETE FROM users WHERE host_id = %s", (host_id,))
        for user in users:
            cur.execute(
                """
                INSERT INTO users (
                    host_id,
                    username,
                    uid,
                    home_directory,
                    shell,
                    disabled,
                    is_system,
                    collected_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    host_id,
                    user["username"],
                    int(user["uid"]),
                    user["home_directory"],
                    user["shell"],
                    bool(user.get("disabled", False)),
                    bool(user.get("is_system", False)),
                    collected_at,
                ),
            )


def replace_storage_volumes(
    conn: Any,
    host_id: int,
    volumes: list[dict[str, Any]],
    collected_at: datetime,
) -> None:
    with conn.cursor() as cur:
        cur.execute("DELETE FROM storage_volumes WHERE host_id = %s", (host_id,))
        for volume in volumes:
            cur.execute(
                """
                INSERT INTO storage_volumes (
                    host_id,
                    device_name,
                    mount_point,
                    filesystem_type,
                    total_gb,
                    used_gb,
                    available_gb,
                    usage_percent,
                    collected_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                (
                    host_id,
                    volume.get("device_name"),
                    volume["mount_point"],
                    volume.get("filesystem_type"),
                    as_decimal(volume.get("total_gb")),
                    as_decimal(volume.get("used_gb")),
                    as_decimal(volume.get("available_gb")),
                    as_decimal(volume.get("usage_percent")),
                    collected_at,
                ),
            )


def ingest_snapshot(conn: Any, snapshot: dict[str, Any]) -> int:
    generated_at = parse_timestamp(snapshot.get("generated_at"))
    ingested_hosts = 0

    with conn.transaction():
        for raw_host in snapshot.get("hosts", []):
            host = normalize_host(raw_host, generated_at)
            host_id = upsert_host(conn, host)
            replace_users(conn, host_id, host["users"], host["last_seen"])
            replace_storage_volumes(conn, host_id, host["storage_volumes"], host["last_seen"])
            ingested_hosts += 1

    return ingested_hosts
