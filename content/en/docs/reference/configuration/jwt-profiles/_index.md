---
title: "JWT profiles support"
linkTitle: "JWT profiles support"
weight: 1
---

Starting with version 1.6.0, IAM introduces support for JWT _profiles_.

A JWT profile is a named set of rules that defines which information is
included in access tokens, id tokens,  userinfo and introspection responses
issued by IAM in an OAuth/OIDC message exchanges.

IAM allows to define a default profile that is used for all clients that are
not explicitly bound to one. This allows to use the same profile across
all clients in an organization.

It's also possible to define the profile to be used at client level, using
scopes, i.e. adding among the scope allowed for the client the name of the
profile the client should use. The scope, in this context, does not identify a
set of permissions but an encoding of authentication/authorization informations
in tokens and responses issued by IAM.

This mechanism enables integration of the same IAM instance with resources
relying on different profiles.

IAM currently supports four JWT profiles:

- the `iam` profile
- the `wlcg` profile
- the `aarc` profile
- the `kc` profile

## Setting the default profile

The IAM JWT default profile is set using the `IAM_JWT_DEFAULT_PROFILE`
environment variable, e.g.:

```bash
IAM_JWT_DEFAULT_PROFILE=iam
```

The default profile will be used for all clients that do not explicitly and
correctly request the use of a profile using scopes.

## Using scopes to select the JWT profile for a client

To select the profile used by a client, include one of the following scopes
in the list of scopes authorized for a client:

- `iam`, for the IAM profile
- `wlcg`, for the WLCG profile
- `aarc`, for the AARC profile
- `kc`, for the Keycloak profile

Clients should only link to one profile. When multiple profiles are linked to a
client, IAM falls back to the default profile configured for the IAM instance.

## Using system scopes to control profile selection

MitreID **System Scopes** can be used to control access to profile selection.

The scopes `iam`, `wlcg` and `aarc` used to select the JWT profile are not available in IAM
by default; an administrator has to add all of them manually, as described in the
in [System Scopes documentation][system-scopes].

## Supported JWT profiles

### The IAM profile

This is the default profile for IAM.

With this profile:

- groups are encoded in the `groups` claim; all the groups the user is member
  of are included in the groups claim;

- authentication information (username, email, groups) is not by default
  included in access tokens; this behaviour can be changed by setting the
  `IAM_ACCESS_TOKEN_INCLUDE_AUTHN_INFO=true` environment variable;

- scope information is not by default included in access tokens; this behaviour
  can be changed by setting the `IAM_ACCESS_TOKEN_INCLUDE_SCOPE=true`
  environment variable;

- the `nbf` (not before) claim is not set in access tokens; this behaviour
  can be changed by setting the `IAM_ACCESS_TOKEN_INCLUDE_NBF=true`
  environment variable.

This profile is assigned to clients using the `iam` scope.

### The WLCG profile

This profile implements the [Common JWT Token profile][wlcg-profile].

In particular:

- the `scope` claim is always included in access tokens;
- groups are not included by default in access and ID tokens.

This profile is assigned to clients using the `wlcg` scope.

With this profile:

- groups are encoded in the `wlcg.groups` claim; all the non-optional groups the user is member
  of are included in the wlcg.groups claim;

- authentication information (name, preferred username and email) is not by default
  included in access tokens; this behaviour can be changed by setting the
  `IAM_ACCESS_TOKEN_INCLUDE_AUTHN_INFO=true` environment variable and by requesting
  - `email` scope to include the `email` claim in access tokens;
  - `profile` scope to include the `name` and `preferred_username` claims in access tokens.

- the `nbf` (not before) claim is not set in access tokens; this behaviour
  can be changed by setting the `IAM_ACCESS_TOKEN_INCLUDE_NBF=true`
  environment variable. If the `nbf` claim is included, you can configure how long before
  the token's issue time it becomes valid by setting the environment variable
  `IAM_ACCESS_TOKEN_NBF_OFFSET_SECONDS=60`. By default, this value is
  60 seconds, meaning the token will be valid starting 60 seconds before it is issued.

#### Requesting groups with the WLCG profile

