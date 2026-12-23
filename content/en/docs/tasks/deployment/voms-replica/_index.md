---
title: "Add a second VOMS-AA site to an existing VO"
linkTitle: "VOMS-AA replication"
weight: 121
description: >
  Replicate membership data, configure another attribute authority and
  test client failover before publishing the new endpoint.
---

Keep your existing IAM and VOMS-AA running. At the second site install
[VOMS-AA and VOMS-enabled NGINX](../voms/) for the **same VO**, backed
by a local read-only database. Clients can obtain a VOMS attribute
certificate from either site. IAM remains the only writer. Login and
token issuance still depend on the original IAM service.

## 1. Plan the deployment

Replace these example names and addresses throughout the guide.

| Site | Host | Purpose |
| --- | --- | --- |
| A | `voms-a.example.org` | Existing endpoint for `example.vo` |
| A | `iam-db.example.org` | Existing writable IAM database |
| A | `relay.example.org` (192.0.2.10) | New MySQL replica that filters updates locally |
| B | `db-b.example.org` (192.0.2.20) | New MySQL replica that reads from the relay |
| B | `voms-b.example.org` (192.0.2.21) | New AA and NGINX endpoint |

The relay keeps changes to unrelated IAM tables off the inter-site link.
Filtering at site B alone would send those changes across the link first.
You do not need another AA on the relay.

- Allow the relay to connect to the IAM database, the site B database
  to the relay over a protected link, and the new AA to the site B
  database on TCP 3306. Keep MySQL private.
- Obtain a host certificate and key for the new endpoint. Restrict
  HTTPS access to test clients until step 6.
- Agree with the VO on a maximum delay for membership removals.
  A disconnected replica can continue to issue outdated attributes.

If your DBA already provides a filtered read-only copy at site B,
confirm the tables and freshness requirements and continue at step 4.

## 2. Prepare MySQL

This example uses MySQL 8.4, InnoDB, an IAM schema named `iam`, binary
log file positions and two fresh, dedicated MySQL servers. On the IAM
database check for a unique nonzero server ID, binary logging enabled
and row-based logging.

```sql
SELECT @@server_id, @@log_bin, @@binlog_format;
```

Review the [example table filters][filters] against your deployed IAM
release. Each selected table includes **all columns**. Confirm that
both sites may process this data. Save the approved lines in the form
`replicate-do-table=iam.TABLE` in a file called `voms-tables.cnf`.

On the relay, add these settings to the MySQL configuration and append
the reviewed filter lines under the same `[mysqld]` section.

```ini
[mysqld]
server-id=102
log-bin=mysql-bin
log-replica-updates=ON
read-only=ON
```

On the site B database use a different ID.

```ini
[mysqld]
server-id=103
read-only=ON
```

Restart the two new servers. Configure [MySQL TLS][tls] on all three
servers with certificates valid for their DNS names. Install the CA
on each connecting host. Create separate accounts on the two sources,
substituting unique secrets.

```sql
-- On iam-db.example.org
CREATE USER 'to_relay'@'192.0.2.10' IDENTIFIED BY '<secret-A>' REQUIRE SSL;
GRANT REPLICATION SLAVE ON *.* TO 'to_relay'@'192.0.2.10';

-- On relay.example.org
CREATE USER 'to_b'@'192.0.2.20' IDENTIFIED BY '<secret-B>' REQUIRE SSL;
GRANT REPLICATION SLAVE ON *.* TO 'to_b'@'192.0.2.20';
```

## 3. Seed both replicas and start replication

Take **one** consistent snapshot. Avoid schema changes during the dump
and retain the binary logs until both replicas catch up. Run this Bash
script on the relay with a configured MySQL login path for the IAM
database and the filter file from step 2.

```bash
set -e
umask 077
mapfile -t tables < <(sed -n 's/^replicate-do-table=iam\.\([a-zA-Z0-9_]*\)$/\1/p' voms-tables.cnf)
((${#tables[@]} > 0)) || exit 1
mysqldump --login-path=iam-source --ssl-mode=VERIFY_IDENTITY --ssl-ca=/etc/mysql/ca.pem \
  --single-transaction --source-data=2 --set-gtid-purged=OFF \
  --no-tablespaces --skip-triggers iam "${tables[@]}" > voms.sql
grep '^-- CHANGE REPLICATION SOURCE TO' voms.sql
```

Check the dump succeeded and includes every approved table. Record the
**IAM file and position** printed by the last command. Transfer the same
dump securely to site B. On each new server create an empty `iam` schema
with the source character set and collation. Import as a local DBA with
permission to write while `read_only` is enabled.

```bash
mysql iam < voms.sql
```

On the relay, **after import and before starting replication**, run:

```sql
SHOW BINARY LOG STATUS;
```

Record the **relay file and position**. Site B already has the snapshot,
so it must start reading immediately after the import.

Run the template below once per row. Substitute the host, user, secret,
log file and numeric position. The example coordinates are placeholders.

| Run on | Source host | Account | Coordinates |
| --- | --- | --- | --- |
| Relay | `iam-db.example.org` | `to_relay` | IAM coordinates from the dump |
| Site B database | `relay.example.org` | `to_b` | Relay coordinates after import |

