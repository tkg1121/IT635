const databaseName = "cmdb_final";
const cmdb = db.getSiblingDB(databaseName);

function createOrUpdateCollection(database, name, validator) {
  const existing = database.getCollectionInfos({ name: name });

  if (existing.length === 0) {
    database.createCollection(name, {
      validator: validator,
      validationLevel: "strict",
      validationAction: "error",
    });
    print(`Created collection: ${name}`);
    return;
  }

  const result = database.runCommand({
    collMod: name,
    validator: validator,
    validationLevel: "strict",
    validationAction: "error",
  });

  if (!result.ok) {
    throw new Error(`Failed to update validator for ${name}: ${tojson(result)}`);
  }

  print(`Updated collection: ${name}`);
}

function ensureIndexes(database) {
  database.hosts.createIndex({ host_id: 1 }, { unique: true, name: "host_id_unique" });
  database.hosts.createIndex({ hostname: 1 }, { unique: true, name: "hostname_unique" });
  database.hosts.createIndex({ primary_ip: 1 }, { name: "primary_ip_idx" });

  database.users.createIndex({ user_id: 1 }, { unique: true, name: "user_id_unique" });
  database.users.createIndex(
    { host_id: 1, username: 1 },
    { unique: true, name: "host_username_unique" }
  );

  database.storage_volumes.createIndex(
    { volume_id: 1 },
    { unique: true, name: "volume_id_unique" }
  );
  database.storage_volumes.createIndex(
    { host_id: 1, mount_point: 1 },
    { unique: true, name: "host_mount_unique" }
  );
}

function upsertDocuments(collection, keyField, documents) {
  documents.forEach((document) => {
    const filter = {};
    filter[keyField] = document[keyField];
    collection.replaceOne(filter, document, { upsert: true });
  });
}

const hostsValidator = {
  $jsonSchema: {
    bsonType: "object",
    required: [
      "host_id",
      "hostname",
      "primary_ip",
      "operating_system",
      "os_family",
      "total_storage_gb",
      "last_seen",
    ],
    properties: {
      host_id: {
        bsonType: "string",
        description: "Each host needs a stable identifier.",
      },
      hostname: {
        bsonType: "string",
        minLength: 1,
        description: "Hostname is required.",
      },
      primary_ip: {
        bsonType: "string",
        minLength: 1,
        description: "Primary IP address is required.",
      },
      operating_system: {
        bsonType: "string",
        minLength: 1,
      },
      os_family: {
        bsonType: "string",
        minLength: 1,
      },
      kernel_version: {
        bsonType: ["string", "null"],
      },
      virtualization_type: {
        enum: ["lxc", "kvm", "vm", "physical", "other", null],
      },
      virtualization_role: {
        enum: ["guest", "host", "baremetal", "unknown", null],
      },
      total_storage_gb: {
        bsonType: ["double", "int", "long", "decimal"],
        minimum: 0,
      },
      last_seen: {
        bsonType: "date",
      },
    },
  },
};

const usersValidator = {
  $jsonSchema: {
    bsonType: "object",
    required: [
      "user_id",
      "host_id",
      "username",
      "uid",
      "home_directory",
      "shell",
      "disabled",
      "is_system",
    ],
    properties: {
      user_id: {
        bsonType: "string",
      },
      host_id: {
        bsonType: "string",
      },
      username: {
        bsonType: "string",
        minLength: 1,
      },
      uid: {
        bsonType: ["int", "long", "double", "decimal"],
        minimum: 0,
      },
      home_directory: {
        bsonType: "string",
      },
      shell: {
        bsonType: "string",
      },
      disabled: {
        bsonType: "bool",
      },
      is_system: {
        bsonType: "bool",
      },
      collected_at: {
        bsonType: ["date", "null"],
      },
    },
  },
};

