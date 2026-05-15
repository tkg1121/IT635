# IT 635 - Live CMDB Project

This repository contains a live Configuration Management Database (CMDB) project built for IT 635. The original project uses Ansible to collect configuration data from real Proxmox guests, and the `final` branch adapts that CMDB design to MongoDB for the final deliverable.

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

- MongoDB for the final CMDB database
- Ansible for fact gathering in the original live lab
- `mongosh` scripts for MongoDB setup and validation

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

## Running the Final Deliverable

### 1. Run the MongoDB setup script

```bash
mongosh mongodb_final/setup_cmdb_mongodb.js
```

### 2. Or run it from inside `mongosh`

```javascript
load("mongodb_final/setup_cmdb_mongodb.js")
```

### 3. Test the schema validation

```bash
mongosh mongodb_final/test_validation.js
```

### 4. Query the new database

```javascript
db.getSiblingDB("cmdb_final").hosts.find(
  {},
  { _id: 0, hostname: 1, primary_ip: 1, operating_system: 1, virtualization_type: 1 }
)
```

## Useful MongoDB Commands

- show the collections in the final database:

```javascript
db.getSiblingDB("cmdb_final").getCollectionNames()
```

- list the host documents:

```javascript
db.getSiblingDB("cmdb_final").hosts.find({}, { _id: 0, hostname: 1, primary_ip: 1, operating_system: 1 })
```

- show users for one host:

```javascript
db.getSiblingDB("cmdb_final").users.find({ host_id: "host-vm-117" }, { _id: 0, username: 1, shell: 1, disabled: 1 })
```

- show storage volumes for one host:

```javascript
db.getSiblingDB("cmdb_final").storage_volumes.find({ host_id: "host-vm-117" }, { _id: 0, mount_point: 1, total_gb: 1, used_gb: 1, usage_percent: 1 })
```

## Notes

- The MongoDB final setup script is in [mongodb_final/setup_cmdb_mongodb.js](mongodb_final/setup_cmdb_mongodb.js).
- The validator test script is in [mongodb_final/test_validation.js](mongodb_final/test_validation.js).
