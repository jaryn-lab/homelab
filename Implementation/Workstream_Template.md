---
doc_id: WS-000
title: "Workstream Template"
category: implementation
status: Draft
version: 0.1.0
created: 2026-11-24
last_reviewed: 2026-11-24
tags: [template, workstream]
---

# WS-###: [Workstream Title] — [Related ADR / GRC Ref]

> **Status:** Active | **Node(s):** Node 1 | **Started:** YYYY-MM-DD | **Completed:** YYYY-MM-DD

## 1. Overview & Scope

* **Purpose:** What problem, capability, or learning goal does this workstream address?
* **Key Dependencies:** Prerequisites (hardware, DNS, firewall rules, upstream workstreams) required before starting.
* **In Scope:**
  1. 
  2. 
  3. 
* **Out of Scope:** *(Explicit boundaries to prevent scope creep)*
  1. 
  2. 
  3. 
* **Deliverables:**
  * [ ] Concrete artifact, running service, or configuration file
  * [ ] Associated Standard/ADR/Runbook updated in `GRC/`

---

## 2. Design & Implementation

*High-level architectural approach and step-by-step execution log.*

### Architecture / Topology Diagram
```mermaid
flowchart LR
    %% Replace or delete if not needed for this workstream
    A[Component A] --> B[Component B]
```

### Implementation Plan & Build Log
1. **Step 1:** 
2. **Step 2:** 
3. **Step 3:** 

---

## 3. Tests & Validation

*Evidence confirming the capability works securely and meets requirements.*

* **Verification Tests:**
  * [ ] Functional test (e.g., service responds over HTTPS via `*.{lab}.internal`)
  * [ ] Security test (e.g., unauthenticated access blocked; non-root user enforced)
* **Definition of Done (DoD):**
  * [ ] Service deployed, hardened, and surviving a host reboot
  * [ ] Sensitive values parameterized/sanitized before Git commit
  * [ ] `GRC-001` (Roadmap) updated and workstream moved to `completed/`

---

## 4. Security & Recovery

* **Threat Assessment:** What new attack vectors, exposed ports, or blast radius does this introduce?
* **Threat Mitigation:** Controls applied (e.g., Tailscale ACLs, unprivileged LXC, least-privilege SSH, firewall rules).
* **Rollback / Recovery Plan:** How to cleanly undo changes or restore state if deployment fails (e.g., Proxmox ZFS snapshot rollback, config backup).

---

## 5. Results & Deviations

*Capture real-world lessons learned once implementation is complete.*

* **Deviations from Plan:** What changed during execution and why? *(Link an `ADR` if architectural)*
* **Lessons Learned:** Gotchas, hardware quirks, or troubleshooting notes for future reference.
* **Downstream Impact:** How does this affect upcoming workstreams?
