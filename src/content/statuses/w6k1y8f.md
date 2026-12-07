---
shortId: "w6k1y8f"
pubDate: 2026-11-01T18:00:00Z
tags: ["secrets", "security", "cloud"]
pinned: false
---

If rotating a database credential or signing key requires coordinating three Slack channels and triggering a full app redeploy, you don't actually have secret rotation; you have a scheduled future incident.

Key versioning (`kv01`, `kv02`) and dual-active read paths should exist from day one.
