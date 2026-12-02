---
doc_id: STD-001
title: "Host, Container, VLAN & IP Addressing Standard"
category: standard
status: Approved
version: 1.1.1
created: 2026-11-30
last_reviewed: 2026-12-02
tags: [standard, naming, networking, proxmox, ztna]
---

# STD-001: Host, Container, VLAN & IP Addressing Standard

> **Scope:** All Physical Nodes, VMs, LXCs, VLANs, and Internal DNS Records | **Domain:** `*.{lab}.internal`
> **OPSEC & Placeholder Notice:** The IP subnets (`192.168.{vlan}.{host}`), domain examples (`*.{lab}.internal`), and illustrative host placements documented below are sanitized reference models intended to illustrate segmentation logic. Actual production deployments utilize an isolated, non-default multi-site addressing scheme maintained strictly offline.

**Purpose:** The purpose of this document is to outline standard naming conventions for devices contained in this homelab.

**Definitions:**
* **Architectural Plane Separation:** In alignment with *NIST SP 800-207 (Zero Trust Architecture)*, all infrastructure functions are segmented across three canonical planes:
  * **Management Plane:** Out-of-band infrastructure administration. Used strictly by administrators and automation tools to configure, patch, and monitor underlying hardware and OS layers—isolated from both user data and control-plane policy decisions. (e.g., host SSH, ansible controller, router admin interface)
  <br>
  * **Control Plane:** Policy decision, authentication, and orchestration. Contains the Policy Engine (PE) and Policy Administrator (PA) that decide who and what is allowed to communicate before any session is established. (e.g., firewall rules, VLAN, network routing, certificates)
  <br>
  * **Data Plane:** Actual application traffic and payload delivery. Carries user requests and data between authenticated subjects and enterprise resources only after the Control Plane authorizes the session. (e.g., end user interaction, database, storage)
<br>
* **Infrastructure Functions:**
  * **`NET`** - Network - Everything that routes, filters, or exposes traffic. 
  *GRC focus: Boundary protection and segmentation*
  * **`SEC`** - Security - Services dedicated to authentication, secrets, and threat detection. 
  *GRC focus: Access control, least privilege, and incident detection*
  * **`OPS`** - Operations - Underlying management, automation, and observability tools that keep the lab running.
  *GRC focus: Configuration management, patching, and audit logging*
  * **`STO`** - Storage - Persistent state or backups
  *GRC focus: Data classification, encryption at rest, and disaster recovery*
  * **`APP`** - Application - End-user 'production' services you actually consume. *GRC focus: Application security and business impact*

> **Logical vs. Physical Consolidation:** While physical bare-metal nodes serve as shared **Compute Substrate** hosting guests across multiple planes, strict plane isolation is enforced via 802.1Q VLAN tagging, virtual NIC segmentation, and default-deny inter-VLAN firewall policies on the gateway.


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

* **Bare-Metal Nodes (`pve-` or `srv-`) & Guests (`lxc-` or `vm-`):**
  * `pve-node-01` — Node-01-Hardware 
    * `lxc-app-01` — Service(s)
    * `lxc-sec-01` — Service(s)
  * `pve-node-02` — Node-02-Hardware 
    * `vm-sto-01` — Service(s)
    * `vm-app-01` — Service(s)
    * `lxc-net-01` — Service(s)
  * `srv-ai-03` — Node-03-Hardware 
  * `srv-lab-04` — Custom Build "Zeus" 
  * `sec-kali-05` — Node-05-Hardware   

---

## 3. Proxmox VM / LXC ID & Static IP Address Numbering Standard

Proxmox guest IDs use a 3-digit schema (`NXX`) where the first digit (`N`) matches the physical Proxmox Node and the remaining digits (`XX`) represent the functional tier.  Static IP addresses use a private IP schema (`192.168.{vlan}.Y`) where the `Y` will also represent the functional tier.

Predictable block assignments so you can identify the location and role:

| ID Range | Plane / Function | VM/LXC & IP Example |
| :---: | :---: | :---: |
| 0 - 19 | Management Plane | Node 1 IP: `192.168.{vlan}.10` |
| 20 - 29 | Network Function | LXC on Node 2: `220`, `192.168.{vlan}.20` |
| 30 - 39 | Security Function | LXC on Node 1: `130`, `192.168.{vlan}.30` |
| 40 - 49 | Operations Function | `N42`, `192.168.{vlan}.42` |
| 50 - 59 | Storage Function | VM on Node 2: `250`, `192.168.{vlan}.50` |
| 60 - 69 | Application Function | LXC on Node 1: `160`, `192.168.{vlan}.60` |
| 90 - 99 | Lab / Test Environments | `N95`, `192.168.{vlan}.95` |

### Proxmox ID & IP Address Allocations:
> The following table is for demonstration purposes only.

| Node / Tier | ID | IP Address | Description |
| :---: | :---: | :---: | :--- |
| **Router** | | `192.168.{vlan}.1` | Default Gateway |
| **Node 1** | | `192.168.{vlan}.10` | |
| `lxc-app-01` | `160` | `192.168.{vlan}.60` | Immich |
| `lxc-sec-01` | `130` | `192.168.{vlan}.30` | Loki |
| **Node 2** | | `192.168.{vlan}.11` | |
| `vm-sto-01` | `250` | `192.168.{vlan}.50` | PBS |
| `vm-app-01` | `261` | `192.168.{vlan}.61` | Nextcloud |
| `lxc-net-01` | `220` | `192.168.{vlan}.20` | Pi-Hole |
| `lxc-test-01` | `N95` | `192.168.{vlan}.95` | **Any Node — Ephemeral Sandboxes *(Safe to destroy anytime)*** |
| | | **`.100 - .250`** | DHCP Pool |

---

## 4. Internal DNS & Reverse Proxy Convention

All web interfaces are accessed exclusively over HTTPS via Nginx Proxy Manager using wildcard internal DNS (`*.{lab}.internal` — never raw `IP:PORT` bookmarks):

* **Hypervisors:** `pve01.{lab}.internal`, `pve02.{lab}.internal`, `pbs.{lab}.internal`
* **Network:** `dns.{lab}.internal` (Pi-hole), `proxy.{lab}.internal` (NPM), `vault.{lab}.internal` (Vaultwarden)
* **Security & Operations:** `siem.{lab}.internal` (Wazuh), `status.{lab}.internal` (Uptime Kuma), `dash.{lab}.internal` (Homepage)
* **AI Compute:** `ai.{lab}.internal` (Open WebUI / Local LLM)
