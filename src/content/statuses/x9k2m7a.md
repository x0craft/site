---
shortId: "x9k2m7a"
pubDate: 2026-10-18T14:22:00Z
tags: ["finops", "azure", "golang"]
pinned: false
relatedDoc: "azure-finops-playbook"
relatedPost: "cutting-azure-spend-30-percent"
---

Purged 40+ TB of forgotten transient calculation blobs across legacy Azure Storage containers using a 96-worker Go CLI + manifest SHA-256 confirmation gate.

Result: ~$4k/mo saved immediately, zero production impact, and 14-day soft-delete stayed armed the entire run. Never run blind wildcard deletes in prod.
