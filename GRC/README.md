---
doc_id: GRC-000
title: "Master Document Registry"
category: governance
status: Approved
version: 1.1.0
created: 2026-11-23
last_reviewed: 2026-11-30
tags: [grc, registry, index, governance]
---
# 📚 Master Document Registry

This registry serves as the single source of truth for all Governance, Risk, and Compliance (GRC) artifacts, policies, technical standards, operational runbooks, and architectural decisions across the homelab.

---

## 🧭 Governance & Strategy (`GRC`)

Core charters, roadmaps, and risk baselines located in the root `GRC/` directory.

| Doc ID | Title | File | Status | Version | Owner | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **GRC-000** | Master Document Registry | [`README.md`](README.md) | `Approved` | 1.1.0 | Your Name | 2026-11-30 |
| **GRC-001** | Roadmap & Delivery Backlog | [`00_Roadmap_and_Backlog.md`](00_Roadmap_and_Backlog.md) | `Approved` | 1.0.0 | Your Name | 2026-12-10|

| Doc ID | Title | File | Status | Version | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **GRC-001** | Roadmap & Delivery Backlog | [00_Roadmap_and_Backlog.md](00_Roadmap_and_Backlog.md) | Approved | 1.0.0 | 2026-12-10 |


---

## 📜 Security Policies (`POL`)

Enforceable rules defining *what* is permitted and required across the infrastructure (`02_Policies/`).

| Doc ID | Title | File | Status | Version | Owner | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **POL-001** | Zero Trust Network Access (ZTNA) Policy | [`02_Policies/POL-001_ZTNA_Policy.md`](02_Policies/POL-001_ZTNA_Policy.md) | `TBD` | 0.1.0 | Your Name | 2026-11-23 |
| **POL-002** | Identity, Access & Secrets Management Policy | [`02_Policies/POL-002_IAM_and_Secrets.md`](02_Policies/POL-002_IAM_and_Secrets.md) | `TBD` | 0.1.0 | Your Name | 2026-11-23 |
| **POL-003** | Backup, Retention & Disaster Recovery Policy | [`02_Policies/POL-003_Backup_and_DR.md`](02_Policies/POL-003_Backup_and_DR.md) | `TBD` | 0.1.0 | Your Name | 2026-11-23 |
| **POL-004** | Logging, Monitoring & Incident Response Policy | [`02_Policies/POL-004_Logging_and_IR.md`](02_Policies/POL-004_Logging_and_IR.md) | `TBD` | 0.1.0 | Your Name | 2026-11-23 |


| Doc ID | Title | File | Status | Version | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- |


---

## 📐 Technical Standards (`STD`)

Specific configurations, conventions, and baselines defining *how* policies are implemented (`03_Standards/`).

| Doc ID | Title | File | Status | Version | Owner | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **STD-001** | Host, Container & IP Naming Conventions | [`STD-001_Naming_Conventions.md`](03_Standards/STD-001_Naming_Conventions.md) | `Approved` | 1.1.1 | Your Name | 2026-12-02 |
| **STD-002** | Internal PKI & TLS Certificate Standard | [`03_Standards/STD-002_Internal_PKI.md`](03_Standards/STD-002_Internal_PKI.md) | `TBD` | 0.1.0 | Your Name | 2026-11-23 |
| **STD-003** | Proxmox VM/LXC Hardening & Resource Tagging | [`03_Standards/STD-003_Proxmox_Hardening.md`](03_Standards/STD-003_Proxmox_Hardening.md) | `TBD` | 0.1.0 | Your Name | 2026-11-23 |
| **STD-004** | Git Hygiene & Secret Sanitization Standard | [`03_Standards/STD-004_Git_Sanitization.md`](03_Standards/STD-004_Git_Sanitization.md) | `TBD` | 0.1.0 | Your Name | 2026-11-23 |

| Doc ID | Title | File | Status | Version | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **STD-001** | Host, Container, VLAN & IP Addressing Standard | [03_Standards/STD-001_Name_Convention.md](03_Standards/STD-001_Name_Convention.md) | Approved | 1.1.1 | 2026-12-02 |


---

## 🛠️ Operational Runbooks (`RUN`)

Step-by-step procedures for maintenance, recovery, and incident handling (`04_Operations/`).

