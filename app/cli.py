"""Command-line interface for the lightweight CMDB project."""

from __future__ import annotations

import argparse
from datetime import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any

from psycopg import Error as PsycopgError

from .db import get_connection
from .ingest import ingest_snapshot, load_snapshot


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_SNAPSHOT = PROJECT_ROOT / "sample_data" / "cmdb_snapshot.json"


def stringify(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, memoryview):
        return value.tobytes().decode("utf-8", errors="replace")
    if isinstance(value, (bytes, bytearray)):
        return bytes(value).decode("utf-8", errors="replace")
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, Decimal):
        return f"{value:.2f}"
    if isinstance(value, datetime):
        return value.isoformat(sep=" ", timespec="seconds")
    return str(value)


def print_table(rows: list[dict[str, Any]]) -> None:
    if not rows:
        print("No rows found.")
        return

    headers = list(rows[0].keys())
    widths = {header: len(header) for header in headers}

    for row in rows:
        for header in headers:
            widths[header] = max(widths[header], len(stringify(row.get(header))))

    header_line = " | ".join(header.ljust(widths[header]) for header in headers)
    divider = "-+-".join("-" * widths[header] for header in headers)

    print(header_line)
    print(divider)
    for row in rows:
        print(" | ".join(stringify(row.get(header)).ljust(widths[header]) for header in headers))


def list_hosts() -> None:
    query = """
        SELECT
            h.host_id,
            h.hostname,
            host(h.primary_ip) AS primary_ip,
            h.operating_system,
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
        rows = cur.fetchall()
    print_table(rows)


def show_users(hostname: str) -> None:
    query = """
        SELECT
            h.hostname,
            u.username,
            u.uid,
            u.home_directory,
            u.shell,
            u.disabled,
            u.is_system
        FROM users u
        JOIN hosts h ON h.host_id = u.host_id
        WHERE h.hostname = %s
        ORDER BY u.uid, u.username
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(query, (hostname,))
        rows = cur.fetchall()
    print_table(rows)


def show_storage(hostname: str) -> None:
    query = """
        SELECT
            h.hostname,
            v.device_name,
            v.mount_point,
            v.filesystem_type,
            v.total_gb,
            v.used_gb,
            v.available_gb,
            v.usage_percent
        FROM storage_volumes v
        JOIN hosts h ON h.host_id = v.host_id
        WHERE h.hostname = %s
        ORDER BY v.mount_point
    """
    with get_connection() as conn, conn.cursor() as cur:
        cur.execute(query, (hostname,))
        rows = cur.fetchall()
    print_table(rows)


def ingest_file(file_path: Path) -> None:
    snapshot = load_snapshot(file_path)
    with get_connection() as conn:
        host_count = ingest_snapshot(conn, snapshot)
    print(f"Ingested {host_count} host records from {file_path}.")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Lightweight CMDB command-line interface")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list-hosts", help="List all hosts in the CMDB")

    users_parser = subparsers.add_parser("show-users", help="List local users for a host")
    users_parser.add_argument("--host", required=True, help="Hostname to query")

    storage_parser = subparsers.add_parser("show-storage", help="List storage volumes for a host")
    storage_parser.add_argument("--host", required=True, help="Hostname to query")

    ingest_parser = subparsers.add_parser("ingest", help="Ingest a CMDB snapshot JSON file")
    ingest_parser.add_argument(
        "--file",
        default=str(DEFAULT_SNAPSHOT),
        help=f"Path to the snapshot file. Default: {DEFAULT_SNAPSHOT}",
    )

    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()

    try:
        if args.command == "list-hosts":
            list_hosts()
        elif args.command == "show-users":
            show_users(args.host)
        elif args.command == "show-storage":
            show_storage(args.host)
        elif args.command == "ingest":
            ingest_file(Path(args.file))
        else:
            parser.error(f"Unsupported command: {args.command}")
    except PsycopgError as exc:
        print(f"Database error: {exc}")
        return 1
    except FileNotFoundError as exc:
        print(f"File error: {exc}")
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
