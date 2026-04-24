# IT 635 - Live CMDB Project

This repository contains a live Configuration Management Database (CMDB) project built for IT 635. The project uses Ansible to collect configuration data from real Proxmox guests, stores the results in PostgreSQL, and presents the collected information through a Python web dashboard.

## Final Branch Note

The MongoDB final deliverable for this project is in [mongodb_final/setup_cmdb_mongodb.js](mongodb_final/setup_cmdb_mongodb.js). It creates a MongoDB CMDB with `hosts`, `users`, and `storage_volumes` collections, applies schema validation, builds indexes, and loads sample data for a quick demo.

## Live Lab Deployment

This project was deployed in a real Proxmox environment on `172.18.0.100`.

Lab components used for the live demo:

- controller / database / web app: LXC `111` (`it635-db`)
- managed container: LXC `115` (`cmdb-ubuntu-ct`)
- managed container: LXC `116` (`cmdb-debian-ct`)
- managed virtual machine: VM `117` (`cmdb-rocky-vm`)

The controller runs:

- PostgreSQL for CMDB storage
- Ansible for fact gathering
- Python CLI ingestion commands
- Flask + Gunicorn for the web dashboard

## Project Files

- database creation: [sql/00_create_database.sql](sql/00_create_database.sql)
- schema definition: [sql/01_schema.sql](sql/01_schema.sql)
- sample seed data: [sql/02_sample_data.sql](sql/02_sample_data.sql)
- live collection playbook: [ansible/playbooks/collect_cmdb.yml](ansible/playbooks/collect_cmdb.yml)
- live inventory: [ansible/inventory.ini](ansible/inventory.ini)
- query CLI: [app/cli.py](app/cli.py)
- ingestion logic: [app/ingest.py](app/ingest.py)
- live collection runner: [app/collection.py](app/collection.py)
- dashboard application: [app/web.py](app/web.py)
- query helpers: [app/queries.py](app/queries.py)
- example environment file: [.env.example](.env.example)
- systemd unit used for deployment: [deploy/it635-cmdb.service](deploy/it635-cmdb.service)
- live snapshot example from the deployed lab: [sample_data/cmdb_snapshot_live.json](sample_data/cmdb_snapshot_live.json)

## Database Design

The CMDB stores data in three related tables:

- `hosts`
- `users`
- `storage_volumes`

The schema uses primary keys, foreign keys, and sequences. Host records also store virtualization metadata so the dashboard can distinguish Proxmox containers from virtual machines.

## Live Screenshots

The screenshots below were captured from the actual Proxmox deployment and the live dashboard after collecting data from the managed guests.

### Proxmox Guest Summary

![Proxmox container summary](screenshots/01-proxmox-container-summary.png)

This Proxmox summary view shows the live controller container `111` (`it635-db`) running on the host `CyberRange`. This container is the system that stores the CMDB database and hosts the web application.

### Proxmox noVNC Console for the Controller Container

![Proxmox container console](screenshots/02-proxmox-container-console.png)

This browser-based noVNC console connects directly to the controller container. It was used to run live PostgreSQL commands and verify the deployed CMDB environment from inside Proxmox.

### Proxmox noVNC Console for the Managed VM

![Proxmox VM console](screenshots/03-proxmox-vm-console.png)

This screenshot shows the managed Rocky Linux virtual machine `117` (`cmdb-rocky-vm`) in the Proxmox console. It is one of the real guests targeted by the Ansible inventory during live collection.

### Live Dashboard

![Live dashboard](screenshots/04-web-dashboard.png)

The dashboard summarizes the current CMDB contents after a live collection run, including the number of managed hosts, collected users, tracked storage volumes, and the current mix of containers and virtual machines.

### Host Inventory View

![Web hosts view](screenshots/05-web-hosts.png)

This inventory page lists each managed guest that was collected from the live lab, along with its IP address, operating system, virtualization type, storage total, and last-seen timestamp.

### Host Detail View

![Web host detail](screenshots/06-web-host-detail.png)

The host detail page shows the full record for a single managed system, including system facts, local user accounts, and storage volume usage pulled from PostgreSQL.

### PostgreSQL Commands in Proxmox noVNC

![PostgreSQL tables in browser console](screenshots/07-postgres-tables-terminal.png)

This browser-console screenshot shows the live `\dt` command being executed inside the controller container to confirm that the CMDB tables exist in PostgreSQL.

![PostgreSQL describe hosts in browser console](screenshots/08-postgres-describe-hosts-terminal.png)

This capture shows the `\d hosts` output, which documents the `hosts` table structure, including keys, defaults, and relationships used by the CMDB schema.

![PostgreSQL select hosts in browser console](screenshots/09-postgres-select-hosts-terminal.png)

This query displays the live host records collected from the Proxmox lab, including the managed containers and virtual machine stored in the database.

### PostgreSQL Commands as Rendered Terminal Captures

![Rendered PostgreSQL tables terminal](screenshots/10-postgres-tables-rendered-terminal.png)

This is a cleaner rendered version of the same `\dt` command shown above for readability in the repository.

![Rendered PostgreSQL describe hosts terminal](screenshots/11-postgres-describe-hosts-rendered-terminal.png)

This rendered screenshot presents the `hosts` table definition in a clearer terminal format while preserving the exact PostgreSQL output.

![Rendered PostgreSQL select hosts terminal](screenshots/12-postgres-select-hosts-rendered-terminal.png)

This rendered screenshot shows the same live host query result in a more presentation-friendly format for documentation purposes.

## Running the Project

### 1. Create the database

```bash
psql -U postgres -f sql/00_create_database.sql
psql -U postgres -d cmdb -f sql/01_schema.sql
```

### 2. Install controller dependencies

```bash
sudo apt-get update
sudo apt-get install -y ansible python3-pip python3-venv
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
```

### 3. Set environment variables

```bash
export CMDB_DB_NAME=cmdb
export CMDB_DB_USER=cmdb_app
export CMDB_DB_PASSWORD=cmdb_app
export CMDB_DB_HOST=127.0.0.1
export CMDB_DB_PORT=5432
export CMDB_ANSIBLE_PRIVATE_KEY=/root/.ssh/cmdb_ansible
```

### 4. Run a live collection

```bash
python -m app.cli collect-live
```

### 5. Start the web dashboard

```bash
gunicorn --workers 2 --bind 0.0.0.0:8080 app.web:app
```

The live deployment used the service file at [deploy/it635-cmdb.service](deploy/it635-cmdb.service).

## Useful Commands

- list collected hosts:

```bash
python -m app.cli list-hosts
```

- show users for a host:

```bash
python -m app.cli show-users --host cmdb-rocky-vm
```

- show storage volumes for a host:

```bash
python -m app.cli show-storage --host cmdb-rocky-vm
```

- ingest a saved snapshot:

```bash
python -m app.cli ingest --file sample_data/cmdb_snapshot_live.json
```

## Notes

- The inventory in [ansible/inventory.ini](ansible/inventory.ini) reflects the live Proxmox lab used for the demo.
- The web dashboard is intended to be run on the same controller host that stores the PostgreSQL database and the Ansible private key.
