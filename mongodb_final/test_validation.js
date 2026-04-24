const cmdb = db.getSiblingDB("cmdb_final");

print("Collections:");
printjson(cmdb.getCollectionNames());
print("");

print("Document counts:");
print(`hosts: ${cmdb.hosts.countDocuments()}`);
print(`users: ${cmdb.users.countDocuments()}`);
print(`storage_volumes: ${cmdb.storage_volumes.countDocuments()}`);
print("");

print("Valid host insert test:");
try {
  cmdb.hosts.insertOne({
    host_id: "host-test-validator",
    hostname: "validator-demo",
    primary_ip: "172.18.255.250",
    operating_system: "Ubuntu 24.04",
    os_family: "Debian",
    kernel_version: "6.8.0-demo",
    virtualization_type: "other",
    virtualization_role: "guest",
    total_storage_gb: 10.5,
    last_seen: new Date(),
  });
  print("valid insert succeeded");
} catch (error) {
  print(`valid insert failed: ${error.message}`);
}
print("");

print("Invalid host insert test:");
try {
  cmdb.hosts.insertOne({
    host_id: "host-invalid-validator",
    primary_ip: "172.18.255.251",
    operating_system: "Ubuntu 24.04",
  });
  print("invalid insert unexpectedly succeeded");
} catch (error) {
  print(`invalid insert failed as expected: ${error.message}`);
}
print("");

cmdb.hosts.deleteOne({ host_id: "host-test-validator" });
cmdb.hosts.deleteOne({ host_id: "host-invalid-validator" });

print("Cleanup complete.");
