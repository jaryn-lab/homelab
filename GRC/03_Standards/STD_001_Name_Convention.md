---
doc_id: STD-001
title: "Host, Container, VLAN & IP Addressing Standard"
category: standard
status: Draft
version: 0.1.0
created: 2026-11-30
last_reviewed: 2026-11-30
tags: [standard, naming, networking, proxmox, ztna]
---

# STD-001: Host, Container, VLAN & IP Addressing Standard

> **Scope:** All Physical Nodes, VMs, LXCs, VLANs, and Internal DNS Records | **Domain:** `*.{lab}.internal`
> **OPSEC & Placeholder Notice:** The IP subnets (`192.168.{vlan}.{host}`) and domain examples (`*.{lab}.internal`) documented below are sanitized reference models intended to illustrate segmentation logic. Actual production deployments utilize an isolated, non-default `10.0.0.0/8` multi-site addressing scheme maintained strictly offline.


---

## 1. VLAN & Subnet Segmentation (Perimeter-Gateway)

All internal networks use private `192.168.X.Y/24` subnets where the **second octet (`X`) matches the VLAN ID**.

| VLAN ID | Name | Subnet Pattern | Trust Level | Purpose & Devices |
| :--- | :--- | :--- | :--- | :--- |
| **VLAN 10** | `MGMT` | `192.168.10.Y/24` | **Highest (Restricted)** | Hypervisor Web UIs (`:8006`), SSH management, router admin, and Ansible controller. |
| **VLAN 20** | `INFRA` | `192.168.20.Y/24` | **High (Core Services)** | Tailscale subnet router, Pi-hole DNS, Nginx Proxy Manager, Vaultwarden, Wazuh SIEM, PBS. |
| **VLAN 30** | `APPS` | `192.168.30.Y/24` | **Medium (Workloads)** | Self-hosted user applications (Nextcloud, Immich, Local LLM / AI compute services). |
| **VLAN 40** | `TRUSTED` | `192.168.40.Y/24` | **Medium (Endpoints)** | Personal workstation, laptop, and mobile devices. |
| **VLAN 50** | `LAB_SEC` | `192.168.50.Y/24` | **Isolated (Untrusted)** | Kali Linux offensive testing box (Node 5) and vulnerable target sandboxes. *(Zero access to VLANs 10–40).* |
| **VLAN 99** | `IOT_GUEST` | `192.168.99.Y/24` | **Untrusted (WAN-Only)** | Smart home devices, TVs, and guest Wi-Fi. *(Strict client isolation).* |

---

## 2. Host & Guest Naming Convention

All hostnames follow lowercase `kebab-case` using the pattern: **`{role}-{function}-{nn}`**

* **Bare-Metal Nodes (`pve-` or `srv-`):**
  * `pve-node-01` — Node-01-Hardware (Proxmox Control & Edge)
  * `pve-node-02` — Node-02-Hardware (Proxmox Compute, SIEM & PBS)
  * `srv-ai-03` — Node-03-Hardware (Bare-metal Ubuntu Server AI Compute)
  * `srv-lab-04` — Custom Build "Zeus" (Expansion / NAS Sandbox)
  * `sec-kali-05` — Node-05-Hardware (Kali Linux Offensive Testing)
* **Proxmox Guests (`lxc-` or `vm-`):**
  * `lxc-edge-01` — Primary Tailscale + Pi-hole + NPM
  * `lxc-ops-01` — Ansible + Vaultwarden + Monitoring
  * `vm-siem-01` — Wazuh SIEM Server
  * `vm-apps-01` — Docker Host / Heavy User Workloads
  * `lxc-bkp-01` — Rclone Off-Site Backup Engine

---

## 3. Proxmox VM / LXC ID Numbering Standard

Guest IDs use a **3-digit schema (`NXX`)** where the **first digit (`N`) matches the physical Proxmox Node** and the remaining digits (`XX`) represent the functional tier:

| ID Range | Node / Tier | Examples |
| :--- | :--- | :--- |
| **`100–109`** | **Node 1 — Edge & Networking** | `100` (`lxc-edge-01`: Tailscale, Pi-hole, NPM) |
| **`110–119`** | **Node 1 — Core Ops & Secrets** | `110` (`lxc-ops-01`: Vaultwarden, Ansible, Uptime Kuma) |
| **`200–209`** | **Node 2 — Security & Telemetry** | `200` (`vm-siem-01`: Wazuh SIEM) |
| **`210–219`** | **Node 2 — User Applications** | `210` (`vm-apps-01`: Heavy Apps / Docker workloads) |
| **`220–229`** | **Node 2 — Backup & Failover** | `220` (`lxc-bkp-01`: Rclone), `221` (`lxc-edge-02`: Standby Edge) |
| **`900–999`** | **Any Node — Ephemeral Sandboxes** | `901` (`lxc-test-01`), `902` (`vm-test-01`) *(Safe to destroy anytime)* |

---

## 4. Static IP Allocation Table (Last Octet `.Y`)

Within every VLAN (`10.{VLAN}.{Y}`), the **last octet (`.Y`)** follows a predictable block assignment so you can identify a device's role just by looking at its IP:

| Last Octet (`.Y`) | Allocation Block | Examples |
| :--- | :--- | :--- |
| **`.1`** | Default Gateway | `192.168.0.1` (Perimeter-Gateway Management Interface) |
| **`.10 – .19`** | Bare-Metal Hosts | `.11` (`pve-node-01`), `.12` (`pve-node-02`), `.13` (`srv-ai-03`) |
| **`.20 – .29`** | Core Networking & DNS | `.20` (`lxc-edge-01` Pi-hole/NPM), `.21` (`lxc-edge-02` Standby) |
| **`.30 – .49`** | Core Ops & Security | `.30` (`lxc-ops-01`), `.31` (`vm-siem-01`), `.32` (`lxc-bkp-01`) |
| **`.50 – .99`** | Application Workloads | `.50` (`vm-apps-01`), `.51` (Local LLM API endpoint) |
| **`.100 – .250`** | DHCP Pool | Dynamic leases for trusted/IoT client devices |

---

## 5. Internal DNS & Reverse Proxy Convention

All web interfaces are accessed exclusively over HTTPS via Nginx Proxy Manager using wildcard internal DNS (`*.{lab}.internal` — never raw `IP:PORT` bookmarks):

* **Hypervisors:** `pve01.{lab}.internal`, `pve02.{lab}.internal`, `pbs.{lab}.internal`
* **Core Infra:** `dns.{lab}.internal` (Pi-hole), `proxy.{lab}.internal` (NPM), `vault.{lab}.internal` (Vaultwarden)
* **Security & Ops:** `siem.{lab}.internal` (Wazuh), `status.{lab}.internal` (Uptime Kuma), `dash.{lab}.internal` (Homepage)
* **AI Compute:** `ai.{lab}.internal` (Open WebUI / Local LLM)
