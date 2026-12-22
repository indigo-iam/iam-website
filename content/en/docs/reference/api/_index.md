---
title: "APIs"
linkTitle: "APIs"
weight: 1
description: >
  IAM APIs
---

IAM provides a set of APIs that can be used for authentication, authorization
and IAM administration purposes.

## Choose an API

| Task | Reference |
| --- | --- |
| Register and manage OAuth clients | [Client management]({{< ref "/docs/reference/api/oidc-client-management/" >}}) |
| Look up accounts, groups and roles | [Accounts]({{< ref "/docs/reference/api/account-api/" >}}) |
| Provision identities or read a profile | [SCIM]({{< ref "/docs/reference/api/scim-api/" >}}) |
| Inspect or revoke tokens | [Token management]({{< ref "/docs/reference/api/tokens-api/" >}}) |
| Check a token as a resource server | [Introspection]({{< ref "/docs/reference/api/oauth-token-introspection/" >}}) |
| Request a token for another service | [Token exchange]({{< ref "/docs/reference/api/oauth-token-exchange/" >}}) |
| Control which scopes are issued | [Scope policies]({{< ref "/docs/reference/api/scope-policy-api/" >}}) |

## Run the examples

Use the public issuer of a test instance. Where an example appends a
path to `IAM`, omit the issuer's trailing slash. Keep the exact issuer
value for protocol fields such as the audience of a client assertion.
Use short-lived tokens with the permissions specified for the operation.

```sh
IAM=https://iam.example.org
curl -fsS "$IAM/.well-known/openid-configuration" |
  jq '{issuer, token_endpoint, userinfo_endpoint, grant_types_supported}'
```

Read and write scopes are separate. A role assigned in the dashboard
does not automatically appear as a scope in a bearer token. Check both
the client registration and the issued token when diagnosing access.
