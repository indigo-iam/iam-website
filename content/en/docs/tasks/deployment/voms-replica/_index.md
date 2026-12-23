---
title: "Geographic replication of VOMS-AA"
linkTitle: "VOMS-AA replication"
weight: 121
description: >
  Run three VOMS attribute authorities across two simulated sites and
  verify that each one returns the same VO membership.
---

A VO can keep issuing VOMS attribute certificates when one site is
unavailable. Each site runs a [VOMS attribute authority](../voms/) (VOMS-AA)
that reads a local copy of the membership data. A VOMS client can contact
another configured endpoint and include the returned attributes in a new
X.509 proxy.

IAM remains the only writer. Replicating VOMS-AA does not provide failover
for IAM login, token issuance or membership updates.

## How membership changes reach the remote site

The [Docker Compose example][example] models two sites on one host. It
starts with a dump of the IAM database, so you can test VOMS-AA without
running the IAM application. Each NGINX endpoint terminates TLS and forwards
requests to its own VOMS-AA instance.

| Site | Client alias | VOMS-AA service | Local database |
| --- | --- | --- | --- |
| 1 (CERN) | `voms-primary` | `vomsaa-primary` | `db-primary` |
| 1 (CERN) | `voms-replica` | `vomsaa-replica` | `db-replica` |
| 2 (CNAF) | `voms-remote` | `vomsaa-remote` | `db-remote` |

1. At site 1, `db-replica` reads the binary log of `db-primary`. Its
   [table filters][filters] select the changes to apply locally, including
   changes to certificate associations, groups and memberships.
2. At site 2, `db-remote` reads the binary log of **`db-replica`** over the
   `site-to-site-tunnel` network. This keeps changes to excluded IAM tables
   off the inter-site link. Filtering only at site 2 would send those
   changes across the link before discarding them.

The site LANs carry local service traffic. Clients reach NGINX over the
`wan` network. The Compose network names model the topology. A real
deployment needs a protected inter-site connection and trusted certificates.
The selected tables still contain personal data.

## Start the example

Use Git and Docker Compose on an isolated test host. The example publishes
the primary MySQL port (3306) and uses test credentials.

The following commands select the [updated example][pr] with MySQL 9.7
and VOMS-AA v1.16.0. The `trust` service generates a separate test CA and
certificates for MySQL replication. The table filters include
`iam.iam_account_login_lockout`. Keep the database dump and filters in
sync with the VOMS-AA version when upgrading.

```bash
git clone https://github.com/indigo-iam/iam.git iam-voms-lab
cd iam-voms-lab
git fetch origin pull/1471/head
git switch --detach 73c807e8746853f61bd9809cc0e4208a0ceb1f1b
git -c url.https://github.com/.insteadOf=git@github.com: submodule update --init compose/voms-replica/voms-testsuite
cd compose/voms-replica
docker compose build --no-cache trust
docker compose up -d
docker compose ps -a
```

Wait for `trust` to exit with code 0 and for all three databases and
VOMS-AA services to finish starting. If initialization fails, inspect
`docker compose logs trust db-primary db-replica db-remote`.

## Verify each endpoint

The test identity `/C=IT/O=IGI/CN=test0` belongs to the `indigo-dc` VO.
Use the individual [vomses aliases][aliases] first. A successful request
by VO name alone could hide a failed replica.

```bash
for endpoint in voms-primary voms-replica voms-remote; do
  docker compose exec client voms-proxy-init -voms "$endpoint" -cert /certs/test0.p12 &&
    docker compose exec client voms-proxy-info -all
done
```

Enter the test passphrase `pass` at each prompt. Check the contacted host
and look for these values in each new proxy.

```text
VO        : indigo-dc
attribute : /indigo-dc/Role=NULL/Capability=NULL
```

## Test client failover

Stop both site 1 front ends while leaving the databases running. Request
a proxy by VO name so the client can try the configured endpoints.

```bash
docker compose stop ngx-primary ngx-replica
docker compose exec client voms-proxy-init -voms indigo-dc -cert /certs/test0.p12
docker compose start ngx-primary ngx-replica
```

Check that the client successfully contacted `voms-remote.test.example:443`.
Once both front ends are ready again, run the VOMS test suite.

```bash
docker compose exec testsuite bash run-testsuite.sh
```

This test checks endpoint availability. To check data freshness, monitor
both replication links. Run `SHOW REPLICA STATUS\G` in the MySQL client on
each replica. Check that the receiver and applier threads are running,
review their last errors and track replication lag. If the first link
stalls, the remote replica can be caught up with its source and still
serve outdated memberships. Decide how long a site may continue issuing
attributes after losing updates, especially when a membership is revoked.

Stop the lab with `docker compose down`. This preserves the database volumes.

## Background

D. Marcato et al. presented *Geographic replication of the VOMS Attribute
Authority service* at EGI 2024 in Lecce. The [original example][original]
implements the intermediate replica proposed in the poster.

[example]: https://github.com/indigo-iam/iam/tree/73c807e8746853f61bd9809cc0e4208a0ceb1f1b/compose/voms-replica
[filters]: https://github.com/indigo-iam/iam/blob/73c807e8746853f61bd9809cc0e4208a0ceb1f1b/compose/voms-replica/assets/mysql-conf/replica.cnf
[aliases]: https://github.com/indigo-iam/iam/blob/73c807e8746853f61bd9809cc0e4208a0ceb1f1b/compose/iam-conf/vomses/indigo-dc
[pr]: https://github.com/indigo-iam/iam/pull/1471
[original]: https://github.com/indigo-iam/iam/pull/729
