---
shortId: "m2f6c8w"
pubDate: 2026-11-09T11:15:00Z
tags: ["terraform", "iac", "dr"]
pinned: false
relatedDoc: "terraform-dag-runner"
relatedPost: "zero-downtime-terraform-dag-orchestration"
---

Replaced a 1,400-resource monolithic Terraform root with 8 layered stacks driven by a YAML wave DAG.

Deploy wall-clock dropped ~40%, state lock contention disappeared, and DR teardown simply runs the exact same graph in reverse.
