---
doc_id: "GRC-001"
title: "Roadmap & Delivery Backlog"
category: governance
status: Approved
version: 1.0.0
created: 2026-11-23
last_reviewed: 2026-12-10
tags: [grc, roadmap, backlog, workstreams]
---

# 🗺️ Roadmap & Delivery Backlog

This homelab uses an iterative **Now / Next / Later** delivery model rather than a rigid linear schedule. Capabilities are built as end-to-end vertical slices—standing up hardware, deploying the service, hardening security controls, and documenting the state before moving on.

> **Reprioritization Rule:** Any significant scope change or backlog bump (e.g., pulling an item forward or deferring a node) should be logged as a lightweight Architecture Decision Record (`ADR`) in `05_Change_Management/`.

---

## Workstream Overview

### 🟢 Now (Active Workstreams — WIP Limit: 2)

*Work currently in progress across governance and foundational infrastructure.*

- [ ] **Node 1 Hypervisor Base**
  - **Why it matters:** Complete hardware prep, BIOS tuning, and Proxmox VE installation on the **Node-01-Hardware**.
  - **Related ADR/WS:** [WS_001](../Implementation/WS_001_Proxmox_Baseline.md)
  - **Priority:** Now
  - **Date Added:** 2026-11-23
  - **Date Started:** 2026-11-23
  - **Date Completed:** 
  - **Notes / Dependencies:** 
<br>

- [ ] **Primary Edge Plane**
  - **Why it matters:** Establish the Zero Trust network and DNS baseline for the entire homelab.
  - **Related ADR/WS:** [[WS-002]],[[WS--003]],[[WS-004]]
  - **Priority:** Now
  - **Date Added:** 2026-11-23
  - **Date Started:** 2026-12-10
  - **Date Completed:** 
  - **Notes / Dependencies:** Generate runbook templates for edge services to include Tailscale subnet/exit node, Pi-hole DNS, Nginx Proxy Manager, and internal PKI.

---

### 🟡 Up Next (Queued Workstreams)

*Validated priorities ready to pull once active items stabilize.*

- [ ] **Core Operations (`LXC 101`)**
  - **Why it matters:** Stand up critical control-plane services for credentials, automation, and identity.
  - **Related ADR/WS:** TBD
  - **Priority:** Next
  - **Date Added:** 2026-11-23
  - **Date Started:** 
  - **Date Completed:** 
  - **Notes / Dependencies:** Vaultwarden, Ansible, Uptime Kuma, and SSO provider *(Note: Nextcloud scheduled for Node 2 per control/data plane separation)*.

---

### 🔵 Later (Backlog & Future Capabilities)

*Planned expansions to be scoped and pulled incrementally.*

- [ ] **TEMPLATE**
  - **Why it matters:** Why?
  - **Related ADR/WS:** TBD
  - **Priority:** Later
  - **Date Added:** 2026-11-23
  - **Date Started:** 
  - **Date Completed:** 
  - **Notes / Dependencies:** 

- [ ] **Node 2 Compute & Security Plane**
  - **Why it matters:** Dedicated compute for security telemetry and heavy storage applications.
  - **Related ADR/WS:** TBD
  - **Priority:** Later
  - **Date Added:** 2026-11-23
  - **Date Started:** 
  - **Date Completed:** 
  - **Notes / Dependencies:** Wazuh SIEM (`VM 200`), Nextcloud & Immich (`VM 201`), Restic.

- [ ] **3-2-1 Backup Pipeline**
  - **Why it matters:** Ensure automated disaster recovery and zero-knowledge off-site resilience.
  - **Related ADR/WS:** TBD
  - **Priority:** Later
  - **Date Added:** 2026-11-23
  - **Date Started:** 
  - **Date Completed:** 
  - **Notes / Dependencies:** Client-side encryption before sending to PBS; double-encapsulated encryption when synced to cloud storage (Encrypted-Cloud-Storage via Rclone).

- [ ] **High Availability Edge Failover (`LXC 203`)**
  - **Why it matters:** Eliminate single-point-of-failure on network ingress and DNS resolution.
  - **Related ADR/WS:** TBD
  - **Priority:** Later
  - **Date Added:** 2026-11-23
  - **Date Started:** 
  - **Date Completed:** 
  - **Notes / Dependencies:** Standby Tailscale, Pi-hole, and NPM container on Node 2.

- [ ] **Local AI & Compute Node (Node 3)**
  - **Why it matters:** Maintain strict data sovereignty for local LLM inference and automation.
  - **Related ADR/WS:** TBD
  - **Priority:** Later
  - **Date Added:** 2026-11-24
  - **Date Started:** 
  - **Date Completed:** 
  - **Notes / Dependencies:** Identify models, deterministic guardrails, and workflow automations on Node-03-Hardware.


- [ ] **Baseline Automation Script**
  - **Why it matters:** Automate / Standardize how baseline images are taken and stored. The script can quickly run typical baseline readings and output to a file.
  - **Related ADR/WS:** TBD
  - **Priority:** Later
  - **Date Added:** 2026-12-10
  - **Date Started:** 
  - **Date Completed:** 
  - **Notes / Dependencies:** have a basic script ready as a .ignore. 

- [ ] **.githooks/**
  - **Why it matters:** Pre-commit/push scans. Data Validate repo.
  - **Related ADR/WS:** TBD
  - **Priority:** Later
  - **Date Added:** 2026-12-24
  - **Date Started:** 
  - **Date Completed:** 
  - **Notes / Dependencies:**
  ```bash
  #!/bin/sh
  # regex validates conventional commit <type>(<scope>): <description> format
  MSG=$(head -n 1 "$1")
  PATTERN="^(feat|fix|docs|style|refactor|perf|test|build|ci|chore|revert)(\([a-z0-9-]+\))?: .+"
  if ! echo "$MSG" | grep -Eq "$PATTERN"; then
    echo "❌ Commit message must match: <type>(<scope>): <description>"
    exit 1
  fi

  ```
---

## ✅ Completed Workstreams

* [x] **2026-11-23:** Defined Zero Trust architectural topology and control plane separation (`GRC-000`, `GRC-001`). *(Example)*

* [x] **2026-12-10:** Finalize root `README.md`, Master Document Registry (`GRC-000`, `GRC-001`, `ADR-001`), and sanitized directory scaffolding.
