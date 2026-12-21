---
title: Dashboard routing and client configuration
linkTitle: Dashboard
weight: 8
---

The IAM login service can configure the OAuth client for the
[INDIGO IAM dashboard](https://github.com/indigo-iam/iam-dashboard).
Deploy the dashboard application separately. Enabling the client does
not start the frontend.

| Variable | Default | Purpose |
| --- | --- | --- |
| `IAM_DASHBOARD_LEGACY_ENABLED` | `true` | Serve legacy dashboard and management views |
| `IAM_DASHBOARD_ENABLED` | `false` | Enable dashboard client configuration |
| `IAM_DASHBOARD_CLIENT_ID` | empty | Dedicated OAuth client identifier |
| `IAM_DASHBOARD_CLIENT_SECRET` | empty | Secret shared with the dashboard server |
| `IAM_DASHBOARD_BASE_PATH` | `/dashboard` | Public path for the dashboard |

## Test both interfaces

From 1.16.0 choose a distinct public path while keeping the legacy UI
available. Example login service environment:

```sh
IAM_BASE_URL=https://iam.example.org
IAM_DASHBOARD_LEGACY_ENABLED=true
IAM_DASHBOARD_ENABLED=true
IAM_DASHBOARD_CLIENT_ID=iam-dashboard
IAM_DASHBOARD_BASE_PATH=/portal
```

Inject `IAM_DASHBOARD_CLIENT_SECRET` from your secret store into IAM and
configure the corresponding credential on the dashboard server. Keep it
out of frontend bundles. Use a dedicated client ID. IAM creates the client
if missing and reconciles an existing registration on startup.

Configure the dashboard's public URL and proxy route for `/portal` and
its descendants. Keep `/dashboard` on the legacy service during testing.
IAM builds the callback from `IAM_BASE_URL`, the dashboard base path and
`/api/auth/oauth2/callback/indigo-iam`. In this example the exact URL is:

```text
https://iam.example.org/portal/api/auth/oauth2/callback/indigo-iam
```

The `dev` profile adds callbacks under `/dev` and `/devcontainer`.
IAM configures S256 PKCE for the dashboard client. Its scopes are `openid`, `offline_access`,
`email`, `profile`, `iam:admin.read`, `iam:admin.write`, `scim:read` and
`scim:write`. Actual grants depend on the signed-in user.

## Switch over

1. Verify the callback in the registered redirect URIs. If login loops,
   compare the browser's redirect URI with the public scheme, host and
   base path. Check for a duplicated or stripped path prefix.
2. Test an ordinary user and an administrator, including logout and
   links sent in notification emails.
3. After verifying the required workflows set
   `IAM_DASHBOARD_LEGACY_ENABLED=false` to disable legacy views.
   Keep the proxy and dashboard path consistent on every replica.
