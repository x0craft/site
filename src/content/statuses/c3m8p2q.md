---
shortId: "c3m8p2q"
pubDate: 2026-11-25T16:20:00Z
tags: ["migrations", "sql-server", "devops"]
pinned: false
---

If your database migration strategy requires a weekend maintenance window, it isn't a migration strategy; it's a deployment freeze.

Expand-and-contract (`ADD NULL` column -> dual-write -> backfill in bounded batches -> switch reads -> drop legacy column) lets schema changes ride ordinary weekday deploys with zero downtime.