const storageValidator = {
  $jsonSchema: {
    bsonType: "object",
    required: [
      "volume_id",
      "host_id",
      "device_name",
      "mount_point",
      "filesystem_type",
      "total_gb",
      "used_gb",
      "available_gb",
      "usage_percent",
    ],
    properties: {
      volume_id: {
        bsonType: "string",
      },
      host_id: {
        bsonType: "string",
      },
      device_name: {
        bsonType: "string",
      },
      mount_point: {
        bsonType: "string",
      },
      filesystem_type: {
        bsonType: "string",
      },
      total_gb: {
        bsonType: ["double", "int", "long", "decimal"],
        minimum: 0,
      },
      used_gb: {
        bsonType: ["double", "int", "long", "decimal"],
        minimum: 0,
      },
      available_gb: {
        bsonType: ["double", "int", "long", "decimal"],
        minimum: 0,
      },
      usage_percent: {
        bsonType: ["double", "int", "long", "decimal"],
        minimum: 0,
        maximum: 100,
      },
      collected_at: {
        bsonType: ["date", "null"],
      },
    },
  },
};

const sampleHosts = [
  {
    host_id: "host-lxc-115",
    hostname: "cmdb-ubuntu-ct",
    primary_ip: "172.18.255.115",
    operating_system: "Ubuntu 22.04",
    os_family: "Debian",
    kernel_version: "6.8.12-9-pve",
    virtualization_type: "lxc",
    virtualization_role: "guest",
    total_storage_gb: 3.86,
    last_seen: new Date("2026-04-10T04:17:17.482Z"),
  },
  {
    host_id: "host-lxc-116",
    hostname: "cmdb-debian-ct",
    primary_ip: "172.18.255.116",
    operating_system: "Debian 12",
    os_family: "Debian",
    kernel_version: "6.8.12-9-pve",
    virtualization_type: "lxc",
    virtualization_role: "guest",
    total_storage_gb: 3.86,
    last_seen: new Date("2026-04-10T04:17:17.542Z"),
  },
  {
    host_id: "host-vm-117",
    hostname: "cmdb-rocky-vm",
    primary_ip: "172.18.255.117",
    operating_system: "Rocky 9.7",
    os_family: "Rocky",
    kernel_version: "5.14.0-611.34.1.el9_7.x86_64",
    virtualization_type: "kvm",
    virtualization_role: "guest",
    total_storage_gb: 9.87,
    last_seen: new Date("2026-04-10T04:17:17.549Z"),
  },
];

const sampleUsers = [
  {
    user_id: "user-115-root",
    host_id: "host-lxc-115",
    username: "root",
    uid: NumberInt(0),
    home_directory: "/root",
    shell: "/bin/bash",
    disabled: false,
    is_system: true,
    collected_at: new Date("2026-04-10T04:17:17.482Z"),
  },
  {
    user_id: "user-115-deploy",
    host_id: "host-lxc-115",
    username: "deploy",
    uid: NumberInt(1000),
    home_directory: "/home/deploy",
    shell: "/bin/bash",
    disabled: false,
    is_system: false,
    collected_at: new Date("2026-04-10T04:17:17.482Z"),
  },
  {
    user_id: "user-115-opsuser",
    host_id: "host-lxc-115",
    username: "opsuser",
    uid: NumberInt(1002),
    home_directory: "/home/opsuser",
    shell: "/bin/bash",
    disabled: false,
    is_system: false,
    collected_at: new Date("2026-04-10T04:17:17.482Z"),
  },
  {
    user_id: "user-116-root",
    host_id: "host-lxc-116",
    username: "root",
    uid: NumberInt(0),
    home_directory: "/root",
    shell: "/bin/bash",
    disabled: false,
    is_system: true,
    collected_at: new Date("2026-04-10T04:17:17.542Z"),
  },
  {
    user_id: "user-116-messagebus",
    host_id: "host-lxc-116",
    username: "messagebus",
    uid: NumberInt(102),
    home_directory: "/nonexistent",
    shell: "/usr/sbin/nologin",
    disabled: true,
    is_system: true,
    collected_at: new Date("2026-04-10T04:17:17.542Z"),
  },
  {
    user_id: "user-117-root",
    host_id: "host-vm-117",
    username: "root",
    uid: NumberInt(0),
    home_directory: "/root",
    shell: "/bin/bash",
    disabled: false,
    is_system: true,
    collected_at: new Date("2026-04-10T04:17:17.549Z"),
  },
  {
    user_id: "user-117-ncae-lab2026",
    host_id: "host-vm-117",
    username: "ncae-lab2026",
    uid: NumberInt(1000),
    home_directory: "/home/ncae-lab2026",
    shell: "/bin/bash",
    disabled: false,
    is_system: false,
    collected_at: new Date("2026-04-10T04:17:17.549Z"),
  },
  {
    user_id: "user-117-ansibleadmin",
    host_id: "host-vm-117",
    username: "ansibleadmin",
    uid: NumberInt(1001),
    home_directory: "/home/ansibleadmin",
    shell: "/bin/bash",
    disabled: false,
    is_system: false,
    collected_at: new Date("2026-04-10T04:17:17.549Z"),
  },
];

