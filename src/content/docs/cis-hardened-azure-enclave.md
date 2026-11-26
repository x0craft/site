---
title: "CIS-Hardened Azure Enclave Baseline"
description: "Reference architecture for Zero-Trust Azure landing zones, Private Endpoints, RBAC least privilege, and SOC 2 Type II audit evidence."
category: "Identity & Auth"
order: 4
pubDate: 2026-06-18
updatedDate: 2026-09-29
tags: ["azure", "cis", "soc2", "zero-trust", "security"]
---

## Network & Perimeter Isolation

Enterprise institutional clients require verifiable tenant isolation before connecting sensitive financial or operational workloads. The enclave baseline eliminates public ingress to data-plane services:

- **No Public IPs on PaaS Data Stores**: Azure SQL, Storage Accounts, Key Vault, and Redis Cache set `public_network_access_enabled = false` and expose Private Endpoints inside dedicated `snet-privatelink` subnets.
- **Hub-and-Spoke Egress Control**: Spoke VNets route `0.0.0.0/0` through a central Azure Firewall / NVA hub with FQDN allowlisting for package registries and identity providers.
- **TLS 1.2+ Minimum & Strict Ciphers**: Enforce `min_tls_version = "TLS1_2"` (preferring TLS 1.3 where supported) across Front Door, App Gateway, Storage, and SQL.

## Identity & Access Control

1. **Federated SSO Everywhere**: Workforce authentication routes exclusively through SAML 2.0 / OIDC with hardware MFA enforced at the IdP.
2. **Workload Managed Identities**: Zero static service principal secrets in application config; pods/apps authenticate to Key Vault and SQL via user-assigned Managed Identities.
3. **JIT Privileged Access**: Subscription `Owner` and `Contributor` roles are gated behind Privileged Identity Management (PIM) with time-boxed activation and justification logs.

> [!IMPORTANT]
> Disable `shared_access_key_enabled` and `allow_nested_items_to_be_public` on every production Storage Account so access is gated strictly through Entra ID RBAC and Private Link subnets.

## CIS Benchmark Controls Mapped to Policy

```hcl
resource "azurerm_storage_account" "hardened" {
  name                            = var.storage_account_name
  resource_group_name             = var.resource_group_name
  location                        = var.location
  account_tier                    = "Standard"
  account_replication_type        = "ZRS"
  min_tls_version                 = "TLS1_2"
  allow_nested_items_to_be_public = false
  public_network_access_enabled   = false
  shared_access_key_enabled       = false
  infrastructure_encryption_enabled = true

  blob_properties {
    delete_retention_policy {
      days = 30
    }
    versioning_enabled = true
  }
}
```

## Continuous Audit Evidence (SOC 2 Type II)

- Ship Azure Activity Logs, Entra ID sign-in logs, Key Vault audit events, and firewall denies to an immutable Log Analytics + WORM archive storage account.
- Run nightly Azure Policy compliance exports and Terraform drift detection (`terraform plan -detailed-exitcode`) so control evidence is continuously generated rather than scrambled together once a year.