When the WLCG profile is used, groups are not automatically included in access
tokens and ID tokens, but can be requested using the `wlcg.groups` scope
(which has to be added among the [System Scopes][system-scopes]),
following the rules described in the [WLCG
profile](https://github.com/WLCG-AuthZ-WG/CommonJWTProfile/blob/master/profile.md#scope-based-group-selection).

#### Optional groups

Optional groups are groups whose membership is only asserted in tokens on
explicit request coming from a user.

In order to configure a IAM group as an optional group,
add the `wlcg.optional-group` label to the group.

### The AARC profile

To select this profile for a client, add `aarc` to its allowed scopes.
IAM can also use AARC as the default profile. The profile determines
how IAM represents identity information. Scopes requested and granted
for a particular authorization can select additional claims.

#### Claims by response

The table shows which claims the AARC profile selects by default for a
user. IAM can only supply values that it can resolve for the account and
authentication context. A dash means the claim is outside the default set
for that response. Standard token fields such as `iss` and `exp` are omitted.

| Claim | Access token | ID token | Introspection | UserInfo |
| --- | --- | --- | --- | --- |
| `voperson_id` | Yes | Yes | Yes | Yes |
| `eduperson_assurance` | Yes | Yes | Yes | Yes |
| `entitlements` | Yes | Yes | Yes | Yes |
| `aarc_ver` | — | — | Yes | Yes |
| `voperson_external_affiliation` | — | — | Yes | Yes |
| `organization_name` | — | — | — | Yes |
| `eduperson_scoped_affiliation` | — | — | — | — |

The default UserInfo set also includes `sub`, `name`, `given_name`,
`family_name` and `email`.

#### Interpreting the claims

- `entitlements` represents group memberships as URNs following
  [AARC-G002][aarc-g002]. The `eduperson_assurance` array carries
  assurance identifiers.
- `voperson_id` is the community identifier described by
  [AARC-G026][aarc-g026] and [voPerson][voPerson-v2.0]. IAM combines
  the account subject identifier and the affiliation scope with `@`.
- `organization_name` identifies the organisation by name.
  `eduperson_scoped_affiliation` expresses a relationship such as
  `member@iam.example`. The `aarc` scope maps to both claims.
- `voperson_external_affiliation` can include the account affiliation
  and a scoped affiliation supplied by the upstream identity provider.

For example, with `IAM_AARC_PROFILE_AFFILIATION_SCOPE=iam.example`, an access
token issued with the `aarc` scope can contain the following claims
(excerpt):

```json
{
  "sub": "80e5fb8d-b7c8-451a-89ba-346ae278a66f",
  "voperson_id": "80e5fb8d-b7c8-451a-89ba-346ae278a66f@iam.example",
  "eduperson_scoped_affiliation": "member@iam.example",
  "entitlements": [
    "urn:geant:iam.example:group:Production",
    "urn:geant:iam.example:group:Analysis"
  ],
  "eduperson_assurance": [
    "https://refeds.org/assurance/IAP/low"
  ]
}
```

For guidance on selecting an upstream provider during sign-in, see
[AARC IdP hint]({{< ref "/docs/reference/configuration/external-authentication/#aarc-idp-hint" >}}).
The `aarc_idp_hint` authorization parameter works independently of the JWT profile.

[system-scopes]: {{< ref "docs/reference/configuration/system-scopes" >}}
[wlcg-profile]: <https://zenodo.org/record/3460258>
[aarc-g002]: <https://aarc-project.eu/guidelines/aarc-g002/>
[aarc-g026]: <https://zenodo.org/record/5504407/files/AARC-G026%20-%20Guidelines%20for%20expressing%20community%20user%20identifiers.pdf>
[voPerson-v2.0]: <https://github.com/voperson/voperson/blob/draft-2.0.0/voPerson.md#vopersonid-attribute-definition>

### The Keycloak profile

This profile allows the integration with a Keycloak environment.

With this profile:

- the `scope` claim is always included in access tokens;
- groups are always included in access and ID tokens; they are encoded in the `roles` claim.

Having **roles** claim instead of **groups** allows integration with the OIDC client - a conteinerised MISP deployment - which requires them to map IAM users.

This profile is assigned to clients using the `kc` scope.