```sql
CHANGE REPLICATION SOURCE TO
  SOURCE_HOST='iam-db.example.org',
  SOURCE_USER='to_relay', SOURCE_PASSWORD='<secret-A>',
  SOURCE_LOG_FILE='mysql-bin.000042', SOURCE_LOG_POS=12345,
  SOURCE_AUTO_POSITION=0,
  SOURCE_SSL=1, SOURCE_SSL_CA='/etc/mysql/ca.pem',
  SOURCE_SSL_VERIFY_SERVER_CERT=1;
START REPLICA;
SHOW REPLICA STATUS\G
```

On both replicas check that `Source_Host` matches the table,
`Replica_IO_Running` and `Replica_SQL_Running` are both `Yes`, and
`Last_IO_Error` and `Last_SQL_Error` are empty. Verify the relay's
`Replicate_Do_Table` list. Run `SET PERSIST super_read_only=ON;` on
the relay. Remove the temporary dumps after verification.

## 4. Configure the new VOMS-AA

On the dedicated site B database, provision a local read-only account
and protect the replica against accidental writes.

```sql
CREATE USER 'voms_aa'@'192.0.2.21' IDENTIFIED BY '<AA-secret>' REQUIRE SSL;
GRANT SELECT ON iam.* TO 'voms_aa'@'192.0.2.21';
SET PERSIST super_read_only=ON;
```

Install the same VOMS-AA version as at site A. Start from its
[application configuration](../voms/#voms-aa-configuration). Keep the
VO name, role and optional group labels, attribute lifetime and FQAN
encoding identical. Merge these settings into the YAML and supply
`VOMS_DB_PASSWORD` through the site's secret store.

```yaml
spring:
  flyway:
    enabled: false
  datasource:
    url: jdbc:mysql://db-b.example.org:3306/iam?sslMode=VERIFY_IDENTITY
    username: voms_aa
    password: ${VOMS_DB_PASSWORD}
voms:
  aa:
    vo-name: example.vo
    host: voms-b.example.org
```

Add the database CA to the JVM trust store. Install the new certificate
and key at the configured `voms.tls` paths. Keep the site A private key
at site A. Keep Grid trust anchors and revocation lists current.

Configure [VOMS-enabled NGINX](../voms/#nginx-voms-module-configuration)
with the new hostname and certificate. Forward requests to the local AA
and keep its backend port private. Start both services and check their
logs for database, certificate or VO configuration errors.

## 5. Test from a single client

Keep the existing trust configuration. Add
`/etc/grid-security/vomsdir/example.vo/voms-b.example.org.lsc` using
the new AA signing certificate's subject and issuer DNs, one per line,
as shown in the [LSC instructions](../voms/#nginx-voms-module-configuration).

Create a private `vomses` file with distinct test aliases. Replace the
example DNs with the actual certificate subjects.

```text
"site-a" "voms-a.example.org" "443" "/C=IT/O=Example/CN=voms-a.example.org" "example.vo"
"site-b" "voms-b.example.org" "443" "/C=IT/O=Example/CN=voms-b.example.org" "example.vo"
```

Use a dedicated test identity linked to an IAM account in the VO.

```bash
testdir=$(mktemp -d)
for site in site-a site-b; do
  voms-proxy-init --vomses ./vomses -voms "$site" -out "$testdir/$site" &&
    voms-proxy-info -file "$testdir/$site" -all
done
```

Check the contacted hosts. Compare the VO and fully qualified attribute
names (FQANs). Validate the site B proxy at a test resource that trusts
the new signer.

In IAM, add the test account to a temporary group that appears in the
default proxy. Request **fresh proxies** from both sites and verify the
group appears. Remove the membership and repeat. Both sites must stop
issuing the group within the agreed delay. Existing proxies may remain
valid until expiry. Delete the test proxies after the checks.

## 6. Publish and operate the endpoint

1. Distribute the new LSC file to clients and relying services alongside
   the existing one. Keep both signers trusted.
2. In the test file, change both aliases to `example.vo`. Make site A
   unreachable **only from the test client**. Run
   `voms-proxy-init --vomses ./vomses -voms example.vo` and confirm that
   site B issues the attributes. Restore client connectivity.
3. Open HTTPS access to site B and distribute both entries under the
   shared VO name through the normal VO configuration channel.

Monitor both replication links and periodically request a fresh proxy.
Site B can be caught up with a stalled relay. If freshness cannot be
confirmed within the agreed limit, disable issuance at site B and
withdraw its client entry. Keep site A running. Repeat the membership
and removal checks before restoring site B.

Before upgrading IAM, review the table filters and test migrations on a
copy. Adding a table to a filter does not backfill existing rows.

## Further reading

- [MySQL snapshot and replication coordinates][dump]
- [VOMS-AA replication lab][lab], based on the geographic replication
  work presented by D. Marcato et al. at EGI 2024 in Lecce.

[filters]: https://github.com/darcato/iam/blob/73c807e8746853f61bd9809cc0e4208a0ceb1f1b/compose/voms-replica/assets/mysql-conf/replica.cnf
[tls]: https://dev.mysql.com/doc/refman/8.4/en/replication-encrypted-connections.html
[dump]: https://dev.mysql.com/doc/refman/8.4/en/mysqldump.html
[lab]: https://github.com/indigo-iam/iam/tree/main/compose/voms-replica
