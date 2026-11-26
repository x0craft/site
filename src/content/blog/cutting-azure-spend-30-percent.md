---
title: "Cutting Azure Spend by 30%: From $100K+/mo to ~$70K/mo Without Hurting Reliability"
description: "How systematic resource attribution, SQL/compute right-sizing, and a 40+ TB Go storage purge CLI cut monthly Azure spend by ~30% in a multi-tenant fintech SaaS platform."
pubDate: 2026-10-18
updatedDate: 2026-10-25
heroImage: "/assets/heroes/finops-grid.svg"
HeroCaption: "FinOps optimization pipeline: attribution, SKU right-sizing, non-prod schedules, and bounded storage purge."
tags: ["azure", "finops", "golang", "storage", "cost-optimization"]
category: "Cloud & FinOps"
featured: true
referencedDocs: ["azure-finops-playbook", "cloud-dr-backup-verification", "cis-hardened-azure-enclave"]
referencedStatuses: ["x9k2m7a"]
---

When an early-stage SaaS platform grows from five engineers to over a hundred staff serving 150+ institutional clients, cloud spend rarely grows linearly. It compounds through forgotten proof-of-concept clusters, oversized database SKUs provisioned during firefights, and append-only blob containers that nobody dares clean up.

At peak run-rate, our Azure bill crossed **$100,000/month**. Over two focused quarters—without degrading P99 latency, shrinking disaster recovery coverage, or pausing product delivery—we brought recurring spend down to **~$70,000/month**, a sustained **~30% reduction**.

## Why Cloud Bills Drift Upward in High-Growth SaaS

Cost creep is almost never caused by one bad architecture decision. Instead, it comes from three structural defaults:

1. **Incident-Driven Over-Provisioning**: During a high-load market event, an engineer bumps an Azure SQL tier or App Service plan 2–4x to stabilize latency. Once the incident ends, nobody schedules the downsize.
2. **Always-On Non-Production Environments**: QA, staging, performance sandboxes, and client UAT replicas run 168 hours per week even though engineering traffic sits near zero for ~100 of those hours.
3. **Unbounded Transient Storage**: Batch calculation workers write intermediate payloads to Blob Storage and Azure Files with no Time-To-Live (TTL) policy, silently accumulating tens of terabytes.

## Phase 1: Cost Attribution and Baseline Telemetry

Before touching a single SKU, we enforced resource-level ownership tags (`env`, `owner`, `service`, `retention`) via Azure Policy in audit-then-deny mode. Once 98% of spend mapped cleanly to an owner and workload, three immediate targets stood out:

- **Storage Accounts** holding years of orphaned calculation snapshots.
- **SQL & Compute Tiers** sitting below 15% average CPU/DTU utilization.
- **Non-Prod Schedules** burning weekend and overnight compute.

### Measuring Utilization Before Touching Reserved Instances

> [!NOTE]
> Buying Reservations on top of over-provisioned VMs or SQL databases locks in waste for 1–3 years. Pull 90-day P95 CPU, memory, and IOPS metrics first, downsize SKUs to target 55–65% peak headroom, and only *then* apply 1-year and 3-year Reserved Instances to the steady-state baseline.

## Phase 2: Purging 40+ TB of Stale Storage Safely

The single scariest line item was multi-terabyte storage bloat. Across legacy calculation and export containers, over **40 TB** of expired intermediate artifacts sat untouched—costing roughly **$3,000–$5,000/month** in hot-tier storage and geo-redundant replication alone.

Portal-based deletion choked on millions of blobs, and naive shell loops risked hitting rate limits or deleting active client data.

### Designing the Two-Stage Go Purge CLI (`az-purge`)

We wrote a dedicated Go CLI tool built around an immutable manifest workflow:

```go
type CandidateBlob struct {
	Container    string    `json:"container"`
	Name         string    `json:"name"`
	SizeBytes    int64     `json:"size_bytes"`
	LastModified time.Time `json:"last_modified"`
}

func shouldPurge(blob CandidateBlob, cutoff time.Time, allowedPrefixes []string) bool {
	if !blob.LastModified.Before(cutoff) {
		return false
	}
	for _, prefix := range allowedPrefixes {
		if strings.HasPrefix(blob.Name, prefix) {
			return true
		}
	}
	return false
}
```

Every purge ran through three non-negotiable safety gates:

1. **Read-Only Scan**: Enumerate blobs and write a deterministic JSONL manifest (`az-purge scan`) without holding delete permissions.
2. **Human & Automated Verification**: Print per-prefix byte totals and random path samples; verify zero overlap with active tenant prefixes or audit retention paths.
3. **Soft-Delete + SHA-256 Confirmation**: Ensure 14-day blob soft-delete was active on the target Storage Account, then pass the manifest SHA-256 hash into `az-purge execute` running 96 bounded goroutines with exponential backoff on `429`/`503` responses.

## Phase 3: Compute, SQL, and Non-Prod Automation

### Elastic Pools and Serverless SQL

Single-tenant client analytics workloads are bursty by nature—heavy during portfolio close windows, quiet otherwise. Consolidating isolated databases into Elastic Pools and moving QA/staging databases to Serverless tiers with automatic pause eliminated roughly 45% of non-prod database spend.

### Automated Off-Hours Shutdown

Non-production AKS node pools, VM scale sets, and auxiliary workers scale down to zero outside weekday engineering windows (with a self-service Slack/pipeline override when someone needs late-evening testing).

## Key Takeaways for Engineering Leaders

- **Treat FinOps as reliability engineering**: Orphaned resources and unbounded storage hurt backup RTOs and CI speed just as much as they hurt margins.
- **Automate reversible safety nets**: Soft-delete windows and manifest hashes turn high-stakes cleanup from a white-knuckle manual event into a boring, repeatable runbook.
- **Pair right-sizing with IaC**: Codify every SKU change in Terraform so the next deployment doesn't silently revert your savings.
