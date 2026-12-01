# J&C
HOMELAB GOVERNANCE POLICIES AND PROCEDURES  
DATE

<style>
  /* 1. EXACT PRINT / PDF EXPORT SETTINGS */
  @page {
    size: letter;
    margin: 0.5in;
  }

  /* 2. SHARED TYPOGRAPHY (Screen & Print) */
  .markdown-preview {
    font-family: Arial, Helvetica, sans-serif !important;
    font-size: 10.5pt !important;
    line-height: 1.35 !important;
    color: #000 !important;
    box-sizing: border-box !important;
  }
  .markdown-preview h2 {
    break-after: avoid;
    border-bottom: 1px solid #000;
  }

  /* 3. LIVE SCREEN PREVIEW GUIDES (Hidden when printing/exporting) */
  @media screen {
    .markdown-preview {
      /* Exact printable width: 8.5in minus 0.5in left & right margins = 7.5in */
      width: 7.5in !important;
      margin: 20px auto !important;
      padding: 0 !important;
      background-color: #fff !important;
      /* Draws a horizontal red line every 10 inches (11in page minus 1in top/bottom margins) */
      background-image: repeating-linear-gradient(
        to bottom,
        transparent 0,
        transparent calc(10in - 2px),
        #ff4d4d calc(10in - 2px),
        #ff4d4d 10in
      ) !important;
    }
  }

  @media print {
    .markdown-preview {
      width: 100% !important;
      margin: 0 !important;
      padding: 0 !important;
      background-image: none !important;
    }
  }
</style>

## TABLE OF CONTENTS <a id="toc"></a>

<!-- @import "[TOC]" {cmd="toc" depth=1} -->

<!-- code_chunk_output -->