const sampleVolumes = [
  {
    volume_id: "vol-115-root",
    host_id: "host-lxc-115",
    device_name: "/dev/mapper/pve-vm--115--disk--0",
    mount_point: "/",
    filesystem_type: "ext4",
    total_gb: 3.86,
    used_gb: 0.8,
    available_gb: 3.06,
    usage_percent: 20.63,
    collected_at: new Date("2026-04-10T04:17:17.482Z"),
  },
  {
    volume_id: "vol-116-root",
    host_id: "host-lxc-116",
    device_name: "/dev/mapper/pve-vm--116--disk--0",
    mount_point: "/",
    filesystem_type: "ext4",
    total_gb: 3.86,
    used_gb: 0.74,
    available_gb: 3.11,
    usage_percent: 19.3,
    collected_at: new Date("2026-04-10T04:17:17.542Z"),
  },
  {
    volume_id: "vol-117-root",
    host_id: "host-vm-117",
    device_name: "/dev/sda4",
    mount_point: "/",
    filesystem_type: "xfs",
    total_gb: 8.86,
    used_gb: 1.21,
    available_gb: 7.65,
    usage_percent: 13.66,
    collected_at: new Date("2026-04-10T04:17:17.549Z"),
  },
  {
    volume_id: "vol-117-boot",
    host_id: "host-vm-117",
    device_name: "/dev/sda3",
    mount_point: "/boot",
    filesystem_type: "xfs",
    total_gb: 0.91,
    used_gb: 0.49,
    available_gb: 0.42,
    usage_percent: 53.76,
    collected_at: new Date("2026-04-10T04:17:17.549Z"),
  },
  {
    volume_id: "vol-117-efi",
    host_id: "host-vm-117",
    device_name: "/dev/sda2",
    mount_point: "/boot/efi",
    filesystem_type: "vfat",
    total_gb: 0.1,
    used_gb: 0.01,
    available_gb: 0.09,
    usage_percent: 10.32,
    collected_at: new Date("2026-04-10T04:17:17.549Z"),
  },
];

createOrUpdateCollection(cmdb, "hosts", hostsValidator);
createOrUpdateCollection(cmdb, "users", usersValidator);
createOrUpdateCollection(cmdb, "storage_volumes", storageValidator);

ensureIndexes(cmdb);

upsertDocuments(cmdb.hosts, "host_id", sampleHosts);
upsertDocuments(cmdb.users, "user_id", sampleUsers);
upsertDocuments(cmdb.storage_volumes, "volume_id", sampleVolumes);

print("");
print(`Database ready: ${databaseName}`);
print(`hosts: ${cmdb.hosts.countDocuments()}`);
print(`users: ${cmdb.users.countDocuments()}`);
print(`storage_volumes: ${cmdb.storage_volumes.countDocuments()}`);
print("");
print("Example query:");
print('db.getSiblingDB("cmdb_final").hosts.find({}, { _id: 0, hostname: 1, primary_ip: 1, operating_system: 1 })');
