---
title: "Azure FinOps & Storage Purge Playbook"
description: "Operational playbook for auditing idle compute, right-sizing SQL/App Service tiers, and safely purging multi-terabyte stale blob/file storage."
category: "Cloud & FinOps"
order: 2
pubDate: 2026-07-22
updatedDate: 2026-10-05
tags: ["azure", "finops", "go", "storage", "cost-optimization"]
---

## Overview

Cloud waste accumulates silently in three places: unattached or over-provisioned compute/database SKUs, non-production environments running 24/7, and append-only blob containers with no lifecycle policy. This playbook outlines the exact sequence used to reduce recurring Azure spend by ~30% without degrading production latency or recovery objectives.

> [!INFO]
> All cost-reduction targets below were validated on a multi-tenant production SaaS platform serving enterprise tenants while keeping P99 latency and DR recovery objectives intact.

## Phase 1: Attribution Before Optimization

Optimization without cost allocation turns into guesswork. Enforce mandatory tagging at the Resource Group and resource policy level:

| Tag Key | Purpose | Example Value |
| :--- | :--- | :--- |
| `env` | Lifecycle tier | `prod`, `staging`, `qa`, `sandbox` |
| `owner` | Accountable engineering team | `platform`, `analytics` |
| `service` | Workload boundary | `api-core`, `worker-batch` |
| `retention` | Data expiration contract | `30d`, `90d`, `7y-audit` |

## Phase 2: Safe Multi-Terabyte Storage Purging

When legacy blob containers grow to multi-terabyte scale with transient calculation artifacts or superseded exports, portal deletion times out and ad-hoc scripts risk deleting active tenant data. Use a two-stage CLI workflow (audit manifest first, parallel worker delete second):

1. **Dry-run Inventory**: Enumerate blobs via Azure Storage Inventory or paginated `ListBlobsFlatSegment`, filtering strictly by `LastModified < cutoff` AND verified path prefix allowlist.
2. **Quarantine Window (Soft Delete)**: Enable 14-day blob soft-delete before executing bulk purge so false positives can be restored instantaneously.
3. **Bounded Worker Pool**: Stream candidate keys through a Go worker pool (64–128 concurrent `DeleteBlob` calls with exponential backoff on HTTP 429/503) and emit a JSONL audit log.

```bash
# Step 1: Generate deterministic candidate manifest (no mutations)
az-purge scan \
  --account prodcalcstore \
  --container batch-artifacts \
  --older-than 180d \
  --out ./manifests/batch-artifacts-2026-10.jsonl

# Step 2: Verify byte savings and sample paths
az-purge summary --manifest ./manifests/batch-artifacts-2026-10.jsonl

# Step 3: Execute with soft-delete safety net and rate guard
az-purge execute \
  --manifest ./manifests/batch-artifacts-2026-10.jsonl \
  --concurrency 96 \
  --confirm-sha256 "$(sha256sum ./manifests/batch-artifacts-2026-10.jsonl | awk '{print $1}')"
```

## Phase 3: Compute & Database Right-Sizing

- **Azure SQL DTU/vCore Pools**: Move bursty single-tenant databases into Elastic Pools; downgrade staging/QA replicas to Serverless with `auto_pause_delay = 60` minutes.
- **Reserved Instances & Savings Plans**: Commit 1-year or 3-year reservations only *after* right-sizing baseline CPU/memory P95 utilization below 65%.
- **Non-Prod Schedules**: Shut down QA and ephemeral preview compute outside core engineering hours (reclaiming ~65% of weekly hours).

## Guardrails

> [!WARNING]
> Never apply automated lifecycle deletion or bulk CLI purges to storage containers holding SOC 2 audit evidence, immutable compliance logs, or active Terraform remote state. Always verify 14-day blob soft-delete is enabled before executing any purge manifest.

- Alert on daily spend anomalies exceeding +15% over a trailing 14-day rolling median via Azure Cost Management budgets + webhook notifications.
