---
title: "Zero-Downtime Terraform Refactoring & DAG Orchestration for Disaster Recovery"
description: "How we decomposed a monolithic Terraform codebase into YAML-ordered stacks, cut deployment times by 40%, and automated deterministic DR failovers."
pubDate: 2026-11-09
heroImage: "/assets/heroes/terraform-dag.svg"
HeroCaption: "Topological wave execution for forward provisioning and exact-inverse DR teardown."
tags: ["terraform", "iac", "disaster-recovery", "devops", "yaml"]
category: "Terraform & IaC"
featured: false
referencedDocs: ["terraform-dag-runner"]
referencedStatuses: ["m2f6c8w"]
---

Monolithic Terraform roots feel tidy when an organization has 40 cloud resources. By the time you cross 1,000+ resources across shared networking, KMS vaults, multi-tenant SQL clusters, and Kubernetes workloads, that single state file becomes a bottleneck for every team.

Every PR queues behind a global state lock. A flaky upstream data source stalls unrelated service deploys. And worst of all, standing up a clean Disaster Recovery (DR) region from scratch becomes fragile because implicit dependencies inside one massive graph behave unpredictably under partial failures.

## Decomposing Without Breaking Production State

Splitting a live production state file requires precision. Moving resources carelessly causes Terraform to propose destroying and recreating stateful databases or Private Endpoints, causing an instant outage.

> [!WARNING]
> Always take an immutable snapshot of the remote state blob and pause automated CI applies before running cross-stack state migrations. Every refactored stack must produce a zero-diff `terraform plan` before resuming merges.

### Using `moved` Blocks and State Surgery

Modern Terraform (`>= 1.1` for intra-module `moved`, `>= 1.7` / `removed` blocks for cross-state exports) lets us migrate cleanly without recreating a single byte of cloud infrastructure:

1. **Snapshot & Lock**: Back up the remote state blob and pause automated applies during the cutover window.
2. **Import / State-Move into Target Stacks**: Group resources by lifecycle cadence: `foundation` (VNets, DNS, Key Vault), `data-plane` (SQL, Redis, Storage), and `compute-edge` (AKS, App Services, WAF).
3. **Verify Zero-Diff Plans**: Every extracted stack must report `No changes. Your infrastructure matches the configuration.` before lifting the apply freeze.

## Why Layered Stacks Need a DAG Runner

Once you split one monolith into eight stacks, CI pipelines need to know *which* stacks can deploy in parallel and *which* must wait for upstream outputs. Hardcoding sequential CI jobs quickly turns into brittle YAML spaghetti.

### Declarative Wave Ordering

Instead, we describe stack topology in a single `stacks.yaml` manifest:

```yaml
waves:
  - name: foundation
    depends_on: []
    stacks: [network-hub, kms-vault]

  - name: data-plane
    depends_on: [foundation]
    stacks: [sql-primary, redis-cluster]

  - name: compute-edge
    depends_on: [data-plane]
    stacks: [aks-workload, frontdoor-waf]
```

A lightweight Go runner validates the directed acyclic graph (rejecting cycles immediately), executes each wave's stacks concurrently, and passes typed outputs cleanly through `terraform_remote_state`.

## Reversing the Graph for Teardown and DR Drills

The hidden superpower of a declarative DAG is **symmetrical teardown**:

- **Provisioning / DR Standup** walks the DAG top-down (`foundation -> data-plane -> compute-edge`).
- **Ephemeral Cleanup / Failback** walks the exact inverse topological order (`compute-edge -> data-plane -> foundation`), ensuring Private Endpoints and subnets detach cleanly before the network hub is torn down.

## Measured Results

After completing the refactor across production and DR environments:

- **Deployment times dropped up to 40%** via wave parallelism and smaller state refresh scopes.
- **State lock contention vanished** because compute teams no longer blocked on data-plane plans.
- **DR region validation became routine**: we could spin up and tear down isolated enclave replicas cleanly in CI.
