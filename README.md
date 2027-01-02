# 🛡️ Enterprise-Emulated Zero Trust Homelab

> **A self-hosted, multi-node infrastructure lab engineered around Zero Trust Network Access (ZTNA), Least Privilege, Infrastructure-as-Code (IaC), and formal Governance, Risk, and Compliance (GRC) practices.**

---

## 🎯 Vision & Mission

* **Vision:** Build a resilient, zero-trust, self-reliant private cloud infrastructure that emulates enterprise security and operational standards on consumer hardware.
* **Mission:** Architect infrastructure that isolates control planes from compute workloads, automates configurations, continuously validates environments, and makes learning hands-on and engaging.

## 👥 Intended Audience

* **Peers & Enthusiasts:** Cybersecurity, IT, and AI are rapidly evolving fields. If you are curious about how enterprise architectures work under the hood—and how to implement them yourself—this documentation is for you.
* **Employers & Hiring Managers:** While built on consumer hardware, this lab serves as a working proof of concept demonstrating enterprise-grade architecture, automation, and security engineering skills.

## 🏛️ Strategic Control Pillars

* **Data Sovereignty & Residency:** All user data, credentials, and AI models reside within physically controlled, on-premises storage boundaries. Data payloads utilize client-side, zero-knowledge encryption both in transit and at rest.
* **Operations & Service Continuity:** Configuration management, continuity, and disaster recovery (DR) capabilities are centralized within an offline, physically secured media framework. Cloud dependencies are strictly limited to encrypted off-site DR backups and hosting redacted architectural documentation.
* **Governance, Risk, and Compliance (GRC) Discipline:** Every logical and network transaction requires explicit identity and device verification; local network presence implies zero inherent trust. All operational states stored in version control are committed strictly as sanitized templates, completely isolated from secrets and cryptographic keys.

## 🏗️ High-Level Architecture

All remote and lateral administrative traffic traverses an encrypted overlay mesh governed by strict ACLs, resolved via Pi-hole, and terminated with internal PKI TLS (`*.{lab}.internal`) at Nginx Proxy Manager. ***Note:** Network Diagram is for illustrative reference only*

*(Architecture diagram redacted from history - see latest commit)*

---

## 💻 Hardware Inventory

| Node | Role | Hardware | CPU | RAM | Storage | Hypervisor / OS |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Node 1** | Control & Edge Plane | Node-01-Hardware | Quad-Core-CPU | 16 GB DDR4 | 256 GB NVMe | Proxmox VE |
| **Node 2** | Compute, SIEM & Backup | Node-02-Hardware | Quad-Core-CPU | 32 GB DDR4 (2×16 GB) | 512 GB NVMe | Proxmox VE + PBS |
| **Node 3** | Local AI & Heavy Compute | Node-03-Hardware | Multi-Core-CPU | 64 GB DDR5 (2×32 GB) | 4 TB NVMe PCIe (2×2 TB) | Ubuntu Server |
| **Node 4** | *Planned / Expansion* | Node-04-Hardware | Multi-Core-CPU | 24 GB DDR3 (2×8 GB, 2×4 GB) | 3 TB (2 TB NVMe SSD, 1 TB HDD) | *TBD (e.g., Proxmox VE / NAS)* |
| **Node 5** | *Planned / Security Testing* | Node-05-Hardware | Dual-Core-CPU | 16 GB DDR4 | 512 GB NVMe | *TBD (e.g., Kali Linux / Proxmox VE)* |

---

## 🔐 Core Security & Engineering Principles

* **Zero Exposed Ports:** Zero inbound ports forwarded on the perimeter router; all external ingress requires authenticated Tailscale mesh membership.
* **Control vs. Data Plane Separation:** Critical routing, DNS, credential management (Vaultwarden), and automation (Ansible) run on Node 1, physically isolated from heavy storage and SIEM indexing on Node 2.
* **Workload Containment:** Security telemetry (Wazuh) runs in a dedicated VM with reserved vCPUs and RAM so application spikes cannot blind intrusion detection.
* **Internal PKI:** Services are served over HTTPS via a private Root CA and wildcard internal domain (`*.{lab}.internal`).
* **3-2-1 Backup Strategy:** Local deduplicated VM/LXC snapshots via Proxmox Backup Server (PBS), encrypted config dumps via Restic, and automated off-site sweeps to Encrypted-Cloud-Storage via Rclone.

