---
title: "SAML 2.0, OIDC & Forward-Auth Verification Guide"
description: "Hardening checklist for enterprise SAML 2.0 federation, OIDC PKCE flows, JWT claim validation, and reverse-proxy /forward-auth header boundaries."
category: "Identity & Auth"
order: 5
pubDate: 2026-10-04
updatedDate: 2026-11-20
tags: ["saml", "oidc", "jwt", "auth", "zero-trust", "security"]
---

## Federation Architecture Overview

Enterprise customers connect via heterogeneous IdPs (Okta, Microsoft Entra ID, PingFederate, ADFS), while downstream backend APIs and microservices need one uniform, cryptographically verified identity contract.

> [!NOTE]
> Terminate SAML 2.0 XML parsing and signature validation strictly at a dedicated identity broker or gateway (such as Auth0 or Vaelspire). Downstream application services should only verify short-lived, asymmetric OIDC / JWT tokens or trusted `/forward-auth` proxy assertions.

## SAML 2.0 Assertion Checklist

Every SAML 2.0 service provider integration must enforce the following invariants before establishing a session:

1. **XML Signature Verification First**: Validate the XMLDSig signature against pinned tenant X.509 certificates *before* reading `NameID` or role attributes, guarding against XML signature wrapping (XSW) attacks.
2. **Strict `Audience` & `Recipient` Binding**: Reject assertions whose `<AudienceRestriction>` or `Destination` URL does not match the exact tenant ACS endpoint.
3. **Replay Protection**: Enforce `InResponseTo` matching on SP-initiated logins and reject duplicate assertion IDs within the validity window.
4. **Clock Skew Tolerance**: Allow at most `30–60 seconds` of skew on `NotBefore` and `NotOnOrAfter` timestamps.

> [!TIP]
> Support a dual-certificate metadata window (active + staged X.509 signing certificate) per enterprise tenant. Client security teams can upload their next signing certificate days before cutover without causing an authentication outage.

## JWT & OIDC Validation Rules

When verifying access tokens or ID tokens inside API services:

```text
1. Inspect JWT header `alg` -> allow ONLY ["RS256", "ES256", "EdDSA"]
2. Fetch / cache JWKS by `kid` with bounded TTL and negative-cache rate limiting
3. Verify cryptographic signature + `exp` + `nbf` + `iss` + `aud`
4. Derive tenant isolation ONLY from signed `org_id` / `tenant_id` claims
```

> [!DANGER]
> Never honor `alg: none`, never fall back to symmetric `HS256` verification using a public RSA key as the HMAC secret, and never trust client-supplied `X-Tenant-Id` or `X-User-Email` headers unless the request arrived directly from an authenticated reverse-proxy `/forward-auth` boundary.

## Reverse-Proxy `/forward-auth` Trust Boundaries

When protecting internal tools or microservices behind Caddy, Traefik, or Nginx `auth_request`:

- Strip any incoming `X-Vaelspire-*` or `X-Forwarded-User` headers at the edge proxy before invoking the auth subrequest.
- Overwrite identity headers exclusively from the `200 OK` `/forward-auth` sentinel response.
- Bind upstream services to an internal mesh or localhost socket so attackers cannot bypass the reverse proxy and forge identity headers directly.