| Doc ID | Title | File | Status | Version | Owner | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **RUN-001** | Proxmox VE Bare-Metal Baseline | [`RUN-001_Proxmox_VE.md`](04_Operations/Baseline/RUN-001_Proxmox_VE.md) | `Approved` | 1.1.0 | Your Name | 2026-12-10 |
| **RUN-002** | Primary-to-Standby Edge Failover Procedure | [`04_Operations/RUN-002_Edge_Failover.md`](04_Operations/RUN-002_Edge_Failover.md) | `TBD` | 0.1.0 | Your Name | 2026-11-23 |
| **RUN-003** | Internal Root/Intermediate CA Rotation | [`04_Operations/RUN-003_PKI_Rotation.md`](04_Operations/RUN-003_PKI_Rotation.md) | `TBD` | 0.1.0 | Your Name | 2026-11-23 |

| Doc ID | Title | File | Status | Version | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **RUN-000** | {Service Name} Service Runbook | [04_Operations/Runbook/RUN_Template.md](04_Operations/Runbook/RUN_Template.md) | Draft | 0.1.0 | 2026-12-01 |
| **RUN-001** | Proxmox VE Bare-Metal Installation & Host Hardening Runbook | [04_Operations/Baseline/RUN-001_Proxmox_VE.md](04_Operations/Baseline/RUN-001_Proxmox_VE.md) | Active | 1.0.0 | 2026-12-03 |
| **RUN-002** | Ubuntu Installation & Host Hardening Runbook | [04_Operations/Baseline/RUN-002_Ubuntu.md](04_Operations/Baseline/RUN-002_Ubuntu.md) | Active | 1.0.0 | 2026-12-03 |
| **RUN-003** | PI-HOLE Micro-service Operational Runbook | [04_Operations/Runbook/services/pihole/RUN-003_pihole.md](04_Operations/Runbook/services/pihole/RUN-003_pihole.md) | Active | 1.0.0 | 2026-12-29 |
| **RUN-004** | NPM Micro-Service Operational Runbook | [04_Operations/Runbook/services/npm/RUN-004_npm.md](04_Operations/Runbook/services/npm/RUN-004_npm.md) | Active | 1.0.0 | 2026-12-29 |
| **RUN-005** | VAULTWARDEN Micro-service Operational Runbook | [04_Operations/Runbook/services/vaultwarden/RUN-005_vaultwarden.md](04_Operations/Runbook/services/vaultwarden/RUN-005_vaultwarden.md) | Active | 1.0.0 | 2026-12-29 |
| **RUN-006** | TAILSCALE Micro-service Operational Runbook | [04_Operations/Runbook/services/tailscale/RUN-006_tailscale.md](04_Operations/Runbook/services/tailscale/RUN-006_tailscale.md) | Active | 1.0.0 | 2026-12-29 |
| **RUN-007** | System & GRC Baseline Capture Runbook | [04_Operations/Baseline/RUN-007_Baseline_Capture.md](04_Operations/Baseline/RUN-007_Baseline_Capture.md) | Active | 1.0.0 | 2026-12-28 |


---

## 📖 Technical Manuals & Reference (`MAN`)

Deep-dive architectural guides, OS internals, and command references (`04_Operations/Man_Pages/`).

| Doc ID | Title | File | Status | Version | Owner | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **MAN-001** | Understand Linux / Ubuntu | [`Linux_Ubuntu_Man.md`](04_Operations/Man_Pages/Linux_Ubuntu_Man.md) | `Approved` | 1.0.0 | Your Name | 2026-11-30 |
| **MAN-002** | Proxmox VE Hypervisor & Storage Internals | [`04_Operations/Man_Pages/Proxmox_VE.md`](04_Operations/Man_Pages/Proxmox_VE.md) | `TBD` | 0.1.0 | Your Name | 2026-11-30 |
| **MAN-003** | Tailscale Mesh & ZTNA Mechanics | [`04_Operations/Man_Pages/Tailscale_ZTNA.md`](04_Operations/Man_Pages/Tailscale_ZTNA.md) | `TBD` | 0.1.0 | Your Name | 2026-11-30 |

| Doc ID | Title | File | Status | Version | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **MAN-001** | Understand Linux / Ubuntu | [04_Operations/Man_Pages/Linux_Ubuntu_Man.md](04_Operations/Man_Pages/Linux_Ubuntu_Man.md) | Approved | 1.0.0 | 2026-11-24 |


---

## 🏛️ Architecture Decision Records (`ADR`)

Lightweight logs capturing *why* major technical choices were made (`05_Change_Management/`).

