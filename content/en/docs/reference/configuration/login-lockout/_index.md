---
title: Login lockout
weight: 7
---

IAM temporarily suspends login after repeated failures of local password
or IAM TOTP authentication. A suspension has an expiry time. It does not
change the account's enabled flag. Check for outdated credentials in
password grant clients if a user repeatedly becomes locked out.

| Environment variable | Default | Meaning |
| --- | --- | --- |
| `IAM_LOGIN_LOCKOUT_ENABLED` | `true` | Enable failure tracking |
| `IAM_LOGIN_LOCKOUT_MAX_FAILED_ATTEMPTS` | `5` | Failure that triggers suspension |
| `IAM_LOGIN_LOCKOUT_OBSERVATION_WINDOW` | `5m` | Fixed interval starting at the first failure |
| `IAM_LOGIN_LOCKOUT_LOCK_DURATION` | `30m` | Time to wait after reaching the threshold |

For example, if the first failure occurs at 10:00 and the fifth at 10:04,
the default suspension expires at 10:34. If the threshold is not reached
before 10:05, the next failure starts a new window. IAM publishes an
`AccountLoginSuspendedEvent` when it applies a suspension.

## Inspect and clear a suspension

Use an administrator dashboard session or a bearer token with the scope
shown below. The identifier is the account UUID.

| Request | Scope | Successful result (HTTP 200) |
| --- | --- | --- |
| `GET /iam/account/lockout/suspended` | `iam:admin.read` | JSON array of currently suspended account UUIDs |
| `GET /iam/account/{uuid}/lockout` | `iam:admin.read` | `suspended` and, while active, `suspendedUntil` |
| `DELETE /iam/account/{uuid}/lockout` | `iam:admin.write` | `{"unlocked":true}` |

Set `IAM` to the issuer without the trailing slash. Check the user and
the reason for the failures before clearing the suspension.

```sh
url="$IAM/iam/account/$ACCOUNT_UUID/lockout"
curl -fsS -H "Authorization: Bearer $READ_TOKEN" "$url"
```

An unknown UUID returns HTTP 404. For an existing account, wait until
expiry or explicitly clear the lockout and read the status again:

```sh
curl -fsS -X DELETE -H "Authorization: Bearer $WRITE_TOKEN" "$url"
curl -fsS -H "Authorization: Bearer $READ_TOKEN" "$url"
```

The second call should return `{"suspended":false}`. An administrative
reset is recorded with reason `ADMIN_REVOKE`. If authentication still
fails, check account status and MFA separately.