---

## 📂 Repository Structure & Documentation

* **[`GRC/`](GRC/)** — Governance, Risk, and Compliance documentation
  * [`README.md`](GRC/README.md) — Master Document Registry
  * [`00_Roadmap_and_Backlog.md`](GRC/00_Roadmap_and_Backlog.md) — Phased delivery roadmap & backlog
  * [`02_Policies/`](GRC/02_Policies/) — Access control, ZTNA, and backup policies
  * [`03_Standards/`](GRC/03_Standards/) — Naming conventions, PKI, and tagging standards
  * [`04_Operations/`](GRC/04_Operations/) — Disaster recovery & service runbooks
  * [`05_Change_Management/`](GRC/05_Change_Management/) — RFCs and Architecture Decision Records (ADRs)
* **[`Implementation/`](Implementation/)** — Phased build logs, "Done" criteria verification, and network diagrams
* **[`Automation/`](Automation/)** — Sanitized Ansible playbooks, Tailscale ACL templates, and example configs

```bash
homelab/
├── Assets/
│   └── 00-Staging-Area/
│       └── .gitkeep
├── Automation/
│   ├── Ansible/
│   │   └── .gitkeep
│   ├── Baseline/
│   │   ├── baseline.sh
│   │   ├── README.md
│   │   └── vm-test-base-2027-01-01-init.md.example
│   └── GRC_Doc_Build/
│       ├── GRC_Build_Pub_Docs.py
│       ├── GRC_Export_Var.py
│       ├── GRC_Repo_Mapper.py
│       ├── GRC_Update_DTG.py
│       ├── requirements.txt
│       └── vars_pub.yml.example
├── GRC/
│   ├── 03_Standards/
│   │   └── STD-001_Name_Convention.md
│   ├── 04_Operations/
│   │   ├── Baseline/
│   │   │   ├── RUN-001_Proxmox_VE.md
│   │   │   ├── RUN-002_Ubuntu.md
│   │   │   └── RUN-007_Baseline_Capture.md
│   │   ├── Man_Pages/
│   │   │   └── Linux_Ubuntu_Man.md
│   │   └── Runbook/
│   │       ├── services/
│   │       │   ├── npm/
│   │       │   │   └── RUN-004_npm.md
│   │       │   ├── pihole/
│   │       │   │   ├── .env.example
│   │       │   │   ├── docker-compose.yml.example
│   │       │   │   └── RUN-003_pihole.md
│   │       │   ├── tailscale/
│   │       │   │   └── RUN-006_tailscale.md
│   │       │   └── vaultwarden/
│   │       │       └── RUN-005_vaultwarden.md
│   │       └── RUN_Template.md
│   ├── 05_Change_Management/
│   │   ├── ADR-001_Foundation_Acquisition.md
│   │   └── ADR_Template.md
│   ├── 00_Roadmap_and_Backlog.md
│   └── README.md
├── Implementation/
│   ├── Workstream_Template.md
│   ├── WS-001_Proxmox_Baseline.md
│   └── WS-002_Edge_Services.md
├── .gitattributes
├── .gitignore
└── README.md
```
---

## 🚦 Current Build Status

* [x] **Phase 0:** Architecture, GRC Framework & Repo Initialization
* [ ] **Phase 1:** Hardware Prep & Node 1 Hypervisor Base
* [ ] **Phase 2:** Edge Networking, Pi-hole DNS, Tailscale Mesh & Internal PKI
* [ ] **Phase 3:** Core Infrastructure, Vaultwarden, Monitoring & Ansible Controller
* [ ] **Phase 4:** Node 2 Compute, Heavy Applications & PBS Backup Pipeline
* [ ] **Phase 5:** Wazuh SIEM Integration & High-Availability Edge Failover
* [ ] **Phase 6:** Local AI Node Integration & Legacy Hardware Repurposing *(Nodes 3–5)*

---

> **Security & Sanitization Notice:** All IP addresses (`192.168.{vlan}.{host}`), internal domain names (`*.{lab}.internal`), host identifiers, and configuration templates in this repository are non-production placeholders provided strictly for architectural demonstration and educational reference. Production network addressing, identifiers, and cryptographic secrets are isolated from version control in accordance with Zero Trust OPSEC standards.
