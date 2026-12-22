---
title: Browser sessions and API authentication
linkTitle: Browser security
weight: 9
---

## Choose the authentication mechanism

From IAM 1.16.0, protected browser writes must include the CSRF token
associated with the browser context. A path alone does not determine the
authentication mechanism.

| Caller | What to send |
| --- | --- |
| Browser using an IAM session | Session cookies and the CSRF token supplied with the current page for protected writes |
| OAuth client calling an API | `Authorization: Bearer` followed by a valid token with the required scopes |
| Client exchanging a code at `/token` | Grant parameters, PKCE verifier when used, and the registered client authentication method |

For example, the application security configuration distinguishes bearer
requests from browser traffic under `/api/`, `/iam/`, `/scim/` and
`/registration/`. Dedicated handlers such as MFA verification have
separate rules. An invalid bearer token cannot be repaired by adding a
browser CSRF token.

## Updating a custom browser integration

1. Load a fresh page after authentication. Preserve the session and
   CSRF cookies across redirects. IAM configures its CSRF cookie as
   HttpOnly with path `/`. Use the token supplied by the rendered page
   instead of reading the cookie with JavaScript.
2. Submit the form with its hidden fields intact. A consent submission
   belongs to the authorization request displayed on that page.
   Restart authorization after a stale or mismatched submission.
3. For password recovery, start a new reset through the login page.
   Treat reset links as credentials. Exclude them from diagnostic logs.
4. For a 403 after a reverse proxy change, compare the public scheme,
   hostname and cookie paths in the browser. Check the session and CSRF
   context for forms, or the granted scopes for bearer calls. Keep
   credentials out of support tickets.

## Password and client authentication checks

The BCrypt limit is 72 UTF-8 bytes. Multi-byte characters count towards
this limit. If a TOTP encryption password exceeds it, rotate the password
on the previous IAM version **before upgrading** to 1.16.0. Truncating
the existing encryption password can prevent access to enrolled secrets.

For JWT client authentication, use exactly the issuer from discovery as
the single `aud` value, including any trailing slash. IAM 1.16.0 rejects
the token endpoint URL or multiple audiences in a client assertion.
This rule concerns the assertion used to authenticate the OAuth client,
independently of the audience requested for an access token.
