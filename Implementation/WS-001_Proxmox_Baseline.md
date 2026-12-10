---
doc_id: WS-001
title: "Proxmox VE Baseline"
category: implementation
status: Draft
version: 0.1.0
created: 2026-12-01
last_reviewed: 2026-12-01
tags: [workstream, node-1, proxmox, baseline]
---

# WS-001: Proxmox VE Baseline — ADR-001

> **Status:** Active | **Node(s):** Node 1 | **Started:** 2026-12-01 | **Completed:** YYYY-MM-DD

## 1. Overview & Scope

* **Purpose:** What problem, capability, or learning goal does this workstream address?
  Initial OS installation and hardware testing. This will standardize configuration management for devices and create a baseline prior to any app installation.

* **Key Dependencies:** Prerequisites (hardware, DNS, firewall rules, upstream workstreams) required before starting.
  Mini PC & Dell have been cleaned and SSDs swaped
  Boot Drive / ISO created

* **In Scope:**
  1. Last minute hardware install 
  2. Proxmox boot and runbook documentation 
  3. Hardening & testing (Host, LXC, & VM)
* **Out of Scope:** *(Explicit boundaries to prevent scope creep)*
  1. Install microservices (pihole, tailscale, npm, etc.)
  2. Crea
  3. 
* **Deliverables:**
  * [ ] Generate Proxmox_Baseline.md - The runbook that outlines proper installation and hardening, creation / destruction of LXCs & VMs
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
  * [ ] Functional test
    * [ ] via Node hooked up to monitor, login as `user`
    * [ ] via Laptop, login through webUI
    * [ ] Create a LXC & VM
      * [ ] Given 1 CPU, 1GB RAM - run functional test
  * [ ] Security test
    * [ ] via Laptop, SSH as `root` (denied)
    * [ ] via Laptop, SSH as `user` (accepted)
    * [ ] `sudo ufw status verbose` - Deny all, Allow tcp/22
    * [ ] `sudo ss -tulpn` - port 22 & 80
