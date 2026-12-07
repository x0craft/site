---
shortId: "z8w4j6n"
pubDate: 2026-11-21T15:30:00Z
tags: ["saml", "oidc", "identity"]
pinned: false
relatedDoc: "cis-hardened-azure-enclave"
relatedPost: "enterprise-saml-oidc-auth-at-scale"
---

Debugging enterprise SAML 2.0 integrations 101: 80% of "broken SSO" tickets come down to one of three things: IdP-initiated vs. SP-initiated `RelayState` mismatch, unpadded certificate thumbprints, or >30s clock skew on `NotBefore` assertions.

Always log the assertion `InResponseTo` and `Audience` URI (never the raw token).
