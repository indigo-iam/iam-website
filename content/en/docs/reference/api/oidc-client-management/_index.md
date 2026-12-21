---
title: OpenID Connect client management API
---

Use `/iam/api/clients` to administer registered clients. The legacy
`GET /api/clients` route remains available. Dynamic registration at
`/register` has a separate authorization model.

Use `iam:admin.read` for GET and `iam:admin.write` for changes, or an
administrator dashboard session. An owner may also rotate the secret of
their own client. Use the OAuth `client_id` as `{clientId}`, encoded as
a path segment, and an account UUID as `{accountId}`.

## Find a client

Set `IAM` to the issuer without the trailing slash. This example lists
dynamically registered clients and prints only their identifiers and names.

```sh
base="$IAM/iam/api/clients"
curl -fsS -H "Authorization: Bearer $READ_TOKEN" \
  "$base?startIndex=1&count=20&drOnly=true" |
  jq '.resources[] | {client_id, client_name}'
```

Omit `drOnly` to include other clients. Both the client and owner lists
accept `startIndex` and `count`.

| Method | Path relative to the collection | Result |
| --- | --- | --- |
| GET | collection | Page of clients |
| POST | collection | Create from registration metadata (201) |
| GET | `/{clientId}` | Registered client |
| PUT | `/{clientId}` | Update client metadata |
| DELETE | `/{clientId}` | Delete client (204) |
| GET | `/{clientId}/owners` | Page of owners |
| POST | `/{clientId}/owners/{accountId}` | Assign owner (201) |
| DELETE | `/{clientId}/owners/{accountId}` | Remove owner (204) |
| POST | `/{clientId}/rat` | Issue registration access token (201) |
| POST | `/{clientId}/secret` | Rotate client secret (201) |

Send JSON for creation and full updates. Keep the client identifier
unchanged. A public client (`token_endpoint_auth_method=none`) cannot
register for `client_credentials`. Treat registration access tokens and
new secrets as credentials and update the consuming application securely.