* **Definition of Done (DoD):**
  * [ ] Host deployed, hardened, and surviving a reboot
  * [ ] Sensitive values parameterized/sanitized before Git commit
  * [ ] `GRC-001` (Roadmap) updated`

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












---
doc_id: WS-001
title: "Proxmox VE Baseline"
category: implementation
status: Draft
version: 0.1.0
created: 2026-12-01
last_reviewed: 2026-12-01
tags: [workstream, node-1, proxmox, baseline]
---

# WS-001: Proxmox VE Baseline — ADR-001

> **Status:** Active | **Node(s):** Node 1 (Node-01-Hardware) | **Started:** 2026-12-01 | **Completed:** YYYY-MM-DD

## 1. Overview & Scope

* **Purpose:** Perform initial Proxmox VE bare-metal installation, BIOS/hardware validation, and host security hardening on Node 1 to establish a repeatable hypervisor baseline before deploying microservices.
* **Key Dependencies:**
  * Node 1 (Node-01-Hardware) cleaned, thermal-checked, and NVMe SSD seated.
  * Proxmox VE ISO flashed onto Ventoy / bootable USB drive.
  * Static IP reservation assigned on Perimeter-Gateway for Node 1.
* **In Scope:**
  1. Final BIOS configuration (VT-x/VT-d virtualization, Secure Boot disabled, AC Power Recovery on).
  2. Bare-metal Proxmox VE installation and repository switching (`pve-no-subscription`).
  3. Host hardening (non-root `sudo` admin user, SSH key-only auth, `pve-firewall`, `fail2ban`).
  4. Smoke-testing guest lifecycle (creating, testing, snapshotting, and destroying a test LXC and VM).
  5. Documenting the repeatable procedure in `GRC/04_Operations/Baseline/Proxmox_VE.md`.
* **Out of Scope:** *(Explicit boundaries to prevent scope creep)*
  1. Installing production microservices (Pi-hole, Tailscale, NPM, Vaultwarden).
  2. Configuring Node 2 (Node-02-Hardware) or Proxmox Backup Server (PBS).
  3. Setting up internal PKI certificates (`*.{lab}.internal`) or Ansible automation.
* **Deliverables:**
  * [ ] `GRC/04_Operations/Baseline/Proxmox_VE.md` — Repeatable runbook for Proxmox install, hardening, and LXC/VM lifecycle testing.
  * [ ] `GRC-000` (Master Registry) updated with `Proxmox_VE.md` runbook status.

---

## 2. Design & Implementation

*High-level architectural approach and step-by-step execution log.*

### Implementation Plan & Build Log
1. **Step 1 — Hardware & BIOS Prep:** Boot Node-01-Hardware into UEFI/BIOS; enable Intel Virtualization (`VT-x` / `VT-d`), disable Secure Boot, set **Restore on AC Power Loss** to `Power On`, and boot from Ventoy USB.
2. **Step 2 — Bare-Metal OS Install:** Install Proxmox VE on the 256 GB NVMe (`ext4` or `ZFS` single-disk), configure static management IP, gateway (Perimeter-Gateway), and local DNS.
3. **Step 3 — Post-Install & Repo Config:** Disable the paid `pve-enterprise` repository, enable `pve-no-subscription`, run `apt update && apt full-upgrade -y`, and set timezone.
4. **Step 4 — Host Hardening:** Create a dedicated non-root admin user with `sudo`, copy workstation SSH key, disable root/password login in `/etc/ssh/sshd_config`, install `fail2ban`, and enable Proxmox's native `pve-firewall` (allowing only `22/tcp` and `8006/tcp` from LAN).
5. **Step 5 — Guest Lifecycle Smoke Test:** Download an Ubuntu Server LXC template and ISO; spin up 1 test LXC and 1 test VM (`1 vCPU, 1 GB RAM`), verify network connectivity, test snapshot/rollback, and cleanly destroy both test guests.

---

## 3. Tests & Validation

*Evidence confirming the capability works securely and meets requirements.*

* **Verification Tests:**
  * [ ] **Functional Tests:**
    * [ ] Physical console login works with dedicated non-root admin user.
    * [ ] Remote login from laptop succeeds via Proxmox Web UI (`https://{node1-ip}:8006`).
    * [ ] Test LXC (`1 vCPU, 1 GB RAM`) boots, pulls an IP, and pings gateway cleanly.
    * [ ] Test Ubuntu VM (`1 vCPU, 1 GB RAM`) boots, completes `RUN-001` baseline check, and cleanly destroys.
  * [ ] **Security Tests:**
    * [ ] SSH as `root` from laptop is denied (`Permission denied`).
    * [ ] SSH with password (`-o PubkeyAuthentication=no`) is denied (`Permission denied`).
    * [ ] SSH with key as non-root `user` succeeds (`Accepted`).
    * [ ] `pve-firewall status` shows `Status: enabled/running` with default `DROP` inbound policy and only `22/tcp` + `8006/tcp` allowed.
    * [ ] `sudo ss -tulpn` confirms only expected services (`sshd :22`, `pveproxy :8006`, `rpcbind` if applicable) are listening.
* **Definition of Done (DoD):**
  * [ ] Node 1 deployed, hardened, and surviving a clean power-cycle reboot (auto-boot test).
  * [ ] `Proxmox_VE.md` runbook committed with all IPs/hostnames sanitized.
  * [ ] `GRC-001` (Roadmap) updated and `WS-001` moved to `Implementation/Completed/`.

---

## 4. Security & Recovery

* **Threat Assessment:** Exposes Proxmox Web UI (`8006/tcp`) and SSH (`22/tcp`) on the local LAN segment; misconfigured firewall rules could lock out administrative access or block bridged guest (`vmbr0`) networking.
* **Threat Mitigation:**
  * Strictly isolated to LAN/Management VLAN (zero WAN port forwarding on Perimeter-Gateway).
  * Root SSH and password authentication disabled; key-based auth + `fail2ban` enforced.
  * Native `pve-firewall` used instead of `ufw` to preserve Linux bridge packet forwarding safely.
  * Test guests configured as **unprivileged LXCs** by default to prevent container breakout to host root.
* **Rollback / Recovery Plan:**
  * Keep physical monitor/keyboard access on Node 1 during initial firewall activation (`pve-firewall` can be instantly disabled via local console with `pve-firewall stop` if locked out).
  * Because no production workloads exist yet in `WS-001`, catastrophic OS misconfiguration can be resolved in <15 minutes via clean Ventoy USB reinstall.

---

## 5. Results & Deviations

*Capture real-world lessons learned once implementation is complete.*

* **Deviations from Plan:** *(Fill in after build)*
* **Lessons Learned:** *(Fill in after build — e.g., Node-01-Hardware BIOS quirks, NIC driver notes)*
* **Downstream Impact:** *(Fill in after build — confirms Node 1 readiness for `WS-002` Edge Deployment)*
