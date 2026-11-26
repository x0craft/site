---
shortId: "g4t7m9b"
pubDate: 2026-11-25T13:15:00Z
tags: ["cryptography", "security", "architecture"]
pinned: false
image: "/assets/heroes/crypto-vault.svg"
imageAlt: "AEAD envelope encryption pipeline with Master KEK, HKDF-SHA256 domain separation, and AES-256-GCM"
---

Clean mental model for envelope encryption across distributed services: keep the root KEK isolated, derive a fresh 256-bit DEK per payload via `HKDF-SHA256` with an explicit context string, and bind tenant + record IDs into AAD.

No shared mutable nonce counters required across stateless workers.
