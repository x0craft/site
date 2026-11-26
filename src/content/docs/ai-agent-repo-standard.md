---
title: "AI-Agent-Ready Repository Specification"
description: "Conventions, verification gates, and deterministic feedback loops that let coding agents operate safely inside infrastructure and application repos."
category: "Agent Ergonomics"
order: 3
pubDate: 2026-09-08
updatedDate: 2026-11-02
tags: ["ai-agents", "dx", "terraform", "ci-cd", "guardrails"]
---

## Why Repositories Fail Coding Agents

Coding agents fail in production repositories for predictable structural reasons: undocumented implicit environment state, slow or flaky verification commands, missing dry-run modes, and unguarded blast-radius scripts. Designing a repo for autonomous or semi-autonomous agents improves onboarding speed for human engineers at the exact same time.

> [!TIP]
> Keep the canonical `make check` gate strictly offline and under 15 seconds. Fast deterministic feedback loops prevent coding agents from guessing or trying to work around flaky external dependencies.

## The Five Pillars of Agent Ergonomics

### 1. Machine-Readable Contract (`AGENTS.md`)

Every repository root includes a concise `AGENTS.md` defining:

- Exact toolchain versions and bootstrap commands.
- The canonical **single-command verification gate** (e.g., `make check`, `pnpm check`, `task verify`).
- Explicit boundaries: paths never to touch, secrets never to print, and prohibited destructive operations.

### 2. Fast, Deterministic Local Gates

Agents iterate in tight edit-verify loops. If `validate` requires live cloud credentials or takes 12 minutes, the agent stalls or guesses. Provide offline-capable static gates:

```makefile
.PHONY: check fmt lint validate test

check: fmt lint validate test

fmt:
	terraform fmt -check -recursive

lint:
	tflint --recursive

validate:
	./scripts/tf-validate-all.sh --no-backend

test:
	go test ./...
```

### 3. Explicit Dry-Run & Plan Artifacts

Every state-mutating script (`deploy`, `migrate`, `purge`, `bootstrap`) must support `--dry-run` or `--plan-only` and emit structured exit codes:

- `0`: Clean / no-op or verified success.
- `1`: Validation or runtime error.
- `2`: Drift detected (`plan` has pending changes).

### 4. Bounded Blast Radius

Isolate state files per environment and service boundary (`env/region/stack.tfstate`) so an agent modifying a staging DNS record cannot inadvertently generate a plan touching production databases.

### 5. Self-Documenting Error Messages

When a precondition fails (missing CLI binary, stale lockfile, mismatched schema), fail immediately with the exact remediation command rather than a stack trace.
