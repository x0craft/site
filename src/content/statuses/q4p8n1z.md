---
shortId: "q4p8n1z"
pubDate: 2026-10-29T19:05:00Z
tags: ["cryptography", "aes-gcm", "security"]
pinned: false
relatedDoc: "aes-gcm-kdf-reference"
relatedPost: "applied-cryptography-aes-gcm-kdf"
---

Crypto footgun of the week: reusing a 96-bit AES-GCM nonce under the same key leaks the XOR of plaintexts *and* allows recovering the GHASH authentication key `H`.

If you rotate keys lazily or encrypt high-volume streams, derive per-message or per-batch DEKs with HKDF-SHA256 and bind tenant+record IDs into AAD.
