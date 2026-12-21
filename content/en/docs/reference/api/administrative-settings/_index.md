---
title: System scopes, consent exemptions and blocked URIs
linkTitle: Administrative settings
---

All three collections support GET and POST on the base path and GET and
DELETE on `/{id}`. Use the numeric ID returned by IAM. Send JSON for
writes and omit the read-only `id`. Only scopes support PUT on `/{id}`.

| Collection | Read permission | Write permission |
| --- | --- | --- |
| `/iam/api/scopes` (alias `/api/scopes`) | `ROLE_USER` | `iam:admin.write` or dashboard administrator |
| `/api/whitelist` | `iam:admin.read` or dashboard administrator | `iam:admin.write` or dashboard administrator |
| `/api/blacklist` | `iam:admin.read` or dashboard administrator | `iam:admin.write` or dashboard administrator |

## System scopes

GET returns a sorted array. The scope name is `value`. For example,
to add a scope that requires an explicit grant to a client, send this
body to `POST /iam/api/scopes`:

```json
{
  "value": "reports.read",
  "description": "Read reports",
  "defaultScope": false,
  "restricted": true,
  "structured": false
}
```

For updates, read the current record first and preserve unrelated fields,
including the icon. The path ID determines which record PUT updates.
GET on a missing scope ID returns 404. Removing a missing scope is a no-op.

## Consent exemptions

An exemption associates a registered client with a set of allowed scopes.
Keep this set small. For example, a body for `POST /api/whitelist` is:

```json
{"clientId":"reports-portal","allowedScopes":["openid","profile"]}
```

The client must exist. The response includes the creator identifier
`creatorUserId`. Review existing exemptions before adding one.

## Blocked URIs

Use `POST /api/blacklist` with a URI to block:

```json
{"uri":"https://retired.example.org/callback"}
```

Review records before removal. For example, with `IAM` set to the issuer
without its trailing slash:

```sh
curl -fsS -H "Authorization: Bearer $READ_TOKEN" "$IAM/api/blacklist" |
  jq '.[] | {id, uri}'
```

For both lists, DELETE on a record returns HTTP 204 on success.
Use the record ID, not the client identifier or URI.