- [J&C](#jc)
  - [TABLE OF CONTENTS ](#table-of-contents-a-idtoca)
- [SECTION 1: STRATEGIC ALIGNMENT](#section-1-strategic-alignment)
  - [VM-01: Vision and Mission: Information Security Strategy ](#vm-01-vision-and-mission-information-security-strategy-a-idvm-01a)
    - [💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)](#-dual-taxonomy-operational-readme-hobbyist--family-view)
    - [1. Executive Vision Statement](#1-executive-vision-statement)
    - [2. Corporate Mission Statement](#2-corporate-mission-statement)
    - [3. Strategic Control Pillars (Information Security Objectives)](#3-strategic-control-pillars-information-security-objectives)
      - [I. Data Sovereignty, Residency, and Regulated Egress](#i-data-sovereignty-residency-and-regulated-egress)
      - [II. Operational Resilience & Service Continuity](#ii-operational-resilience--service-continuity)
      - [III. Enterprise Governance, Risk, and Compliance (GRC) Discipline](#iii-enterprise-governance-risk-and-compliance-grc-discipline)
- [SECTION 2: GOVERNANCE POLICIES](#section-2-governance-policies)
  - [POL-01: Information Security Policy ](#pol-01-information-security-policy-a-idpol-01a)
    - [💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)](#-dual-taxonomy-operational-readme-hobbyist--family-view-1)
    - [1. Purpose and Authority](#1-purpose-and-authority)
    - [2. Applicability and Scope](#2-applicability-and-scope)
    - [3. Organizational Risk Posture & Principles](#3-organizational-risk-posture--principles)
    - [4. Administrative Enforcement & Isolation Mandates](#4-administrative-enforcement--isolation-mandates)
    - [5. Global Policy Deviations & Risk Register](#5-global-policy-deviations--risk-register)
  - [POL-02: Data Governance & Lifecycle Policy ](#pol-02-data-governance--lifecycle-policy-a-idpol-02a)
    - [💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)](#-dual-taxonomy-operational-readme-hobbyist--family-view-2)
    - [1. Purpose and Scope](#1-purpose-and-scope)
    - [2. Information Life Cycle Management](#2-information-life-cycle-management)
      - [2.1 Classification Rules](#21-classification-rules)
      - [2.2 Backup & Recovery Objectives](#22-backup--recovery-objectives)
    - [3. Fixes](#3-fixes)
  - [POL-03: Access Control & Identity Policy ](#pol-03-access-control--identity-policy-a-idpol-03a)
    - [💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)](#-dual-taxonomy-operational-readme-hobbyist--family-view-3)
    - [1. Purpose and Scope](#1-purpose-and-scope-1)
    - [2. Zero Trust Identity & Access Management (IAM)](#2-zero-trust-identity--access-management-iam)
    - [3. Fixes](#3-fixes-1)
  - [POL-04. Asset Management & Software Supply Chain Policy ](#pol-04-asset-management--software-supply-chain-policy-a-idpol-04a)
    - [💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)](#-dual-taxonomy-operational-readme-hobbyist--family-view-4)
    - [1. Purpose and Scope](#1-purpose-and-scope-2)
    - [2. Asset Discovery & Inventory Baseline](#2-asset-discovery--inventory-baseline)
    - [3. Fixes](#3-fixes-2)
- [SECTION 3: TECHNICAL STANDARDS](#section-3-technical-standards)
  - [STD-01: Network Edge Security Standard](#std-01-network-edge-security-standard)
  - [STD-02: Identity & Access Management (IAM) Standard](#std-02-identity--access-management-iam-standard)
  - [STD-03: Storage & Data Protection Standard](#std-03-storage--data-protection-standard)
  - [STD-04: Secure AI System Development Lifecycle (SDLC) Standard](#std-04-secure-ai-system-development-lifecycle-sdlc-standard)
- [SECTION 4: OPERATIONAL GUIDELINES](#section-4-operational-guidelines)
  - [GDL-01: Disaster Recovery & Business Continuity Guide ](#gdl-01-disaster-recovery--business-continuity-guide-a-idgdl-01a)
  - [GDL-02: Infrastructure & Services Runbooks](#gdl-02-infrastructure--services-runbooks)
- [SECTION 5: CHANGE MANAGEMENT LOG](#section-5-change-management-log)
  - [RFC-001: Initial Baseline of GRC Framework Architecture](#rfc-001-initial-baseline-of-grc-framework-architecture)
  - [RFC-002: Implementation of Secure AI SDLC Code Pipeline](#rfc-002-implementation-of-secure-ai-sdlc-code-pipeline)
- [SECTION 6: SYSTEM APPENDICES](#section-6-system-appendices)
  - [**APP-01:** Global Definitions, Acronyms, & Data Glossary](#app-01-global-definitions-acronyms--data-glossary)
  - [**APP-02:** Network Subnet Allocations & VLAN Schemes](#app-02-network-subnet-allocations--vlan-schemes)
  - [**APP-03:** Core Hardware Inventory & Asset Ledger](#app-03-core-hardware-inventory--asset-ledger)
  - [**APP-04:** Automated Sanitization & Sync Script Code Block](#app-04-automated-sanitization--sync-script-code-block)
  - [APP-05: POL-02 Old App References](#app-05-pol-02-old-app-references)
    - [1. Classification Tier Definitions](#1-classification-tier-definitions)
    - [2. Data Control Matrix](#2-data-control-matrix)
      - [&emsp;2.1 Retention Overrides](#emsp21-retention-overrides)
      - [&emsp;2.2 Key Management Cadence](#emsp22-key-management-cadence)
    - [3. Performance Criteria & Compliance Metrics](#3-performance-criteria--compliance-metrics)
  - [APP-06: POL-03 Old App References](#app-06-pol-03-old-app-references)
    - [1. Authentication Tier Schemes](#1-authentication-tier-schemes)
      - [&emsp;1.1 Account Lifecycle & Review](#emsp11-account-lifecycle--review)
    - [2. Network Access & Perimeter Control Matrix](#2-network-access--perimeter-control-matrix)
    - [3. Human-in-the-Loop (HITL) Execution Boundaries](#3-human-in-the-loop-hitl-execution-boundaries)
      - [&emsp;3.1 Algorithmic Execution Controls](#emsp31-algorithmic-execution-controls)
    - [4. Lost / Stolen / Compromised Device Response](#4-lost--stolen--compromised-device-response)
    - [5. Performance Criteria](#5-performance-criteria)
  - [APP-07: POL-04 Old App References](#app-07-pol-04-old-app-references)
    - [1. Hardware and Compute Node Governance](#1-hardware-and-compute-node-governance)
      - [&emsp;1.1 Lifecycle & Provisioning Standards](#emsp11-lifecycle--provisioning-standards)
    - [2. Software Supply Chain & Container Ingestion](#2-software-supply-chain--container-ingestion)
      - [&emsp;2.1 Container Registry & Base Image Controls](#emsp21-container-registry--base-image-controls)
      - [&emsp;2.2 Vulnerability Management](#emsp22-vulnerability-management)
    - [3. Open-Source AI Model & Weights Governance](#3-open-source-ai-model--weights-governance)
      - [&emsp;3.1 Sandboxed vs. Production Model Deployment](#emsp31-sandboxed-vs-production-model-deployment)
      - [&emsp;3.2 Promotion Criteria (Manual GRC Evaluation)](#emsp32-promotion-criteria-manual-grc-evaluation)
    - [4. Performance Criteria](#4-performance-criteria)
- [Test graph table](#test-graph-table)

<!-- /code_chunk_output -->



<div style="page-break-after: always;"></div>
 
# SECTION 1: STRATEGIC ALIGNMENT
## VM-01: Vision and Mission: Information Security Strategy <a id="vm-01"></a>

> ### 💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)
> * **What is this?** This is the high-level blueprint that defines *why* we build this infrastructure. It establishes our digital independence, ensures our family's data remains private, and defines the safety rules for how artificial intelligence interacts with our home.
> * **The Goal:** Absolute control over our personal data, resilient backups that protect against disasters, and strict human control over AI decisions that can change files or send external notifications.


### 1. Executive Vision Statement
Build a zero-trust, self-reliant infrastructure that enforces absolute data sovereignty and local control over all persistent assets, utilizing tiered operational recovery models and restricting non-deterministic AI architectures to human-supervised execution boundaries.

### 2. Corporate Mission Statement
The infrastructure organization maximizes digital self-reliance by hosting core identity, storage, and AI inference engines on localized hardware. We eradicate unverified cloud dependencies, mitigate catastrophic data loss using client-side cryptographic resilience frameworks, and guarantee long-term site recoverability via hardened physical secrets escrow environments.

### 3. Strategic Control Pillars (Information Security Objectives)

#### I. Data Sovereignty, Residency, and Regulated Egress
* **On-Premises Data Residency Mandate:** All primary user datasets, credentials, and artificial intelligence context models must reside within physically controlled, on-premises storage boundaries.
* **Cryptographic Resilience Egress Mandate:** Offsite data transmission is restricted to disaster recovery synchronization. All outbound data payloads must undergo client-side, zero-knowledge encryption prior to crossing the wide area network (WAN) boundary.
* **Telemetry and Information Leakage Prevention:** Outbound platform telemetry, trackers, and passive corporate analytics must be systemically blocked at the network perimeter.

#### II. Operational Resilience & Service Continuity
* **Physical Secrets Escrow Architecture:** System continuity and disaster recovery capabilities must remain decoupled from cloud-dependent infrastructure and centralized into an offline, physically secured media framework.
* **Extended Recovery Objectives:** The organization intentionally deprecates real-time high-availability infrastructure to minimize steady-state operational overhead, accepting extended recovery timelines in favor of deterministic bare-metal restoration workflows.

#### III. Enterprise Governance, Risk, and Compliance (GRC) Discipline
* **Zero Trust Architecture (ZTA) Enforcement:** Explicit identity and machine verification are mandatory for all logical and network transactions. Presence on the local network implies zero inherent trust.
* **Execution Boundary Segregation:** 
    * *Deterministic Workflows:* Programmatic pathways utilizing fixed logic, rigid schema validation, or verified APIs are permitted autonomous execution under strict whitelisting controls.
    * *Non-Deterministic Workflows:* Probabilistic model generations, open-ended autonomous agent workflows, or unvalidated scripts require an explicit Human-in-the-Loop (HITL) authorization gate prior to mutating external states.
* **Configuration and Secret Segregation:** Operational states must be committed as declarative templates in version control, completely isolated from cryptographic keys and root credentials.

<div style="text-align: center; border: 1px solid #dddddd; border-radius: 6px; background-color: #fafafa;">
  <a href="#vm-01">◀️ Previous &emsp;</a>
  <a href="#toc">🏠 Back to Top &emsp;</a>
  <a href="#pol-01">Next ▶️</a>
</div>

<div style="page-break-after: always;"></div>

 
# SECTION 2: GOVERNANCE POLICIES
## POL-01: Information Security Policy <a id="pol-01"></a>

> ### 💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)
> * **What is this?** This is the supreme lawbook for our entire home network and server setup. All other rules, security settings, and app configurations must follow this document.
> * **The Big Picture:** We run this system to protect our family's digital privacy and keep our data out of corporate clouds. We treat security here with the same seriousness as a major company.
> * **The Ultimate Safety Valve:** If a device or app breaks our security rules, the system will automatically kick it off the network and lock it down. However, when we are setting up the server for the very first time, these automatic lockouts are temporarily paused so we don't accidentally lock ourselves out before we finish building the system.


### 1. Purpose and Authority
This document serves as the primary governance instrument establishing the Information Security Management System (ISMS) for the ecosystem. All downstream standards, guidelines, and service configurations derive their administrative authority directly from this policy. The ultimate objective is to enforce absolute data sovereignty, establish a verifiable Zero Trust Architecture (ZTA), and protect persistent personal assets against unauthorized modification, extraction, or algorithmic exploitation.

### 2. Applicability and Scope
This policy applies to all logical and physical assets within the ecosystem's boundary, including:
* **Physical Hardware:** On-premises compute nodes, storage arrays, network switches, firewall appliances, and physical escrow media.
* **Logical Environments:** Hypervisors, container runtimes, overlay network meshes, local AI model pipelines, and version control systems.
* **Identities:** All human operators, family end-users, automated system daemons, and autonomous non-deterministic service accounts.

### 3. Organizational Risk Posture & Principles
The infrastructure operates under a conservative enterprise risk model, prioritizing confidentiality and data sovereignty over operational convenience. The ecosystem is bound to three non-negotiable principles:
1. **Implied Zero Trust:** Physical or wireless presence within the localized perimeter does not grant logical trust. Every network transaction, API call, and inter-process communication must be explicitly authenticated and authorized.
2. **Local Inference Dominance:** Artificial intelligence workloads must be executed locally on single-tenant hardware allocations. Third-party cloud API fallbacks are restricted to prevent telemetry leakage.
3. **Decoupled Strategic Recovery:** System recoverability must not depend on external cloud service availability. The infrastructure must remain fully restorable via localized, offline, encrypted break-glass escrow media.

### 4. Administrative Enforcement & Isolation Mandates
To maintain ecosystem integrity, security controls are programmatically enforced at the lowest viable structural layers:
* **Automated Quarantine:** Any node, container, or network socket exhibiting non-compliant behaviors (such as unauthorized egress or unvetted configuration states) must be isolated into a non-routing Quarantine segment via the strongest mechanism available for its attachment type (port/VLAN reassignment, per-MAC VLAN assignment, or firewall block as fallback). Enforcement mode is governed by Exception-04 in Phase 1.

* **Declarative Configuration Tracking:** Manual ad-hoc changes to production systems are strictly prohibited. The runtime state of the infrastructure must mirror authorized, declarative version-controlled templates.

### 5. Global Policy Deviations & Risk Register
This framework recognizes that specific environmental limitations require structured, calculated policy exceptions. These items are formally tracked within the risk registry.

* **Exception-01: Network Ingress Circumvention (CGNAT Overlays)**
    * *Risk Accepted:* Utilization of a point-to-point network mesh overlay hosted by a third party to bypass carrier-grade NAT limitations.
    * *Compensating Controls:* Strict node-level access control lists (ACLs) must mirror local egress rules; exit-node routing configurations are globally disabled.
* **Exception-02: Client-Side Encrypted Public Cloud Egress**
    * *Risk Accepted:* Use of consumer cloud object storage as the final physical tier of the 3-2-1 backup strategy.
    * *Compensating Controls:* Datasets must be cryptographically fragmented and sealed client-side using zero-knowledge authenticated encryption prior to WAN transit.
* **Exception-03: Prolonged Bare-Metal Recovery Window (14-Day RTO)**
    * *Risk Accepted:* Omission of real-time automated node failover clusters to reduce continuous hardware power consumption.
    * *Compensating Controls:* Maintenance of localized, point-in-time state snapshots, backed by a manual bare-metal bootstrap playbook.
* **Exception-04: Global Phase 1 Bootstrap Waiver (Crawl Phase)**
    * *Risk Accepted:* Inability to enforce centralized identity providers, hardware tokens, and network segmentation matrices during day-zero hypervisor provisioning.
    * *Compensating Controls:* Automated network quarantine actions are downgraded to an Alert & Log posture exclusively during the initial configuration phase. This waiver automatically expires upon activation of the centralized identity provider layer in Phase 2 ("Walk").
* **Exception-05: Perimeter-Inherited SSO (`USER_TRUST`)**
    * *Risk Accepted:* Extended SSO sessions (max 30 days, 7-day idle timeout) and MFA bypass for Core Internal Production Services when originating from the `USER_TRUST` segment, trading authentication friction for family usability.
    * *Compensating Controls:* Device-bound sessions; Credential Vault (Bitwarden) and admin accounts excluded; Access Control Policy App. D 1-hour revocation SLA; quarterly session review (A.2).


<div style="text-align: center; border: 1px solid #dddddd; border-radius: 6px; background-color: #fafafa;">
  <a href="#pol-01">◀️ Previous &emsp;</a>
  <a href="#toc">🏠 Back to Top &emsp;</a>
  <a href="#pol-02">Next ▶️</a>
</div>

<div style="page-break-after: always;"></div>
 
## POL-02: Data Governance & Lifecycle Policy <a id="pol-02"></a> 

> ### 💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)
> * **What is this?** This rulebook categorizes all information saved on our server by its level of sensitivity. It sets the rules for where files can live, how long we keep them, and how they must be scrambled before leaving the house.
> * **The Core Rule:** Secret files (like our master password vault and private AI models) are permanently trapped on our home drives. The only time data can cross out to the internet is during our automated mid-night backup routines, and it must be heavily encrypted before it uploads.
> * **When in doubt:** New data is treated as Secret until someone classifies it. Anything the AI derives from our files (summaries, embeddings) is protected at the same level as the files it came from. Camera footage is private family data and is kept short-term, at home only.


### 1. Purpose and Scope
This policy mandates the lifecycle, encryption, residency, and destruction standards for all information assets processed within the ecosystem. The scope encompasses personal user files, persistent state data, metadata caches, infrastructure version histories, and vector store knowledge models.

### 2. Information Life Cycle Management
Data assets must transition through a controlled lifecycle from ingestion to destruction. Storage architectures must enforce immutable, versioned snapshots to protect production states from ransomware, accidental corruption, or systemic drift. Data marked for destruction must be purged using cryptographic erasure of the underlying volume encryption keys (required for SSD/NVMe media). Block-level zeroing is acceptable on spinning disks only. Failed or retired media that cannot be erased must be physically destroyed.

#### 2.1 Classification Rules
* **Default Classification:** Unclassified data is not assumed. Any new dataset is handled as **Secret** until explicitly classified.
* **Derived Data Inheritance:** Derived data (AI embeddings, vector indexes, summaries, caches, chat/context logs, thumbnails) inherits the **highest classification of its source data**.
* **Reclassification:** Downgrading requires a documented decision in the change-management record.
* **Repository Handling:** Configuration repositories are Secret and must contain no Top Secret material (plaintext credentials, private keys, tokens). Secrets are stored in a secrets manager or committed only as SOPS/age ciphertext, with decryption keys held in escrow. Pre-commit and server-side secret scanning are mandatory. Detection of Top Secret material in a repository (including history) is a security incident: rotate the affected secret, purge history, and log the event.

#### 2.2 Backup & Recovery Objectives
* **Recovery Point Objectives (by data category):**

| Category | Examples | Tier | RPO |
| :--- | :--- | :--- | :--- |
| Config-as-Code | Git/Gitea repos, IaC, compose files | Secret | ~0 local (admin clones); ≤ 24h offsite |
| Databases / State | Home Assistant history, wiki DBs, IdP state | Secret / Top Secret | ≤ 24h (application-consistent snapshots) |
| Irreplaceable Bulk | Family photos, documents (Nextcloud) | Secret | ≤ 24h |
| Secrets / Keys | Bitwarden DB, CAs, backup keys | Top Secret | On change (re-escrow after every rotation) |
| Local-Only Footage | CCTV | Secret | N/A (30-day rolling; no offsite) |
| Reproducible Bulk | Media libraries, public model weights | Unclassified / Classified | Best effort, no objective; loss accepted |

* **Restore Testing:** A sample restore from the offsite vault is performed **quarterly** and verified against hashes. A backup that has not been restore-tested is not considered valid.

* **Backup Key Custody:** Backup repository keys are held in the physical secrets escrow (Vision Pillar II), never solely on the systems they protect.

### 3. Fixes
link appendix references as needed. Older version had the following appendix at the end:
* APP-05.1 (formerly Appendix A)
* APP-05.2 (formerly Appendix B)
* APP-05.3 (formerly Appendix C)

<div style="text-align: center; border: 1px solid #dddddd; border-radius: 6px; background-color: #fafafa;">
  <a href="#pol-02">◀️ Previous &emsp;</a>
  <a href="#toc">🏠 Back to Top &emsp;</a>
  <a href="#pol-03">Next ▶️</a>
</div>

<div style="page-break-after: always;"></div>

## POL-03: Access Control & Identity Policy <a id="pol-03"></a>

> ### 💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)
> * **What is this?** This document sets the rules for who can log into our server and what devices are allowed to talk to each other. It establishes our digital fence.
> * **The Core Rule:** We do not trust devices just because they are plugged into our home router. Everything requires a login. Admin access and the password vault always require a physical security key (like a YubiKey). For everyday family apps at home, we trade some convenience (long-lived logins) for low friction, and cover the risk by being able to cut off a lost device within one hour.
> * **The AI Approval Gate:** Local AI models are allowed to look at things, but if an autonomous AI agent wants to modify our files, delete data, or send text messages outside the house, a human must click a secure "Approve" button first.


### 1. Purpose and Scope
This policy mandates the access control architecture, identification baselines, and network boundary conditions for all human and machine entities interacting with ecosystem services. The scope spans user authentication pipelines, API token generation protocols, point-to-point network mesh overlays, and autonomous agent execution gates.

### 2. Zero Trust Identity & Access Management (IAM)
The ecosystem enforces a strict Zero Trust Architecture (ZTA). Network adjacency implies zero inherent trust. All logical access to system control boundaries, hypervisors, and storage pools must be authenticated, authorized, and continuously logged.

**Declared ZTA Limitation (Unmanaged Endpoints):** Per Asset Management Policy §2, user endpoints are unmanaged. Device posture (OS patch level, disk encryption, malware state) is therefore not verifiable. Trust decisions are identity-centric (user + credential + session context), not device-centric. This is an accepted limitation, mitigated by device-bound sessions, device approval on the mesh, and the revocation controls in Appendix D.

### 3. Fixes
link appendix references as needed. Older version had the following appendix at the end:
* APP-06.1 (formerly Appendix A)
* APP-06.2 (formerly Appendix B)
* APP-06.3 (formerly Appendix C)
* App-06.4 (formerly Appendix D)
* App-06.5 (formerly Appendix E)

<div style="text-align: center; border: 1px solid #dddddd; border-radius: 6px; background-color: #fafafa;">
  <a href="#pol-03">◀️ Previous &emsp;</a>
  <a href="#toc">🏠 Back to Top &emsp;</a>
  <a href="#pol-04">Next ▶️</a>
</div>

<div style="page-break-after: always;"></div>

 
## POL-04. Asset Management & Software Supply Chain Policy <a id="pol-04"></a>

> ### 💡 Dual-Taxonomy Operational Readme (Hobbyist & Family View)
> * **What is this?** This policy acts as our server’s inventory log and gatekeeper. It defines what hardware devices, smart appliances, and software packages are allowed into our house and onto our network.
> * **The Core Rule:** Any device plugged into our home must be accounted for. We do not allow random apps, untested code, or unvetted AI tools to touch our main family files.
> * **Keeping things patched:** Every app, container, and device has a "fix by" deadline once a serious security hole is found. If we can't fix it in time, it gets switched off or we write down why it's safe to wait, with an end date.
> * **The AI Sandbox Safety Rule:** To let us experiment with new, cutting-edge AI models without breaking our security rules, we use an isolated "sandbox" environment. Unvetted open-source AI tools are trapped in this digital quarantine zone with zero network access until we thoroughly test and approve them for general use.

### 1. Purpose and Scope
This policy mandates the governance framework for hardware lifecycle tracking, containerized service provisioning, and open-source software ingestion within the ecosystem. The scope encompasses physical host components, network appliances, consumer IoT devices, base container images, and open-source artificial intelligence weights or model components.

### 2. Asset Discovery & Inventory Baseline
Every logical and physical infrastructure component providing core compute, storage, or network routing must be uniquely identifiable and registered within a centralized service asset registry.

**Asset Registry:** A single registry, maintained in version control, is the authoritative record for all registered assets, including approved software and models (it replaces any separate "approved software" list). Minimum fields per entry: ID, name, type (hardware / VM / container / model / IoT), owner, VLAN, highest data tier handled, version or image digest, status (`sandbox` / `production` / `deprecated`), last-reviewed date. The registry is reviewed **semi-annually**.

User endpoint devices (such as personal mobile phones, laptops, and family tablets) are explicitly exempt from physical asset registration. Security boundaries for unmanaged endpoints are enforced strictly at the network transport and identity validation layers rather than via local device registration. Endpoints are instead *enrolled* in the identity provider and mesh device-approval list, which are reviewed under Access Control Policy A.2.

**IoT and CCTV Registration:** Consumer IoT and CCTV devices require lightweight registration (MAC, VLAN, purpose, permitted destinations). Only registered devices are eligible for WAN egress (see Data Governance A.1 Unclassified).

Any core infrastructure component, container, or background daemon operating outside this authorized registry is structurally categorized as "Shadow IT" and subject to automated quarantine (Alert & Log only during Phase 1 per Exception-04). Unregistered endpoints attempting access outside of authorized client VLAN segments or missing valid identity tokens are systematically dropped at the network boundary.

### 3. Fixes
link appendix references as needed. Older version had the following appendix at the end:
* APP-07.1 (formerly Appendix A)
* APP-07.2 (formerly Appendix B)
* APP-07.3 (formerly Appendix C)
* App-07.4 (formerly Appendix D)

<div style="page-break-after: always;"></div>
 
# SECTION 3: TECHNICAL STANDARDS
## STD-01: Network Edge Security Standard
## STD-02: Identity & Access Management (IAM) Standard
## STD-03: Storage & Data Protection Standard
## STD-04: Secure AI System Development Lifecycle (SDLC) Standard

<div style="text-align: center; border: 1px solid #dddddd; border-radius: 6px; background-color: #fafafa;">
  <a href="#std-04">◀️ Previous &emsp;</a>
  <a href="#toc">🏠 Back to Top &emsp;</a>
  <a href="#gdl-01">Next ▶️</a>
</div>

<div style="page-break-after: always;"></div>

 
# SECTION 4: OPERATIONAL GUIDELINES 
## GDL-01: Disaster Recovery & Business Continuity Guide <a id="gdl-01"></a>
## GDL-02: Infrastructure & Services Runbooks
  ### *GDL-02.1:* Edge Network Deployment
  ### *GDL-02.2:* Core Virtualization & Storage Compute
  ### *GDL-02.3:* Containerization & Orchestration Stack

<div style="page-break-after: always;"></div>
 
# SECTION 5: CHANGE MANAGEMENT LOG 
## RFC-001: Initial Baseline of GRC Framework Architecture
## RFC-002: Implementation of Secure AI SDLC Code Pipeline

<div style="page-break-after: always;"></div>
 
# SECTION 6: SYSTEM APPENDICES 
## **APP-01:** Global Definitions, Acronyms, & Data Glossary
## **APP-02:** Network Subnet Allocations & VLAN Schemes
## **APP-03:** Core Hardware Inventory & Asset Ledger
## **APP-04:** Automated Sanitization & Sync Script Code Block
## APP-05: POL-02 Old App References

### 1. Classification Tier Definitions
A strict four-tier classification model governs the storage runtime and egress boundaries of all ecosystem assets.

* **Top Secret (Maximum Control / Sovereign Only):** Sensitive metadata and access configurations that dictate absolute sovereignty. This includes master credential databases (Bitwarden DB), private cryptographic keys, root certificate authorities (CAs), local AI system prompts containing structural access tokens, persistent vector databases containing inverted user data embeddings, and Git server instance state (signing keys, deploy keys, webhook secrets, API tokens, application secret keys), distinct from repository content..
    * *Residency & Egress:* Bound exclusively to locally encrypted, single-tenant storage volumes. Outbound WAN routing is mechanically dropped at the perimeter firewall layer.
    * *Exception Rule:* Outbound replication is permitted exclusively when packaged by a client-side, zero-knowledge backup engine targeting the verified 3-2-1 offsite vault under Exception-02.

* **Secret (Internal Protected):** Private user-generated production data and primary infrastructure state registries. This includes family document stores, Nextcloud photo repositories, and Home Assistant configuration trees, CCTV footage and camera configurations (identifiable individuals, home occupancy patterns).
    * *Residency & Egress:* Trapped within local storage pools secured behind centralized identity barriers. Egress is prohibited unless explicitly pulled by authenticated, pre-encrypted backup transport scripts. CCTV footage is **excluded from offsite backup** by default (see Retention Overrides, App. B).

* **Classified (Bounded System Internal):** Ephemeral system metadata, operational metrics, volatile scratch spaces, and localized resource pools required for internal application health. This includes Prometheus metric nodes, local LLM base weights (un-quantized public models), and container runtime logs.
    * *Residency & Egress:* Restrained within internal VLAN boundaries. Offsite backup processing is strictly prohibited, as these assets are deemed fully reproducible from upstream public sources. 
    * *Exception:* logs that capture credentials, tokens, or user content are not "reproducible" and must be scrubbed or reclassified as Secret.

* **Unclassified (Unrestricted / Public Egress):** Publicly derived assets containing zero personally identifiable information (PII) or security metadata. This includes media libraries (Plex/Jellyfin datasets), public transit web scrapers, and smart device telemetry endpoints.
    * *Residency & Egress:* Segmented onto untrusted IoT or Guest network layers. May transit the WAN perimeter unencrypted only where required by external protocol dependencies **and only for registered devices and destinations per the Network Security Standard**. Unregistered devices are not eligible for egress.

### 2. Data Control Matrix

| Classification Tier | Encryption-At-Rest Standard | Transit Protocol Boundary | Maximum Retention Windows |
| :--- | :--- | :--- | :--- |
| **Top Secret** | AES-256 (LUKS2 AES-XTS, or ZFS native AES-256-GCM; final selection in Storage Standard) | TLS 1.3 via authenticated reverse proxy for client access; local IPC / encrypted loopback for service-to-service; no other network paths | Indefinite |
| **Secret** | AES-256 (LUKS2 AES-XTS, or ZFS native AES-256-GCM; final selection in Storage Standard) | TLS 1.3 via reverse proxy on-perimeter; WireGuard (Tailscale) mesh with strict node-level ACLs off-perimeter | Indefinite; Daily incremental point-in-time snapshots |
| **Classified** | **Encrypted by default.** Unencrypted permitted only on volatile storage (tmpfs/RAM) | TLS 1.3 / Internal VLAN routing layers exclusively | Logs and metrics: 14 days rolling with automated rotation. Model weights: no limit (reproducible) |
| **Unclassified** | Hardware Default (No local structural encryption required) | HTTP / TLS Vendor Defined protocols across external WAN, subject to App. A egress conditions | Ephemeral / Eviction determined by hardware capacity |

#### &emsp;2.1 Retention Overrides
* **CCTV footage (Secret):** **30 days rolling**, local storage only, auto-overwrite. Individual clips may be manually promoted to indefinite retention by an administrator.

#### &emsp;2.2 Key Management Cadence
* **Top Secret:** Keyslot credentials, FIDO2 enrollments, and API tokens rotated **semi-annually**. Volume master keys are rotated on compromise suspicion or media replacement, not on a calendar.
* **Root CA keys:** Rotated per CA lifecycle; never auto-rotated.
* *(Replaces the original "semi-annual cryptographic rotation" in the retention column, which conflated retention with key management and implied re-encrypting volumes twice a year.)*

### 3. Performance Criteria & Compliance Metrics
* **Egress Encryption Compliance:** **100%**. Source-side pre-flight verification engines must block backup replication pipelines if any unencrypted file streams or unverified repository credentials are detected within the egress staging directory.
* **Source Boundary Cryptographic Verification:** Prior to WAN egress, backup payloads must be compiled, sealed, and verified client-side using a zero-knowledge engine (Restic/Kopia). Transport daemons (Rclone) are explicitly restricted to handling raw encrypted binary payloads.
* **Physical Media Bit-Rot Verification Frequency:** **Semi-Annual (2x per calendar year)**. The offline recovery media kit must undergo manual physical extraction, mounting, and execution of automated cryptographic block-level hash verification playbooks to confirm payload integrity.
* **Restore Test Success:** 1 successful offsite sample restore per quarter.
* **RPO Compliance:** Met per the §2.2 category table (≤ 24h for all Secret and Top Secret categories).
* **Classification Coverage:** 100% of datasets mapped to a tier in the asset registry.

<div style="page-break-after: always;"></div>
 
## APP-06: POL-03 Old App References

### 1. Authentication Tier Schemes
Authentication requirements are scaled dynamically based on the target system's underlying data classification boundary.

* **Administrative / Break-Glass Accounts:** Root hypervisor access, core network configurations, and storage pool array control planes.
    * *Authentication Standard:* High-entropy cryptographic key pairs stored on physical hardware tokens (e.g., FIDO2 YubiKey). Static local text passwords on production networks are strictly prohibited, **with one exception: offline break-glass passphrases held exclusively in the physical secrets escrow (Vision Pillar II) and used only for disaster recovery.**
    * *Key Redundancy:* A minimum of two enrolled hardware tokens per administrator (primary + backup), stored in separate physical locations.
    * *Identity Separation:* Administrative identities are distinct from daily-use identities. Admin credentials are never used for routine application access.

* **Credential Vault (Top Secret / Data Layer):** Bitwarden. *(Split out from the Core tier. The vault protects Top Secret data and must not authenticate at a lower tier than the data it holds.)*
    * *Authentication Standard:* FIDO2 hardware token required on every session establishment. `USER_TRUST` SSO inheritance and MFA bypass are **prohibited** for this service.

* **Core Internal Production Services (Secret / Data Layer):** Human operator and family end-user access to primary application interfaces, including family document clouds (Nextcloud) and home automation controllers (Home Assistant). 
    * *Authentication Standard:* Centralized Identity Provider (IdP) integration utilizing OpenID Connect (OIDC) or SAML protocols enforcing Context-Aware Access Policies (CAAP).
    * *On-Perimeter (Local Wi-Fi) Context:* Connections originating from the authorized `USER_TRUST` wireless network segment may inherit an extended SSO session (maximum 30 days) and bypass secondary MFA challenges **for Core Internal Production Services only**. Sessions must be device-bound (passkey or device-bound token) and must be revocable per Appendix D. Network location alone never constitutes an authentication factor. *(Accepted risk: Exception-05.)*
    * *Off-Perimeter (Remote Mesh) Context:* Connections originating outside the physical perimeter via the network overlay must face step-up re-authentication using FIDO2 hardware token verification **at least every 24 hours** (every 12 hours for administrative sessions).

* **Machine-to-Machine (M2M) Communications:** Microservice APIs, Docker container mesh pipelines, and internal local metrics scraping.
    * *Authentication Standard:* Ephemeral, cryptographically generated API keys or scoped bearer tokens, **rotated at least every 90 days** via declarative configuration pipelines. Tokens adhere to the principle of least privilege (PoLP) and are **stored in a secrets manager, never committed to version control** (Vision Pillar III).

#### &emsp;1.1 Account Lifecycle & Review
* **Provisioning/Deprovisioning:** Every human and service account has a named owner and is created and removed through the IdP. Leavers (including departing family members or retired devices) are deprovisioned within 24h.
* **Access Review:** Quarterly review of IdP accounts, active sessions, enrolled FIDO2 tokens, and mesh nodes. Orphaned entries are removed.
* **Logging:** IdP authentication events and admin actions are retained 90 days minimum.

### 2. Network Access & Perimeter Control Matrix

| Logical Access Tier | Ingress Validation Method | Routing Boundaries & Constraints |
| :--- | :--- | :--- |
| **Edge Management Plane** | Public WAN ingress is globally dropped. Ingress permitted exclusively via Tailscale peer mesh tunnels from **admin-approved nodes carrying the `admin` ACL tag**. | Access restricted to administrative client interfaces. Exit-node routing capabilities are globally disabled within the mesh daemon. |
| **Internal Service Mesh** | Centralized OIDC Reverse Proxy (Authelia/Keycloak) enforcing Context-Aware Access policies. | Direct routing across isolated VLANs is denied by default at the core routing firewall layer. |
| **Autonomous AI Runbooks** | Cryptographically signed webhook payloads or session-bound OIDC authorization callbacks. | Restrained to ephemeral container execution segments with zero standard WAN access pipelines. |

### 3. Human-in-the-Loop (HITL) Execution Boundaries

#### &emsp;3.1 Algorithmic Execution Controls
To prevent cascading systemic errors or data corruption from probabilistic model states, a definitive boundary is enforced between deterministic scripts and non-deterministic AI models.

* **Autonomous Mutation Threshold:** Non-deterministic AI architectures (such as local LLM agent loops or unvetted workflow nodes) are explicitly barred from initiating autonomous file modifications, programmatic parameter changes, or external communications.
* **The Authorization Gate:** Any execution pathway crossing the mutation threshold must encounter a blocking verification gate. The gate remains locked until an authenticated human operator provides a signed digital payload or clicks an OIDC-secured confirmation target.
* **Gate Integrity Requirements:**
    * Approval originates from a channel the agent cannot write to or invoke (no self-approval, no auto-approve).
    * The approval prompt displays the exact action and target (diff or command), not a summary.
    * Approvals are single-use and expire after 15 minutes.
    * All approvals and denials are logged.
* **AI Read-Scope Boundary:** AI read access is limited by data classification. Models in the Ephemeral Testing Sandbox have no access to Secret or Top Secret data (Asset Management Policy App. C). Production models read only the vector stores and paths they are explicitly granted.
* **Operational Metric:** **0 Unauthorized Non-Deterministic Mutations**. Any unverified state change initiated by an LLM architecture triggers an immediate network isolation response across the affected namespace. *(During Phase 1, enforcement is Alert & Log per Exception-04.)*

### 4. Lost / Stolen / Compromised Device Response
* **Reporting:** Any family member or operator must report a lost, stolen, or suspected-compromised device to the administrator immediately.
* **Revocation SLA:** Within **1 hour** of report, the administrator must: (1) revoke IdP sessions for that device/user, (2) remove the device from the Tailscale mesh, (3) deregister any FIDO2 token or passkey on that device, (4) rotate Bitwarden session tokens, (5) review recent access logs.
* **Rotation:** If a hardware token was lost, rotate any credentials it protected and enroll a replacement.
* **Record:** Log the incident (date, device, actions taken) in the change-management record.

### 5. Performance Criteria
* **100%** of administrative sessions authenticated by FIDO2.
* **100%** of Bitwarden sessions authenticated by FIDO2 (zero bypass).
* Revocation SLA met: **≤ 1 hour**.
* Access review completed: **quarterly**.
* **0** unauthorized non-deterministic mutations.

<div style="page-break-after: always;"></div>
 
## APP-07: POL-04 Old App References

### 1. Hardware and Compute Node Governance

#### &emsp;1.1 Lifecycle & Provisioning Standards
* **Physical Infrastructure Accountability:** On-premises bare-metal compute elements (CPU sockets, GPU hardware accelerators), hypervisors, and storage controllers must undergo firmware baseline auditing prior to production initialization.
* **Firmware Maintenance:** Firmware/BIOS versions are recorded in the registry. Updates are reviewed **quarterly**; firmware fixes for actively exploited vulnerabilities are applied within 14 days or risk-accepted per B.2.
* **Decommissioning:** Retired hardware and media are removed from the registry and sanitized per Data Governance §2 (cryptographic erase, or physical destruction if erase is not possible) before disposal, sale, or reuse.
* **Unmanaged User Endpoints:** Personal consumer hardware utilizes the infrastructure purely as clients. When operating outside the physical perimeter, logical access is granted exclusively via encrypted network mesh tunnels (Tailscale tags). When operating inside the physical perimeter via authorized user-tier wireless network segments, lateral access is governed by layer-3 firewall routing matrices and context-aware layer-7 identity validation challenges, leaving the underlying endpoint operating system completely unmanaged.
* **Peripheral Device Isolation (IoT):** Consumer-grade smart devices and unvetted network hosts must be systemically restricted to dedicated, isolated IoT and CCTV VLAN segments with no lateral routing to internal storage/compute boundaries. WAN egress and any internal flows are permitted only as explicit per-device allowlist entries defined in the Network Security Standard.



### 2. Software Supply Chain & Container Ingestion

#### &emsp;2.1 Container Registry & Base Image Controls
* **Declarative Image Whitelisting:** Production microservices must ingest base images exclusively from verified, cryptographic digest-pinned registries (e.g., Docker Hub official tags pinned by SHA-256 hashes). The permitted registry list is maintained in the Asset Registry. Where publishers provide signatures, they are verified.
* **Pinned Image Update Process:** Digest pinning requires a scheduled refresh. Pinned images are reviewed and updated **at least quarterly**, and out-of-band for vulnerabilities per B.2.
* **Runtime Hardening Baseline:** No privileged containers, no host networking, and no Docker socket mounts, except by documented exception in the registry. Containers run as non-root where supported. Detailed settings belong in the engineering standards.

#### &emsp;2.2 Vulnerability Management
* **Scanning (mandatory):** Container manifests **must** be scanned for known vulnerabilities before deployment and **weekly** thereafter.
* **Remediation SLAs (from detection):**

| Severity | Deadline |
| :--- | :--- |
| Known-exploited (CISA KEV) | 7 days |
| Critical | 14 days |
| High | 30 days |

* **Eviction:** A service that exceeds its SLA is stopped (or removed from the reverse proxy) and flagged in the registry. 
* Exception: a time-boxed **risk acceptance** (max 30 days, one renewal) recorded in the registry with compensating controls, such as mesh-only exposure or an additional network restriction.


### 3. Open-Source AI Model & Weights Governance

#### &emsp;3.1 Sandboxed vs. Production Model Deployment
To balance operational deployment velocity with strict GRC risk boundaries, open-source large language models (LLMs) and autonomous agent frameworks are governed via a tiered runtime validation model.

                                            [ Upstream Model Ingestion ]
                                                        │
                                                        ▼
                                    ┌───────────────────────────────────────┐
                                    │     Ephemeral Testing Sandbox         │
                                    │  - No Access to "Secret" Storage     │  ◄── Automatic Intake
                                    │  - Strictly Dropped Perimeter WAN     │
                                    └───────────────────┬───────────────────┘
                                                        │
                                            [ Manual GRC Evaluation ]
                                                        │
                                                        ▼
                                    ┌───────────────────────────────────────┐
                                    │     Production Model Registry         │
                                    │  - Access to Persistent Vector Pools  │  ◄── Hardened Execution Layer
                                    │  - Signed Token Processing Enabled    │
                                    └───────────────────────────────────────┘

* **Tier 1: Ephemeral Testing Sandbox (Automatic Intake)**
    * *Description:* Newly ingested open-source AI model weights, model adjustments, or raw agent repositories pulled directly from community hubs (e.g., Hugging Face, GitHub).
    * *Runtime Constraints:* Must execute within an ephemeral network-isolated environment (container namespace or VLAN) with no route to the internet or to local "Secret" and "Top Secret" storage arrays.
    * *Intake Staging:* Download occurs in a separate staging step over allowlisted egress to the named hub only. Publisher and file hash are recorded, then the artifact is moved into the sandbox. The sandbox itself never has WAN access.
* **Tier 2: Production Model Registry (Approved Baseline)**
    * *Description:* Validated models that have passed testing baselines and are recorded with status `production` in the Asset Registry.
    * *Runtime Permissions:* Authorized to mount persistent local vector stores, pull from context-ingestion scratch spaces, and interact with OIDC-verified orchestration components. Any action that mutates state or communicates externally remains subject to the HITL gate (Access Control Policy App. C).

#### &emsp;3.2 Promotion Criteria (Manual GRC Evaluation)
A model or agent repo is promoted only after all of the following are recorded:
* **Provenance:** Publisher identity and file hash verified against the source.
* **Format safety:** Non-executable weight formats (safetensors, GGUF) only. Pickle-based formats prohibited unless scanned and risk-accepted.
* **Agent code (if applicable):** Reviewed for tool and network permissions; dependencies scanned per B.2.
* **Behavior test:** Run in the sandbox with synthetic data; no attempted network access or unexpected file writes.
* **License:** Reviewed and recorded.
* **Version scope:** Approval applies to one specific version. A new version re-enters Tier 1.
* **Review cadence:** Tier 2 entries re-reviewed **semi-annually**; stale entries are moved to `deprecated`.


### 4. Performance Criteria
* **100%** of core assets, IoT/CCTV devices, and models present in the registry.
* **0** findings past SLA without a recorded risk acceptance.
* Registry review completed **quarterly**; Tier 2 models reviewed **semi-annually**.
* **0** production containers using unpinned images.


# Test graph table
```mermaid
graph TD
    A[Edge Router] -->|VLAN 10| B(Server)
    A --> |VLAN 20| J(Trusted)
    A --> |VLAN 40| K(IoT)
    A --> |VLAN 45| L(CCTV)
    A -->|VLAN 50| C(Untrusted IoT)
    B --> D[Gitea Server]
    J --> O[Smart TV]
    style C fill:#ffcccc,stroke:#333
```


