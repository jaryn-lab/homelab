# 01. Network Security Standard

> ### 💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)
> * **What is this?** This is the exact technical map for how our home network is carved up into isolated zones. It ensures a hackable device (like a smart light bulb or a guest's phone) cannot talk to our server or steal family files.
> * **The Core Setup:** We separate our house into specific "VLANs" (digital fences). Our server sits in a locked-down zone, our personal devices are in a trusted zone, and smart home gadgets are completely isolated with zero internet access.

---

## 1. Quantitative Network Segmentation Matrix (VLAN Architecture)
The physical and wireless network perimeter must be segmented into distinct layer-2 broadcast domains using IEEE 802.1Q VLAN tagging. All routing between segments is denied by default and must be explicitly whitelisted at the core stateful firewall layer.

| VLAN ID | Segment Name | Intended Asset Allocation | Default Egress Traversal Rules |
| :--- | :--- | :--- | :--- |
| **VLAN 10** | `MGMT_INFRA` | Hypervisor host interfaces (Proxmox/NixOS), managed switch planes, physical PDU modules. | **Globally Blocked.** Zero WAN tracking access; local administrative traversal only. |
| **VLAN 20** | `SRV_PROD` | Production containers, local AI compute runtimes, persistent storage arrays (ZFS/NFS). | **Regulated WAN Ingress/Egress.** Restricted to verified repository mirrors and backup transport targets. |
| **VLAN 30** | `USER_TRUST` | Unmanaged trusted end-user devices (Personal mobile phones, primary laptops, family tablets). | **Unrestricted WAN Egress.** Unhindered internet access; heavily restricted lateral access to VLAN 20. |
| **VLAN 40** | `IoT_ISOLATE` | Smart home appliances, IP cameras, unvetted consumer microcontrollers. | **Total WAN Drop.** Zero internet ingress/egress. Inter-VLAN routing allowed *only* to local Home Assistant proxy sockets. |
| **VLAN 50** | `QUARANTINE` | Non-compliant assets, rogue MAC detections, unvetted "Crawl Phase" discovery hosts. | **Total Isolation.** Zero internet and zero lateral routing capabilities. |

---

## 2. Stateful Layer-4 Firewall Inter-VLAN Routing Matrix
The core firewall engine must enforce strict connection-state tracking rules. All lateral traversal from a lower-security zone to a higher-security zone must follow this deterministic routing matrix:

[VLAN 30: USER_TRUST] ───(HTTPS / Port 443 Only)───► [VLAN 20: REVERSE PROXY]
        │
            (Internal Forwarding)
        ▼
[VLAN 20: TARGET SERVICE]

* **Rule-01 (Management Isolation):** Ingress to `VLAN 10` is globally dropped from all zones except for explicitly designated, hardware-bound administrative MAC/IP pairs originating within `VLAN 30`.
* **Rule-02 (Service Mesh Interception):** Direct layer-3 routing from `VLAN 30` (User endpoints) to backend app ports on `VLAN 20` (Servers) is denied. All user traffic must target the Layer-7 Reverse Proxy ingress point (Ports 8443/443) on `VLAN 20`.
* **Rule-03 (IoT Pinholing):** `VLAN 40` cannot initiate connections to any other segment. Local home-automation controllers on `VLAN 20` are authorized to initiate stateful connections *into* `VLAN 40` to pull telemetry, but return packets are dropped upon session closure.

---

## 3. Tailscale Access Control List (ACL) Expression
Remote ingress circumvention via carrier-grade NAT (CGNAT) overlays must be strictly governed using declarative Tailscale ACL configurations. The policy mesh must enforce the following security parameters:

```json
{
  // Define human operators and machine tags
  "groups": {
    "group:admin": ["user@homelab.internal"]
  },
  "tags": {
    "tag:infra-mgmt": ["group:admin"],
    "tag:srv-prod":   ["group:admin"],
    "tag:client-user": []
  },
  // Strict Least-Privilege Network Access Rules
  "acls": [
    // Admins have unconditioned access to hypervisors and production nodes
    { "action": "accept", "src": ["group:admin"], "dst": ["tag:infra-mgmt:*", "tag:srv-prod:*"] },
    // Client users can ONLY talk to the local Reverse Proxy container on port 443
    { "action": "accept", "src": ["tag:client-user"], "dst": ["tag:srv-prod:443"] }
  ],
  // Systemic lockdown of exit-node routing capabilities to prevent WAN hijacking
  "ssh": [
    { "action": "check", "src": ["group:admin"], "dst": ["tag:infra-mgmt"], "users": ["root", "admin"] }
  ]
}
```

---

## 4. DNS Ingress/Egress Sinkholing Boundaries
To fulfill the strategic telemetry suppression and tracker mitigation mandates, network-wide DNS requests must resolve through a local tier of mirrored sinkhole engines (e.g., Pi-hole / AdGuard Home blocks).

* **Mandatory DNS Upstream Interception:** The core firewall must execute an automated NAT redirect rule capturing all outbound UDP/TCP Port 53 queries originating from any local zone. Any device attempting to bypass the local sinkhole by hardcoding external public DNS servers (such as `8.8.8.8` or `1.1.1.1`) must be transparently forced back into the internal DNS pipeline.
* **Telemetry and Tracker Blocklist Baselines:** Local sinkhole blocklists must enforce a strict zero-acceptance posture toward telemetry endpoints matching the following profiles:
    * *Infrastructure OS Telemetry:* Mandatory truncation of outbound telemetry streams from base operating systems (e.g., Microsoft telemetry endpoints, Ubuntu metrics, Proxmox subscription checks).
    * *AI Pipeline Analytics:* Exclusion of automated tracker hits embedded in Python dependencies or ML toolchains (`huggingface.co/api/telemetry`).


---
---

# SECTION 1: STRATEGIC ALIGNMENT 
## **VM-01:** Vision & Mission Statement

# SECTION 2: GOVERNANCE POLICIES
## **POL-01:** Information Security Policy
## **POL-02:** Data Governance & Classification Policy
## **POL-03:** Access Control Policy
## POL-04. Asset Management & Software Supply Chain Policy

# SECTION 3: TECHNICAL STANDARDS
## **STD-01:** Network Edge Security Standard
## **STD-02:** Identity & Access Management (IAM) Standard
## **STD-03:** Storage & Data Protection Standard
## **STD-04:** Secure AI System Development Lifecycle (SDLC) Standard

# SECTION 4: OPERATIONAL GUIDELINES 
## GDL-01:** Disaster Recovery & Business Continuity Guide
## **GDL-02:** Infrastructure & Services Runbooks
  ### *GDL-02.1:* Edge Network Deployment
  ### *GDL-02.2:* Core Virtualization & Storage Compute
  ### *GDL-02.3:* Containerization & Orchestration Stack

# SECTION 5: CHANGE MANAGEMENT LOG 
## **RFC-001:** Initial Baseline of GRC Framework Architecture
## **RFC-002:** Implementation of Secure AI SDLC Code Pipeline

# SECTION 6: SYSTEM APPENDICES 
## **APP-01:** Global Definitions, Acronyms, & Data Glossary
## **APP-02:** Network Subnet Allocations & VLAN Schemes
## **APP-03:** Core Hardware Inventory & Asset Ledger
## **APP-04:** Automated Sanitization & Sync Script Code Block