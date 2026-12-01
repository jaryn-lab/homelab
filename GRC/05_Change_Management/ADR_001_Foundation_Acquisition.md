---
doc_id: ADR-001
title: "Foundational Hardware Acquisition & Segmented Plane Architecture"
category: architecture
status: Approved
version: 1.0.0
created: 2026-11-24
last_reviewed: 2026-11-30
tags: [adr, node-1, node-2, node-3, node-4, node-5, ztna]
---

# ADR-001: Foundational Hardware Acquisition & Segmented Plane Architecture

> **Status:** Approved | **Related WS:** WS-001, WS-002 | **Date:** 2026-11-24

## Context
O/a 2026-10-01, desire to build an enterprise-emulated Zero Trust homelab. This document will serve as the initial baseline foundation to the hardware, software, and architecture plans in the initial implementation of this homelab.

## Decision
I decided to use a combination of old hardware on-hand or donated from family along with acquiring new devices depending on budget constraints. Furthermore, a variety of different microservices to host.

**Goals:**
  1. **Learning Environment** - Learn enterprise level cybersecurity, IT, and network configuration / automation.
  2. **Data Sovereignty** - Increase control on data privacy and remove digital footprint among big tech.
  3. **Portfolio** - Potential for other enthusiasts / hiring managers to see my architecture as a proof of concept of skills and capabilities.

### Hardware Choices
**Repurposed**
* **Node-02-Hardware:** Had boot issues. Decided to deep clean, re-apply thermal paste and replace battery. This was after I already acquired the mini PC. So then I upgraded RAM (16-32gb) and storage (256 -> 512gb) to turn into a headless server.

* **Node-05-Hardware:**  Decided to deep clean. Plan to turn into a Kali Linux box.

**Acquisition**
* **Custom Build ('Zeus'):** Gift to expand and test homelab node. Unsure on its role.
* **Perimeter-Gateway:** New router to support network segmentation.
* **Node-01-Hardware:** New Mini PC. Acquired before properly troubleshooting Dell. This is low powered and highly efficient for 24/7 server.
* **Node-03-Hardware:** New AI Tower. Support AI learning aspirations.

### Software Choices
**Operating System**
I wanted a lightweight OS with minimal hardware use. Hardware focus should be dedicated to supporting the services (or guests) they are hosting.
* **Ubuntu Server:** Typical OS for Open Source project. Ability for me to learn and practice.
* **Proxmox VE:** Proxmox was a highly recommended open source option capable of Virtual Machines (VMs) and Linux Containers (LXCs). 

**Microservices**
* **VPN:** Tailscale - Apartment complex is behind a CGNAT. Tailscale native mesh enables VPN without open ports or port forwarding on the router (mine or the building router).
* **Reverse Proxy:** NPM - Enable local domain on LAN and TLS for all communication.
* **DNS Resolver:** Pi-Hole - Dedicated resolver for LAN and Ad-Blocker. Enable DoH/DoT.
* **Password Manager:** Vaultwarden - Currently use Bitwarden. Want to self host.
* **Data Recovery:** Rclone - Encrypted Back up capable of supporting 3-2-1 Data Recovery model. 
* **SIEM:** Wazuh - Practice network / syslog monitoring. Respond to incidents (if any).
* **Local LLM:** TBD - Ability to utilize LLMs with privacy and no big tech corporations training based on me. Ability to train my own model and image/video generation.

**Third Party Services**
* **Encrypted-Cloud-Storage:** With Rclone native encryption, able to use their storage rather than purchasing a NAS / increasing memory on-premises (especially with current memory (RAM/SSD/HDD) prices).
* **GitHub:** Considered self hosting via Gitea; however, in the event of Hardware/Software failure, cloud provider can provide availability. Furthermore, enable version / CI/CD pipeline.

### Segmented Plane Allocation

| Node | Role | Hardware | CPU | RAM | Storage | Hypervisor / OS |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Node 1** | Control & Edge Plane | Node-01-Hardware | Quad-Core-CPU | 16 GB DDR4 | 256 GB NVMe | Proxmox VE |
| **Node 2** | Compute, SIEM & Backup | Node-02-Hardware | Quad-Core-CPU | 32 GB DDR4 (2×16 GB) | 512 GB NVMe | Proxmox VE + PBS |
| **Node 3** | Local AI & Heavy Compute | Node-03-Hardware | Multi-Core-CPU | 64 GB DDR5 (2×32 GB) | 4 TB NVMe PCIe (2×2 TB) | Ubuntu Server |
| **Node 4** | *Planned / Expansion* | Node-04-Hardware | Multi-Core-CPU | 24 GB DDR3 (2×8 GB, 2×4 GB) | 3 TB (2 TB NVMe SSD, 1 TB HDD) | *TBD (e.g., Proxmox VE / NAS)* |
| **Node 5** | *Planned / Security Testing* | Node-05-Hardware | Dual-Core-CPU | 16 GB DDR4 | 512 GB NVMe | *TBD (e.g., Kali Linux / Proxmox VE)* |

## Why (Trade-offs & Consequences)
* **Pros:**
  * **Blast Radius Containment:** A compromised container or resource spike cannot degrade services within or on other nodes. 
  * **True Zero Trust Enforcement:** Combining physical VLAN isolation with Tailscale ACLs prevents lateral movement across flat home networks.
  * **Hardware Right-Sizing:** Low-wattage 24/7 hardware handles always-on networking, while the high-draw tower only runs when AI compute is needed.
  * **Documentation:** Document entire homelab process, lessons learned, working portfolio for other enthusiasts and hiring managers.
* **Trade-offs / Risks:**
  * Higher upfront hardware cost and increased operational complexity (managing multiple hypervisors, backups, and internal DNS/PKI across nodes).
  * Requires disciplined Infrastructure-as-Code, detailed runbooks so multi-node maintenance stays manageable for a solo operator.

## Follow-up
* [x] Initialize Git Repository. Start private to build history and organize. Plan to make public
* [x] Acquire new hardware components
* [x] Documentation on GRC FHS, and Templates (ADR & WS)