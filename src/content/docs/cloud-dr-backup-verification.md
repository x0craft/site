---
title: "Multi-Region DR & Backup Verification Baseline"
description: "Operational baseline for automated geo-redundant backups, RPO/RTO recovery drills, soft-delete guards, and cost-balanced standby enclaves."
category: "Cloud & FinOps"
order: 3
pubDate: 2026-09-12
updatedDate: 2026-11-12
tags: ["azure", "finops", "disaster-recovery", "backups", "sql"]
---

## Recovery Objectives & Tiering

Backup policies only matter if recovery time and recovery point objectives are measured under load rather than assumed on a slide deck. Separate workloads into explicit recovery tiers so disaster-recovery spend scales proportionally with business criticality.

| Tier | Workload Class | RPO Target | RTO Target | Replication Strategy |
| :--- | :--- | :--- | :--- | :--- |
| **Tier 0** | Auth, KMS, Identity & Audit Logs | `0–5 min` | `< 30 min` | Active geo-replication / zone-redundant storage |
| **Tier 1** | Core Multi-Tenant SaaS SQL & State | `<= 15 min` | `< 2 hrs` | Auto-failover groups + RA-GRS storage |
| **Tier 2** | Batch Analytics & Internal Tooling | `<= 24 hrs` | `< 8 hrs` | Nightly snapshots + Terraform DAG standup |

> [!IMPORTANT]
> Never store primary Terraform state, Key Vault backup blobs, and database geo-backups inside the same region or subscription fault domain. Cross-region recovery requires an independently accessible recovery subscription with pre-provisioned RBAC break-glass roles.

## Immutable Storage & Soft-Delete Guardrails

Ransomware, misconfigured purge jobs, and accidental `terraform destroy` runs target live storage and backup chains alike. Enforce defense-in-depth at the storage layer:

1. **Blob Soft-Delete & Versioning**: Keep minimum 14–30 day soft-delete retention on production accounts, paired with object versioning for stateful configuration buckets.
2. **Immutable WORM Policies**: Lock SOC 2 audit archives and point-in-time SQL backup exports with time-based immutability policies (`Locked` after validation).
3. **Separate Purge Credentials**: CLI purge tools must never hold `Storage Account Contributor` permissions capable of disabling soft-delete before deleting objects.

> [!WARNING]
> Geo-redundant storage (`GRS` / `GZRS`) doubles raw storage footprint across regions. Always apply lifecycle tiering (`Hot -> Cool -> Archive` or explicit TTL rules on transient scratch containers) *before* turning on cross-region replication so you do not replicate terabytes of stale temporary files.

## Quarterly Restore Drills (Automated CI Verification)

An untested backup is an unverified hypothesis. Automate monthly or quarterly restore validation against an isolated ephemeral resource group:

```bash
# Restore latest point-in-time SQL backup into isolated validation RG
az sql db restore \
  --dest-name "dr-verify-$(date +%Y%m%d)" \
  --edition GeneralPurpose \
  --family Gen5 \
  --capacity 2 \
  --name core-prod-db \
  --resource-group rg-dr-validation \
  --server sql-dr-validation \
  --time "$(date -u -d '15 minutes ago' +%Y-%m-%dT%H:%M:%SZ)"
```

- Run read-only schema checksums and synthetic query smoke tests against the restored instance.
- Record actual elapsed restore wall-clock time as an auditable SOC 2 Type II artifact.
- Tear down the validation stack immediately via inverse Terraform DAG execution to keep FinOps overhead near zero.
