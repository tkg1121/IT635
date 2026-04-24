# MongoDB Final Deliverable

This folder contains the MongoDB version of the CMDB project for the IT 635 final.

## Collections

- `hosts`
- `users`
- `storage_volumes`

The setup script applies schema validation to all three collections, with the main validator emphasis on `hosts`.

## Run the Setup Script

From `mongosh`, run:

```bash
mongosh mongodb_final/setup_cmdb_mongodb.js
```

Or from inside the shell:

```javascript
load("mongodb_final/setup_cmdb_mongodb.js")
```

The script creates the `cmdb_final` database, applies validation rules, creates indexes, and inserts a small set of sample documents based on the live CMDB lab.

It was also tested against the live MongoDB instance running in the Proxmox lab controller container.

## Optional Validation Test

To confirm the validator is active, run:

```bash
mongosh mongodb_final/test_validation.js
```

That script attempts one valid insert and one invalid insert, then cleans up the test records.

## Live Verification Files

- `live_setup_output.txt`
- `live_validation_output.txt`

These files contain the saved output from running the setup script and validator test against the live lab environment.

## What the Script Creates

- a `hosts` collection for machine-level configuration data
- a `users` collection for local accounts associated with each host
- a `storage_volumes` collection for disk and partition usage
- unique indexes for host, user, and volume identifiers
- sample documents that make the database easy to demo immediately

## Sample Query

```javascript
db.getSiblingDB("cmdb_final").hosts.find(
  {},
  { _id: 0, hostname: 1, primary_ip: 1, operating_system: 1, virtualization_type: 1 }
)
```
