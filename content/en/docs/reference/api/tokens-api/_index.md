---
title: IAM token management API
---

Use this API to locate and revoke tokens as an administrator. A token
record has a numeric `id`. Use that ID for revocation, keeping the bearer
credential out of the URL. The two collections have separate ID spaces.

| Method | Path | Bearer scope |
| --- | --- | --- |
| GET | `/iam/api/access-tokens` | `iam:admin.read` |
| GET | `/iam/api/refresh-tokens` | `iam:admin.read` |
| DELETE | `/iam/api/access-tokens/{id}` | `iam:admin.write` |
| DELETE | `/iam/api/refresh-tokens/{id}` | `iam:admin.write` |

An administrator signed in through the dashboard can also perform these
operations. For scripts, set `IAM` to the issuer URL without a trailing
slash and supply an appropriately scoped bearer token.

These examples assume that access token persistence is enabled. With
`IAM_ACCESS_TOKEN_STORE_ON_DATABASE=false`, an access token validated
offline may have no database record to list or revoke here.

## List tokens

Both collections accept `startIndex` (one-based), `count` (page size),
`userId` and `clientId`. To locate a record, filter the collection and
inspect its `resources` array. There is no GET operation on an individual ID.

```sh
curl -fsSG "$IAM/iam/api/refresh-tokens" \
  -H "Authorization: Bearer $READ_TOKEN" \
  --data-urlencode "clientId=$CLIENT_ID" \
  --data-urlencode 'startIndex=1' --data-urlencode 'count=20' |
  jq '{totalResults, startIndex, itemsPerPage, ids: [.resources[].id]}'
```

For example, the projection above can return:

```json
{"totalResults":2,"startIndex":1,"itemsPerPage":2,"ids":[6,19]}
```

For access tokens use `/iam/api/access-tokens` with the same parameters.
Avoid logging the raw response. From IAM 1.16.0 refresh token records
omit `value`. Clients must retain the refresh token received at issuance
if they need to use it later.

## Revoke one token

Check the owner, client and collection before setting `RECORD_ID`.
The following example revokes one refresh token and returns HTTP 204
with no body on success.

```sh
curl -fsS -X DELETE -w '%{http_code}\n' \
  -H "Authorization: Bearer $WRITE_TOKEN" \
  "$IAM/iam/api/refresh-tokens/$RECORD_ID"
```

To revoke an access token, use its own ID under `/iam/api/access-tokens/`.
Repeat the filtered list request to verify the result.
