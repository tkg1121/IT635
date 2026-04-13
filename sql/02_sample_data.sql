BEGIN;

TRUNCATE TABLE storage_volumes, users, hosts RESTART IDENTITY CASCADE;

INSERT INTO hosts (
    host_id,
    hostname,
    primary_ip,
    operating_system,
    os_family,
    kernel_version,
    virtualization_type,
    virtualization_role,
    total_storage_gb,
    last_seen,
    created_at,
    updated_at
) VALUES
    (1, 'web-01', '192.168.56.21', 'Ubuntu 22.04.4 LTS', 'Debian', '6.8.0-40-generic', 'lxc', 'guest', 120.00, '2026-04-09 22:05:00+00', NOW(), NOW()),
    (2, 'db-01', '192.168.56.22', 'Rocky Linux 9.4', 'RedHat', '5.14.0-427.13.1.el9_4.x86_64', 'kvm', 'guest', 400.00, '2026-04-09 22:05:00+00', NOW(), NOW()),
    (3, 'backup-01', '192.168.56.23', 'Debian 12', 'Debian', '6.1.0-18-amd64', 'lxc', 'guest', 1024.00, '2026-04-09 22:05:00+00', NOW(), NOW());

INSERT INTO users (
    user_id,
    host_id,
    username,
    uid,
    home_directory,
    shell,
    disabled,
    is_system,
    collected_at
) VALUES
    (1, 1, 'root', 0, '/root', '/bin/bash', FALSE, TRUE, '2026-04-09 22:05:00+00'),
    (2, 1, 'ansible', 1001, '/home/ansible', '/bin/bash', FALSE, FALSE, '2026-04-09 22:05:00+00'),
    (3, 1, 'deploy', 1002, '/home/deploy', '/bin/bash', FALSE, FALSE, '2026-04-09 22:05:00+00'),
    (4, 2, 'root', 0, '/root', '/bin/bash', FALSE, TRUE, '2026-04-09 22:05:00+00'),
    (5, 2, 'postgres', 26, '/var/lib/pgsql', '/bin/bash', FALSE, TRUE, '2026-04-09 22:05:00+00'),
    (6, 2, 'dbadmin', 1100, '/home/dbadmin', '/bin/bash', FALSE, FALSE, '2026-04-09 22:05:00+00'),
    (7, 3, 'root', 0, '/root', '/bin/bash', FALSE, TRUE, '2026-04-09 22:05:00+00'),
    (8, 3, 'backupsvc', 1200, '/srv/backupsvc', '/usr/sbin/nologin', TRUE, FALSE, '2026-04-09 22:05:00+00'),
    (9, 3, 'operator', 1201, '/home/operator', '/bin/bash', FALSE, FALSE, '2026-04-09 22:05:00+00');

INSERT INTO storage_volumes (
    volume_id,
    host_id,
    device_name,
    mount_point,
    filesystem_type,
    total_gb,
    used_gb,
    available_gb,
    usage_percent,
    collected_at
) VALUES
    (1, 1, '/dev/sda1', '/', 'ext4', 80.00, 28.00, 52.00, 35.00, '2026-04-09 22:05:00+00'),
    (2, 1, '/dev/sdb1', '/var/www', 'xfs', 40.00, 14.00, 26.00, 35.00, '2026-04-09 22:05:00+00'),
    (3, 2, '/dev/sda1', '/', 'xfs', 100.00, 42.00, 58.00, 42.00, '2026-04-09 22:05:00+00'),
    (4, 2, '/dev/sdb1', '/var/lib/postgresql', 'xfs', 300.00, 185.00, 115.00, 61.67, '2026-04-09 22:05:00+00'),
    (5, 3, '/dev/sda1', '/', 'ext4', 64.00, 17.00, 47.00, 26.56, '2026-04-09 22:05:00+00'),
    (6, 3, '/dev/sdb1', '/backup', 'ext4', 960.00, 310.00, 650.00, 32.29, '2026-04-09 22:05:00+00');

SELECT setval('host_id_seq', COALESCE((SELECT MAX(host_id) FROM hosts), 1), TRUE);
SELECT setval('user_id_seq', COALESCE((SELECT MAX(user_id) FROM users), 1), TRUE);
SELECT setval('storage_volume_id_seq', COALESCE((SELECT MAX(volume_id) FROM storage_volumes), 1), TRUE);

COMMIT;
