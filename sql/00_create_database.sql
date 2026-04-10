\connect postgres

DO
$$
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM pg_roles
        WHERE rolname = 'cmdb_app'
    ) THEN
        CREATE ROLE cmdb_app LOGIN PASSWORD 'cmdb_app';
    END IF;
END
$$;

SELECT 'CREATE DATABASE cmdb OWNER cmdb_app'
WHERE NOT EXISTS (
    SELECT 1
    FROM pg_database
    WHERE datname = 'cmdb'
)\gexec

GRANT ALL PRIVILEGES ON DATABASE cmdb TO cmdb_app;
