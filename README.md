# IT 635 - Lightweight CMDB

This repository contains my IT 635 midterm project: a lightweight Configuration Management Database (CMDB) that collects host configuration data and stores it in PostgreSQL for querying through a Python application.

## Overview

The goal of this project is to automate the collection and storage of common system details that are often tracked manually in small IT environments.

The project tracks:

- hostname and IP address
- operating system and kernel version
- local user accounts
- storage volumes and disk usage

The solution is built with:

- PostgreSQL for relational storage
- Ansible for system data collection
- Python for ingestion and query workflows

## Repository Structure

```text
.
|-- ansible/
|   |-- inventory.ini
|   `-- playbooks/
|       `-- collect_cmdb.yml
|-- app/
|   |-- __init__.py
|   |-- cli.py
|   |-- db.py
|   `-- ingest.py
|-- sample_data/
|   `-- cmdb_snapshot.json
|-- screenshots/
|   |-- 01-proxmox-container-status.png
|   |-- 02-postgres-tables.png
|   |-- 03-postgres-hosts.png
|   |-- 04-cli-list-hosts.png
|   |-- 05-cli-show-users.png
|   |-- 06-cli-show-storage.png
|   `-- 07-cli-ingest.png
|-- sql/
|   |-- 00_create_database.sql
|   |-- 01_schema.sql
|   `-- 02_sample_data.sql
|-- .env.example
|-- .gitignore
|-- README.md
`-- requirements.txt
```

## Core Files

- database setup: [sql/00_create_database.sql](sql/00_create_database.sql)
- schema definition: [sql/01_schema.sql](sql/01_schema.sql)
- sample seed data: [sql/02_sample_data.sql](sql/02_sample_data.sql)
- Python CLI: [app/cli.py](app/cli.py)
- database connection helper: [app/db.py](app/db.py)
- ingestion logic: [app/ingest.py](app/ingest.py)
- Ansible inventory: [ansible/inventory.ini](ansible/inventory.ini)
- Ansible playbook: [ansible/playbooks/collect_cmdb.yml](ansible/playbooks/collect_cmdb.yml)
- sample collected snapshot: [sample_data/cmdb_snapshot.json](sample_data/cmdb_snapshot.json)

## Database Design

The schema uses three related tables:

- `hosts`
- `users`
- `storage_volumes`

Primary keys, foreign keys, and sequences are used to preserve relationships between records.

### PostgreSQL Session

The screenshots below were captured from the running Proxmox environment at `172.18.0.100` as `root`, using `pct exec 111 -- ...` to run commands inside the CMDB container.

**Container status from the Proxmox host**

![Proxmox container status](screenshots/01-proxmox-container-status.png)

**Table list**

![PostgreSQL tables](screenshots/02-postgres-tables.png)

**Host records**

![PostgreSQL host records](screenshots/03-postgres-hosts.png)

## Setup

### 1. Create the database and application user

```powershell
psql -U postgres -f sql/00_create_database.sql
```

### 2. Create the schema

```powershell
psql -U postgres -d cmdb -f sql/01_schema.sql
```

### 3. Load sample data

```powershell
psql -U postgres -d cmdb -f sql/02_sample_data.sql
```

### 4. Install Python dependencies

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 5. Set connection variables

Use the values in [`.env.example`](.env.example) or set them manually:

```powershell
$env:CMDB_DB_NAME="cmdb"
$env:CMDB_DB_USER="cmdb_app"
$env:CMDB_DB_PASSWORD="cmdb_app"
$env:CMDB_DB_HOST="127.0.0.1"
$env:CMDB_DB_PORT="5432"
```

## Python Application

The example application demonstrates the required database interaction for the midterm.

Available commands:

- `python -m app.cli list-hosts`
- `python -m app.cli show-users --host web-01`
- `python -m app.cli show-storage --host db-01`
- `python -m app.cli ingest --file sample_data/cmdb_snapshot.json`

### Example CLI Runs

**List hosts**

![CLI list hosts](screenshots/04-cli-list-hosts.png)

**Show users for web-01**

![CLI show users](screenshots/05-cli-show-users.png)

**Show storage for db-01**

![CLI show storage](screenshots/06-cli-show-storage.png)

**Ingest a collected snapshot**

![CLI ingest](screenshots/07-cli-ingest.png)

## Ansible Collection Workflow

The Ansible playbook at [ansible/playbooks/collect_cmdb.yml](ansible/playbooks/collect_cmdb.yml) gathers:

- hostname
- primary IPv4 address
- operating system and kernel version
- local user account data
- mounted filesystem and storage metrics

Run it with:

```powershell
ansible-playbook -i ansible/inventory.ini ansible/playbooks/collect_cmdb.yml
```

The output is normalized into the same JSON structure expected by the ingestion command.

## Notes

- The project is structured so the same collection workflow can be adapted for a MongoDB-based final submission later.
- `ansible-playbook` is typically run from Linux, macOS, or WSL rather than native Windows PowerShell.
