"""Helpers for running a live Ansible collection and ingesting the result."""

from __future__ import annotations

import os
import subprocess
from dataclasses import dataclass
from pathlib import Path

from .db import get_connection
from .ingest import ingest_snapshot, load_snapshot


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_ANSIBLE_CONFIG = PROJECT_ROOT / "ansible" / "ansible.cfg"
DEFAULT_INVENTORY = PROJECT_ROOT / "ansible" / "inventory.ini"
DEFAULT_PLAYBOOK = PROJECT_ROOT / "ansible" / "playbooks" / "collect_cmdb.yml"
DEFAULT_SNAPSHOT = PROJECT_ROOT / "sample_data" / "cmdb_snapshot.generated.json"


@dataclass(frozen=True)
class CollectionResult:
    host_count: int
    snapshot_path: Path
    ansible_stdout: str
    ansible_stderr: str


def build_ansible_environment() -> dict[str, str]:
    env = os.environ.copy()
    env.setdefault("ANSIBLE_HOST_KEY_CHECKING", "False")
    env.setdefault("ANSIBLE_CONFIG", str(DEFAULT_ANSIBLE_CONFIG))

    private_key = env.get("CMDB_ANSIBLE_PRIVATE_KEY")
    if private_key and "ANSIBLE_PRIVATE_KEY_FILE" not in env:
        env["ANSIBLE_PRIVATE_KEY_FILE"] = private_key

    return env


def run_live_collection(
    inventory_path: Path = DEFAULT_INVENTORY,
    playbook_path: Path = DEFAULT_PLAYBOOK,
    snapshot_path: Path = DEFAULT_SNAPSHOT,
) -> CollectionResult:
    command = [
        "ansible-playbook",
        "-i",
        str(inventory_path),
        str(playbook_path),
    ]

    completed = subprocess.run(
        command,
        cwd=PROJECT_ROOT,
        env=build_ansible_environment(),
        capture_output=True,
        text=True,
        check=False,
    )

    if completed.returncode != 0:
        error_output = completed.stderr.strip() or completed.stdout.strip() or "Unknown Ansible error."
        raise RuntimeError(f"Live collection failed: {error_output}")

    snapshot = load_snapshot(snapshot_path)
    with get_connection() as conn:
        host_count = ingest_snapshot(conn, snapshot)

    return CollectionResult(
        host_count=host_count,
        snapshot_path=snapshot_path,
        ansible_stdout=completed.stdout,
        ansible_stderr=completed.stderr,
    )
