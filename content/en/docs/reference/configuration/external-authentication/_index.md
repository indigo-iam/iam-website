---
title: "External authentication"
linkTitle: "External authentication"
---

IAM supports brokered authentication via standard OpenID-Connect and SAML
protocols as well as X.509 authentication.

## AARC IdP hint

When IAM needs to authenticate a user, an OAuth client can direct the
user to a preferred external identity provider by including
`aarc_idp_hint` in the authorization request. This parameter follows
[AARC-G061](https://aarc-community.org/guidelines/aarc-g061/) and works
with any IAM JWT profile.

Use the exact issuer of an OIDC provider configured and validated by IAM
or the entity ID of a SAML IdP available in the site's metadata. Encode
the identifier as a query parameter value, preserving any trailing slash.

For example, for an OIDC issuer of `https://accounts.google.com`, append
the following parameter to an existing authorization URL:

```text
&aarc_idp_hint=https%3A%2F%2Faccounts.google.com
```

Keep the client ID, registered redirect URI, scopes, state and any PKCE
parameters from the original request. The client can request just
`openid` when it only needs to sign the user in.

IAM checks OIDC issuers first, then SAML entity IDs. If both match,
IAM uses OIDC. An unsupported identifier is rejected. IAM ignores
nested hints by discarding the first `?` and everything after it in
the decoded hint value before matching the provider.
