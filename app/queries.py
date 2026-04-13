"""Read-only query helpers used by the CLI and web dashboard."""

from __future__ import annotations

from typing import Any

from .db import get_connection


def normalize_value(value: Any) -> Any:
    if isinstance(value, memoryview):
        return value.tobytes().decode("utf-8", errors="replace")
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode("utf-8", errors="replace")
    if isinstance(value, list):
        return [normalize_value(item) for item in value]
    if isinstance(value, dict):
        return {key: normalize_value(item) for key, item in value.items()}
    return value


def normalize_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [normalize_value(row) for row in rows]


def fetch_dashboard_summary() -> dict[str, Any]:
    summary_query = """
        SELECT
            COUNT(*) AS total_hosts,
            COALESCE(SUM(user_count), 0) AS total_users,
            COALESCE(SUM(volume_count), 0) AS total_volumes,
            MAX(last_seen) AS last_collection,
            COUNT(*) FILTER (WHERE COALESCE(virtualization_type, '') IN ('lxc', 'container')) AS container_count,
            COUNT(*) FILTER (WHERE COALESCE(virtualization_type, '') IN ('kvm', 'qemu')) AS vm_count
        FROM (
            SELECT
                h.host_id,
                h.last_seen,
                h.virtualization_type,
                COUNT(DISTINCT u.user_id) AS user_count,
                COUNT(DISTINCT v.volume_id) AS volume_count
            FROM hosts h
            LEFT JOIN users u ON u.host_id = h.host_id
            LEFT JOIN storage_volumes v ON v.host_id = h.host_id
            GROUP BY h.host_id
        ) summarized_hosts
    """

    os_breakdown_query = """
        SELECT
            os_family,
            COUNT(*) AS host_count
        FROM hosts
        GROUP BY os_family
        ORDER BY host_count DESC, os_family
    """

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(summary_query)
        summary = cur.fetchone() or {}
        cur.execute(os_breakdown_query)
        summary["os_breakdown"] = normalize_rows(cur.fetchall())

    return normalize_value(summary)


def fetch_hosts() -> list[dict[str, Any]]:
    query = """
        SELECT
            h.host_id,
            h.hostname,
            host(h.primary_ip) AS primary_ip,
            h.operating_system,
            h.os_family,
            h.kernel_version,
            h.virtualization_type,
            h.virtualization_role,
            h.total_storage_gb,
            COUNT(DISTINCT u.user_id) AS user_count,
            COUNT(DISTINCT v.volume_id) AS volume_count,
            h.last_seen
        FROM hosts h
        LEFT JOIN users u ON u.host_id = h.host_id
        LEFT JOIN storage_volumes v ON v.host_id = h.host_id
        GROUP BY h.host_id
        ORDER BY h.hostname
    """

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(query)
        return normalize_rows(cur.fetchall())


def fetch_host_details(hostname: str) -> dict[str, Any] | None:
    host_query = """
        SELECT
            host_id,
            hostname,
            host(primary_ip) AS primary_ip,
            operating_system,
            os_family,
            kernel_version,
            virtualization_type,
            virtualization_role,
            total_storage_gb,
            last_seen,
            created_at,
            updated_at
        FROM hosts
        WHERE hostname = %s
    """

    users_query = """
        SELECT
            username,
            uid,
            home_directory,
            shell,
            disabled,
            is_system,
            collected_at
        FROM users
        WHERE host_id = %s
        ORDER BY uid, username
    """

    storage_query = """
        SELECT
            device_name,
            mount_point,
            filesystem_type,
            total_gb,
            used_gb,
            available_gb,
            usage_percent,
            collected_at
        FROM storage_volumes
        WHERE host_id = %s
        ORDER BY mount_point
    """

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(host_query, (hostname,))
        host_row = cur.fetchone()
        if host_row is None:
            return None

        cur.execute(users_query, (host_row["host_id"],))
        users = normalize_rows(cur.fetchall())

        cur.execute(storage_query, (host_row["host_id"],))
        storage = normalize_rows(cur.fetchall())

    return {
        "host": normalize_value(host_row),
        "users": users,
        "storage": storage,
    }


def fetch_high_utilization_volumes(limit: int = 5) -> list[dict[str, Any]]:
    query = """
        SELECT
            h.hostname,
            v.mount_point,
            v.filesystem_type,
            v.used_gb,
            v.total_gb,
            v.usage_percent
        FROM storage_volumes v
        JOIN hosts h ON h.host_id = v.host_id
        ORDER BY v.usage_percent DESC, h.hostname, v.mount_point
        LIMIT %s
    """

    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(query, (limit,))
        return normalize_rows(cur.fetchall())
