BEGIN;

CREATE SEQUENCE IF NOT EXISTS host_id_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE IF NOT EXISTS user_id_seq START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE IF NOT EXISTS storage_volume_id_seq START WITH 1 INCREMENT BY 1;

CREATE TABLE IF NOT EXISTS hosts (
    host_id INTEGER PRIMARY KEY DEFAULT nextval('host_id_seq'),
    hostname TEXT NOT NULL UNIQUE,
    primary_ip INET NOT NULL,
    operating_system TEXT NOT NULL,
    os_family TEXT NOT NULL,
    kernel_version TEXT,
    virtualization_type TEXT,
    virtualization_role TEXT,
    total_storage_gb NUMERIC(10, 2) NOT NULL DEFAULT 0 CHECK (total_storage_gb >= 0),
    last_seen TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

ALTER SEQUENCE host_id_seq OWNED BY hosts.host_id;

CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY DEFAULT nextval('user_id_seq'),
    host_id INTEGER NOT NULL REFERENCES hosts(host_id) ON DELETE CASCADE,
    username TEXT NOT NULL,
    uid INTEGER NOT NULL CHECK (uid >= 0),
    home_directory TEXT NOT NULL,
    shell TEXT NOT NULL,
    disabled BOOLEAN NOT NULL DEFAULT FALSE,
    is_system BOOLEAN NOT NULL DEFAULT FALSE,
    collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (host_id, username)
);

ALTER SEQUENCE user_id_seq OWNED BY users.user_id;

CREATE TABLE IF NOT EXISTS storage_volumes (
    volume_id INTEGER PRIMARY KEY DEFAULT nextval('storage_volume_id_seq'),
    host_id INTEGER NOT NULL REFERENCES hosts(host_id) ON DELETE CASCADE,
    device_name TEXT,
    mount_point TEXT NOT NULL,
    filesystem_type TEXT,
    total_gb NUMERIC(10, 2) NOT NULL DEFAULT 0 CHECK (total_gb >= 0),
    used_gb NUMERIC(10, 2) NOT NULL DEFAULT 0 CHECK (used_gb >= 0),
    available_gb NUMERIC(10, 2) NOT NULL DEFAULT 0 CHECK (available_gb >= 0),
    usage_percent NUMERIC(5, 2) NOT NULL DEFAULT 0 CHECK (usage_percent >= 0 AND usage_percent <= 100),
    collected_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    UNIQUE (host_id, mount_point)
);

ALTER SEQUENCE storage_volume_id_seq OWNED BY storage_volumes.volume_id;

CREATE INDEX IF NOT EXISTS idx_users_host_id ON users(host_id);
CREATE INDEX IF NOT EXISTS idx_storage_volumes_host_id ON storage_volumes(host_id);

GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE hosts TO cmdb_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE users TO cmdb_app;
GRANT SELECT, INSERT, UPDATE, DELETE ON TABLE storage_volumes TO cmdb_app;

GRANT USAGE, SELECT ON SEQUENCE host_id_seq TO cmdb_app;
GRANT USAGE, SELECT ON SEQUENCE user_id_seq TO cmdb_app;
GRANT USAGE, SELECT ON SEQUENCE storage_volume_id_seq TO cmdb_app;

COMMIT;
