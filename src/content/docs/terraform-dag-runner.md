---
title: "Modular Terraform & DR Ordering Spec"
description: "Dependency-graph orchestration for multi-stack Terraform deployments and deterministic disaster-recovery failover sequences."
category: "Terraform & IaC"
order: 5
pubDate: 2026-08-29
updatedDate: 2026-11-05
tags: ["terraform", "dag", "disaster-recovery", "iac", "yaml"]
---

## Problem Statement

Monolithic Terraform root modules become unmanageable past a few hundred resources: state refreshes crawl, blast radius grows unbounded, and a single data-source failure blocks unrelated teams. Splitting into layered stacks solves state contention, but it introduces **cross-stack ordering** during greenfield builds and Disaster Recovery (DR) failovers.

## YAML Stack Graph Definition

Define stack dependencies declaratively in `stacks.yaml` and drive execution through a lightweight DAG runner:

```yaml
version: 1
waves:
  - name: foundation
    depends_on: []
    stacks:
      - id: network-hub
        path: stacks/network-hub
      - id: kms-vault
        path: stacks/kms-vault

  - name: data-plane
    depends_on: [foundation]
    stacks:
      - id: sql-primary
        path: stacks/sql-primary
      - id: redis-cluster
        path: stacks/redis-cluster

  - name: compute-edge
    depends_on: [data-plane]
    stacks:
      - id: aks-workload
        path: stacks/aks-workload
      - id: frontdoor-waf
        path: stacks/frontdoor-waf
```

## Execution Semantics

1. **Topological Sort & Cycle Rejection**: Validate the graph before running any `terraform init`; abort immediately if a cycle or unknown dependency is found.
2. **Parallel Wave Execution**: Independent stacks within the same topological wave execute concurrently (bounded by `--max-parallel`).
3. **Reverse Teardown / DR Failover**: Ephemeral environment teardown runs the exact inverse topological order (`compute-edge -> data-plane -> foundation`), preventing stuck ENIs or dangling Private Link dependencies.
4. **Remote State Contracts**: Downstream stacks consume upstream outputs strictly via typed `terraform_remote_state` outputs, never hardcoded resource IDs.

> [!WARNING]
> Never invoke reverse-order teardown without verifying the target environment prefix and state backend lock key. Always inspect a `--dry-run` wave execution plan before destroying stateful `data-plane` stacks.

## Impact Benchmarks

Splitting a 1,400-resource monolith into 8 DAG-ordered stacks reduced median CI plan/apply duration by **~40%**, eliminated cross-team state lock collisions, and turned DR region standup from a manual runbook into a single deterministic pipeline.