| Doc ID | Title | File | Status | Version | Owner | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **ADR-001** | Foundational Hardware Acquisition & Segmented Plane Architecture | [`ADR-001_Foundation_Acquisition.md`](05_Change_Management/ADR-001_Foundation_Acquisition.md) | `Approved` | 1.0.0 | Your Name | 2026-11-23 |
| **ADR-002** | Physical Separation of Control Plane (Node 1) and SIEM/Data (Node 2) | [`05_Change_Management/ADR-002_Plane_Separation.md`](05_Change_Management/ADR-002_Plane_Separation.md) | `TBD` | 1.0.0 | Your Name | 2026-11-23 |
| **ADR-003** | Private PKI (`*.{lab}.internal`) with Nginx Proxy Manager | [`05_Change_Management/ADR-003_Internal_PKI_NPM.md`](05_Change_Management/ADR-003_Internal_PKI_NPM.md) | `TBD` | 1.0.0 | Your Name | 2026-11-23 |

| Doc ID | Title | File | Status | Version | Last Reviewed |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **ADR-000** | Architecture Decision Record Template | [05_Change_Management/ADR_Template.md](05_Change_Management/ADR_Template.md) | Draft | 0.1.0 | 2026-11-24 |
| **ADR-001** | Foundational Hardware Acquisition & Segmented Plane Architecture | [05_Change_Management/ADR-001_Foundation_Acquisition.md](05_Change_Management/ADR-001_Foundation_Acquisition.md) | Approved | 1.0.0 | 2026-11-30 |


---

## 🏷️ Document Lifecycle & Prefix Legend


* **Statuses:**
  * `TBD` - Planned placeholder; not yet started
  * `Draft` — Initial outline or work-in-progress; not yet enforced.
  * `Review` — Complete and undergoing validation against lab implementation.
  * `Approved` — Active baseline enforced in production homelab.
  * `Deprecated` — Superseded by a newer document or architectural change.
---

### Category & Prefix Lookup Table

| Prefix | YAML `category:` | Primary Tag | Folder Location | Purpose & Scope |
| :--- | :--- | :--- | :--- | :--- |
| **`GRC`** | `governance` | `governance` | `GRC/` | Root charters, master registry, roadmaps, and threat models. |
| **`POL`** | `policy` | `policy` | `GRC/02_Policies/` | Mandatory rules defining *what* is required or prohibited. |
| **`STD`** | `standard` | `standard` | `GRC/03_Standards/` | Specific technical baselines defining *how* policies are met. |
| **`RUN`** | `operations` | `runbook` | `GRC/04_Operations/Baseline/`<br/>`GRC/04_Operations/Services/`<br/>`GRC/04_Operations/Disaster_Recovery/` | Strict, step-by-step execution checklists for Day-0 hardening, Day-1 deployments, and Day-2 recovery. |
| **`MAN`** | `reference` | `manual` | `GRC/04_Operations/Man_Pages/` | Deep-dive technical guides, OS internals, and command cheat sheets. |
| **`ADR`** | `architecture` | `adr` | `GRC/05_Change_Management/` | Architectural Decision Records capturing context, choices, and trade-offs. |
| **`WS`** | `implementation` | `workstream` | `Implementation/` | Phased build logs, deployment verification, and "Done" criteria. |
| **`AU** | `automation` | `automation` | `Automation/` | Detailed Runbooks for automation configurations |
| **`TPL`** | `template` | `template` | `GRC/` *(or respective subfolder)* | Reusable blank skeletons for new ADRs, Runbooks, and Policies. |

---

## 🏷️ Tagging Taxonomy & Metadata Standard

All Markdown documents use YAML frontmatter with **3–5 lowercase `kebab-case` tags** (`tags: [tag-one, tag-two]`) to enable cross-folder filtering across `GRC/` and `Implementation/`.

| Dimension | Approved Tags |
| :--- | :--- |
| **Document Type** | `governance`, `policy`, `standard`, `runbook`, `manual`, `adr`, `workstream`, `template`, `automation` |
| **Infrastructure & Nodes** | `node-1`, `node-2`, `node-3`, `node-4`, `node-5`, `proxmox`, `ubuntu`, `kali`, `lxc`, `vm`, `docker` |
| **Core Services** | `tailscale`, `pihole`, `npm`, `vaultwarden`, `ansible`, `wazuh`, `pbs`, `restic`, `nextcloud`, `immich`, `kuma`, `homepage`, `ha`, `ollama`, `sdxl` |
| **Security & GRC** | `ztna`, `pki`, `iam`, `backup`, `hardening`, `siem`, `failover`, `sovereignty`, `baseline` |

> **Tagging Rule:** Do not use `#` prefixes or spaces inside YAML tag arrays. Add new service tags here as new capabilities are introduced.
> **Formula:** Whenever you create a file, just fill in 3 to 5 tags:
> [doc-type, node-or-platform, service-or-tech, security-domain]
