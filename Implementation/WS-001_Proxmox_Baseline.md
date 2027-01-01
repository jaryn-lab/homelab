---
doc_id: WS-001
title: "Proxmox VE Baseline"
category: implementation
status: Approved
version: 1.0.0
created: 2026-12-01
last_reviewed: 2026-12-31
tags: [workstream, node-1, proxmox, baseline]
---

# WS-001: Proxmox VE Baseline — ADR-001

> **Status:** Active | **Node(s):** Node 1 (Node-01-Hardware) | **Started:** 2026-12-01 | **Completed:** 2026-12-30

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
  * [x] `GRC/04_Operations/Baseline/Proxmox_VE.md` — Repeatable runbook for Proxmox install, hardening, and LXC/VM lifecycle testing.
  * [x] `GRC-000` (Master Registry) updated with `Proxmox_VE.md` runbook status.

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
  * [x] **Functional Tests:**
    * [x] Physical console login works with dedicated non-root admin user.
    * [x] Remote login from laptop succeeds via Proxmox Web UI (`https://{node1-ip}:8006`).
    * [x] Test LXC (`1 vCPU, 1 GB RAM`) boots, pulls an IP, and pings gateway cleanly.
    * [x] Test Ubuntu VM (`1 vCPU, 1 GB RAM`) boots, completes `RUN-001` baseline check, and cleanly destroys.
  * [x] **Security Tests:**
    * [x] SSH as `root` from laptop is denied (`Permission denied`).
    * [x] SSH with password (`-o PubkeyAuthentication=no`) is denied (`Permission denied`).
    * [x] SSH with key as non-root `user` succeeds (`Accepted`).
    * [x] `pve-firewall status` shows `Status: enabled/running` with default `DROP` inbound policy and only `22/tcp` + `8006/tcp` allowed.
    * [x] `sudo ss -tulpn` confirms only expected services (`sshd :22`, `pveproxy :8006`, `rpcbind` if applicable) are listening.
* **Definition of Done (DoD):**
  * [x] Node 1 deployed, hardened, and surviving a clean power-cycle reboot (auto-boot test).
  * [x] `Proxmox_VE.md` runbook committed with all IPs/hostnames sanitized.
  * [x] `GRC-001` (Roadmap) updated and `WS-001` moved to `Implementation/Completed/`.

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

- **Deviations from Plan:**
  - **SSH Hardening via Drop-In Config:** Rather than modifying `/etc/ssh/sshd_config` directly, implemented `/etc/ssh/sshd_config.d/00-ssh-baseline.conf` (`PermitRootLogin no`, `PasswordAuthentication no`, `MaxAuthTries 3`, `AddressFamily inet`) so custom baselines load first without creating package-upgrade merge conflicts.
  - **Minimized Default Service Footprint:** Disabled non-applicable storage and multi-node daemons (`rpcbind`, `nfs-blkmap`, `multipathd`, `zfs-zed`, `pve-ha-crm`, `pve-ha-lrm`) to eliminate unused listening ports (`111/tcp+udp`) on a standalone `ext4`/`local-lvm` node.
  - **Concurrent Governance Standardization (`STD-001`):** Formalized `STD-001_Name_Convention.md` alongside the `WS-001` baseline execution (though not explicitly listed in initial deliverables) to enforce consistent host naming (`pve-node-01`), FQDN patterns (`*.{lab}.internal`), and VLAN/IP placeholder schemas across `RUN-001` and downstream workstreams.

- **Lessons Learned:**
  - **`ext4` (`local` / `local-lvm`) vs. `ZFS` (`local-zfs`):** `ext4` + LVM-Thin is a lightweight, low-RAM local filesystem ideal for single-drive consumer NVMe nodes, whereas `ZFS` is a RAM-intensive, self-healing software RAID filesystem designed for multi-drive redundancy and silent data-corruption protection.
  - **Repository Configuration (Proxmox VE 9 / Debian 13 `trixie`):**
    - Proxmox 9 uses `DEB822` `.sources` files under `/etc/apt/sources.list.d/` rather than legacy `.list` files.
    - Enabled `pve-no-subscription` (`http://proxmox.com`) via Web UI (**Node → Updates → Repositories**) and configured `debian.sources`:
      ```bash
      cat <<EOF > /etc/apt/sources.list.d/debian.sources
      Types: deb
      URIs: http://debian.org
      Suites: trixie trixie-updates
      Components: main contrib non-free-firmware
      Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg

      Types: deb
      URIs: http://debian.org
      Suites: trixie-security
      Components: main contrib non-free-firmware
      Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg
      EOF
      ```
  - **Subscription Nag Removal:** Must be re-applied after major `proxmox-widget-toolkit` updates:
    ```bash
    sed -i '/.*data\.status.*active/{s/!//; s/active/NoMoreNagging/}' /usr/share/javascript/proxmox-widget-toolkit/proxmoxlib.js && systemctl restart pveproxy
    ```
  - **Web UI Permissions for Non-Root Admin (`@pam`):**
    - Creating a Linux `sudo` user via CLI (`adduser` / `usermod -aG sudo`) grants SSH/CLI access only; Web UI access must be explicitly mapped:
      1. Log in as `root@pam` in Web UI.
      2. **Datacenter → Permissions → Users → Add:** Create `{admin-user}` under the `pam` realm (binds to Linux user credentials).
      3. **Datacenter → Permissions → Add → User Permission:** Select Path `/`, User `{admin-user}@pam`, and Role `Administrator`.
  - **Storage Layout & ZFS Daemon Behavior:**
    - Single-drive `ext4` installs split storage into `local` (ISOs, CT templates, backups) and `local-lvm` (LVM-Thin block storage for VM/LXC disks).
    - `zfs-zed.service` starts by default on all Proxmox installs even when `zpool status` returns `no pools available`.
  - **Baseline Listening Ports Audit (`sudo ss -tulpn`):**

    | Port / Proto | Process | Bind Address | Baseline Status | Purpose & Security Notes |
    | :--- | :--- | :--- | :--- | :--- |
    | `22/tcp` | `sshd` | `192.168.{vlan}.Y` | **Required (External)** | Administrative SSH (key-only, `PermitRootLogin no`, IPv4-only, firewall-restricted). |
    | `8006/tcp` | `pveproxy` | `0.0.0.0` / `[::]` | **Required (External)** | Proxmox Web UI & API (restricted via `pve-firewall` to Management VLAN / Tailscale). |
    | `85/tcp` | `pvedaemon` | `127.0.0.1` | **Required (Local)** | Internal privileged API worker daemon (loopback only). |
    | `3128/tcp` | `spiceproxy` | `127.0.0.1` | **Required (Local)** | SPICE console proxy (loopback only). |
    | `25/tcp` | `master` (Postfix) | `127.0.0.1` | **Required (Local)** | Local mail relay for `cron` and Proxmox alert notifications (loopback only). |
    | `323/udp` | `chronyd` | `127.0.0.1` / `[::1]` | **Required (Local)** | NTP management socket (`chrony` required for PKI/TLS and SIEM log sync). |
    | `111/tcp & udp` | `rpcbind` | `0.0.0.0` / `[::]` | **Disabled (Phase 1)** | SunRPC portmapper for NFS; closed to reduce external attack surface. |

- **Downstream Impact:**
  - Confirms `pve-node-01` has a verified, minimal-attack-surface baseline ready for `WS-002` (Edge Services deployment) and establishes the exact diff required to promote `RUN-001` from `v1.0.0` to `v2.0.0`.

