---
doc_id: WS-002
title: "Edge Services"
category: implementation
status: Approved
version: 0.1.0
created: 2026-12-10
last_reviewed: 2026-12-10
tags: [workstream, node-1, pihole, tailscale, ztna, npm]
---

# WS-002: Edge Services — REF: ADR-001, STD-001

> **Status:** Active | **Node(s):** Node 1 | **Started:** 2026-12-10 | **Completed:** YYYY-MM-DD

## 1. Overview & Scope

* **Purpose:** Establish the initial Edge Services VM on Node 1 to host critical perimeter networking services, including Pi-hole, Nginx Proxy Manager (NPM), and Tailscale.
* **Key Dependencies:**
  * `pve-node-01` is running and hardened (`WS-001`)
  * OS ISO / container template downloaded and verified
* **In Scope:**
  1. Base OS deployment, package updates, and baseline configuration
  2. Host and service hardening (non-root `sudo` user, disable UFW firewall rules, SSH key-only authentication)
  3. Deployment and runbook documentation for Tailscale, Pi-hole, and Nginx Proxy Manager
* **Out of Scope:** *(Explicit boundaries to prevent scope creep)*
  1. Deploying non-edge microservices (Vaultwarden, Step-CA, Nextcloud, etc.)
  2. Installing Proxmox VE on Node 2
  3. Configuring internal PKI certificates or Ansible automation playbooks
* **Deliverables:**
  * [ ] Hardened Edge Services host running Tailscale, Pi-hole, and NPM
  * [ ] Service runbooks outlining installation, configuration, and hardening steps
---

## 2. Design & Implementation

*High-level architectural approach and step-by-step execution log.*

### Implementation Plan & Build Log
1. **Step 1 — Hardware & Software Prep:** Create VM with appropriate OS and hardware specifications (cpu, ram, etc.). Static IP address, dedicated non-root admin user, and post-install config (apt update && apt upgrade)
2. **Step 2 — Install Docker:** Install Docker and respective services (`/opt/{service}`) in siloed service directories with dedicated config files.
3. **Step 3 — Post-Install & Repo Config:** run `apt update && apt upgrade -y`, and set timezone. Disable ufw and create Tailscale ACLs. Disable default accounts for services and implement secrets (.env) files for each service. 
4. **Step 4 — Smoke Test:** Authenticate guest laptop/phone onto Tailscale mesh, verify Split DNS resolution (*.lab.internal), test NPM reverse proxy routing, test snapshot/rollback, and update documentation.

---

## 3. Tests & Validation

*Evidence confirming the capability works securely and meets requirements.*

* **Verification Tests:**
  * [ ] **Functional Tests:**
    * [ ] Edge VM boots cleanly on `pve-node-01` with static LAN IP (`192.168.{vlan}.{host}`) and `qemu-guest-agent` active.
    * [ ] Local LAN device resolves `*.{lab}.internal` via Pi-hole (`:53`) to the Edge VM's LAN IP (`192.168.{vlan}.{host}`).
    * [ ] Remote client (on cellular/external Wi-Fi) connects to Tailscale mesh, resolves `*.{lab}.internal` via Split DNS to `100.x.y.z`, and reaches NPM (`:443`).
    * [ ] NPM reverse-proxies test subdomain cleanly to a target backend over HTTPS.
    * [ ] Proxmox snapshot and rollback test completes without service degradation.
  * [ ] **Security Tests:**
    * [ ] SSH as `root` from laptop is denied (`Permission denied`).
    * [ ] SSH with password (`-o PubkeyAuthentication=no`) is denied (`Permission denied`).
    * [ ] SSH with key as non-root `{admin-user}` succeeds (`Accepted`).
    * [ ] `ufw status` inside Edge VM shows `inactive` (firewall centralized at `pve-firewall`), while `pve-firewall` enforces default `DROP` inbound with only authorized ports (`:22`, `:53`, `:80`, `:443`, `:81`) allowed from permitted VLANs.
    * [ ] Tailscale ACLs restrict `tag:homelab-client` to `:53`, `:80`, and `:443` while blocking unauthorized access to admin ports (`:22`, `:81`).
    * [ ] `sysctl net.ipv4.ip_forward` returns `0` (confirming Edge VM does not route raw Layer 3 packets into internal VLANs).
    * [ ] `sudo ss -tulpn` confirms only expected services (`sshd`, `pihole-FTL`, Docker/NPM proxies) are listening.
* **Definition of Done (DoD):**
  * [ ] Edge VM deployed, hardened, and surviving a clean reboot with all Docker containers (`auto-restart`) and Tailscale coming up automatically.
  * [ ] Service runbooks (`RUN-002` through `RUN-005`) committed with all IPs, hostnames, and `.env` secrets sanitized.
  * [ ] `GRC-000` (Master Registry) and `GRC-001` (Roadmap) updated, and `WS-002` moved to `Implementation/Completed/`.


---

## 4. Security & Recovery

* **Threat Assessment:** Exposes VM ports (`80/tcp`, `81/tcp`, `443/tcp`, `41641/udp`), SSH (`22/tcp`), and DNS (`53/tcp` & `53/udp`) on the local LAN segment; misconfigured firewall rules could lock out administrative access or block bridged guest (`vmbr0`) networking.
* **Threat Mitigation:**
  * Strictly isolated to Service VLAN (zero WAN port forwarding on Perimeter-Gateway).
  * Root SSH and password authentication disabled; key-based auth enforced
  * Host `pve-firewall` used instead of `ufw` to preserve Linux bridge packet forwarding safely.
  * Test non-root admin user account can still operate with root privileges without access to root account.
* **Rollback / Recovery Plan:**
  * Keep physical monitor/keyboard access on Node 1 during initial firewall activation (`pve-firewall` can be instantly disabled via local console with `pve-firewall stop` if locked out).
  * Once baseline created, create snapshot. Once PBS is running, create off-site back up and validate back up viability through sandbox vm.

---

## 5. Results & Deviations

*Capture real-world lessons learned once implementation is complete.*

* **Deviations from Plan:** *(Fill in after build)*
* **Lessons Learned:** *(Fill in after build — e.g., systemd-resolved port 53 conflicts, split DNS behavior)*
* **Downstream Impact:** *(Fill in after build — confirms Edge Plane readiness for Core Operations)*
