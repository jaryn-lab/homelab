---
doc_id: RUN-000
title: "{Service Name} Service Runbook"
category: operations
status: Draft 
version: 0.1.0
created: 2026-12-01
last_reviewed: 2026-12-01
tags: [runbook, service, node-1, edge]
criticality: Tier-1 # Tier-1 (Critical) | Tier-2 (High) | Tier-3 (Low)
rto: "15m"
rpo: "24h"
---

# RUN-001: {Service Name} Operational Runbook

> **Status:** Active | **Node:** Node 1 (Node-01-Hardware) | **Guest:** LXC `{vmid}` / VM `{vmid}` | **Origin:** `[[WS-002]]` | **Node DR:** `[[DR-001_Node1_Control]]`

## 1. Service Profile & Blast Radius

* **Purpose:** *[One-sentence summary of what this microservice provides to the homelab.]*
* **Runtime & Network Specs:**
  * **Host Baseline:** Built on `[[Proxmox_VE]]` / `[[Ubuntu_Server]]`
  * **Sanitized IP / VLAN:** `192.168.{vlan}.{host}` (VLAN `{id}` — `{Zone Name}`)
  * **Internal FQDN:** `https://{service}.{lab}.internal`
  * **Resource Allocation:** `{X}` vCPU | `{X}` GB RAM | `{X}` GB Disk | Unprivileged LXC: `Yes/No`
  * **Listening Ports:** `{port}/tcp`, `{port}/udp`
* **Criticality & Continuity Targets:**
  * **Tier:** **Tier 1 (Critical)** — *[Reason, e.g., Core DNS/Auth dependency]*
  * **RTO (Max Downtime):** `{15 minutes}`
  * **RPO (Max Data Loss):** `{24 hours}`
* **Dependencies & Blast Radius:**
  * **Upstream Dependencies:** *[What must be healthy before this starts, e.g., `[[RUN-001_Pihole]]`, NFS Storage]*
  * **Downstream Impact:** *[What breaks across the lab if this service stops]*

---

## 2. Zero Trust & Security Controls

* **Access & Ingress Control:**
  * **Tailscale ACL Tag:** `tag:{service-tag}` *(Accessible only by `tag:admin` / `tag:homelab-client`)*
  * **Exposure Boundary:** Internal Tailscale mesh / LAN only; **zero WAN ports exposed** on Perimeter-Gateway.
  * **Host Firewall:** Restricted to required ports (`{port}/tcp`) from authorized VLANs only.
* **Identity & Secrets Management:**
  * **Authentication:** *[e.g., Local Admin + TOTP MFA / OIDC / SSH Key-only]*
  * **Secrets Location:** Vaultwarden > `Homelab / {Plane} / {Service Name}` *(Zero secrets committed to Git)*
* **Data Protection & Internal PKI:**
  * **Data Classification:** `Internal Configs` / `Sensitive (Credentials/PII)`
  * **Persistent Paths:** `/opt/{service}/data`, `/etc/{service}/`
  * **TLS Certificate:** Issued by Internal Root CA (`*.{lab}.internal`); renewed via `{method/cron}`.
* **Telemetry & Monitoring:**
  * **SIEM Integration:** Wazuh agent active; logs forwarded to Node 2 (`[[RUN-00X_Wazuh]]`).
  * **Health Probe:** Monitored via Uptime Kuma (`60s` interval on `https://{service}.{lab}.internal/health`).

---

## 3. Steady-State Operations & Maintenance

*Repeatable procedures for routine verification, patching, and backup checks. (For initial build steps, see `[[WS-002]]`; for IaC definitions, see `Automation/ansible/roles/{service}`).*

### 3.1 Health Verification
Confirm the microservice is operating normally:
1. Check green status in Uptime Kuma dashboard.
2. Verify service/container state via CLI:
   ```bash
   # Systemd service check:
   sudo systemctl status {service-name} --no-pager

   # Or Docker Compose stack check:
   docker compose -f /opt/{service}/docker-compose.yml ps
   ```
3. Confirm active listening socket and Wazuh agent heartbeat:
   ```bash
   sudo ss -tulpn | grep {port}
   sudo systemctl is-active wazuh-agent
   ```

### 3.2 Routine Updates & Patching
* **Patch Cadence:** Monthly *(First Sunday maintenance window)* or out-of-band for critical CVEs.
* **Pre-Change Checklist:**
  * [ ] Confirm recent PBS backup exists (`< 24h`) or trigger manual PBS snapshot on Node 1.
  * [ ] Review upstream release notes for breaking changes.
* **Execution Steps:**
  ```bash
  # Via Ansible controller (preferred):
  ansible-playbook -i inventory/prod.yml playbooks/update_{service}.yml

  # Or manual container update:
  cd /opt/{service} && docker compose pull && docker compose up -d
  ```
* **Post-Change Validation:**
  * [ ] Run **Section 3.1 (Health Verification)**.
  * [ ] Log change in **Section 5 (Change & Audit Log)** and commit sanitized state to Git.

### 3.3 Backup & 3-2-1 Verification
* **Primary Snapshot (Tier 1):** Automated daily PBS job (`01:00`) to Node 2 (`pbs.{lab}.internal`).
* **Config Dump (Tier 2):** Encrypted Restic backup of `/opt/{service}/` (`02:00`).
* **Off-Site Copy (Tier 3):** Automated Rclone sync to encrypted Encrypted-Cloud-Storage vault (`03:00`).

---

## 4. Service-Level Triage & Recovery

*Scoped strictly to **single-service failures** while the underlying Proxmox/Ubuntu host remains healthy.*

> **Escalation Rule:** If the underlying host (`Node 1`) is unreachable or multiple guests fail simultaneously, **stop here** and execute `[[DR-001_Node1_Control]]`.

### 4.1 Triage & Log Inspection
1. Connect to guest via Tailscale SSH: `ssh {user}@{service-host}`
2. Check local resource exhaustion (CPU, RAM, disk full):
   ```bash
   df -h && free -m && uptime
   ```
3. Inspect recent error logs:
   ```bash
   journalctl -u {service-name} -n 50 --no-pager
   # Or: docker logs --tail 50 {container-name}
   ```

### 4.2 Remediation Playbooks
* **Scenario A — Service Hung / Unresponsive:**
  1. Restart the application/container:
     ```bash
     sudo systemctl restart {service-name}
     # Or: docker compose -f /opt/{service}/docker-compose.yml restart
     ```
  2. Validate recovery using **Section 3.1**.
* **Scenario B — Bad Update / Corrupted Config:**
  1. Roll back to the pre-change PBS snapshot on Node 1 via Proxmox Web UI (`Backup -> Restore`) or CLI:
     ```bash
     pct restore {vmid} pbs:backup/ct/{vmid}/{timestamp} --force
     ```
  2. Boot guest and validate recovery using **Section 3.1**.
* **Scenario C — Suspected Compromise (Zero Trust Containment):**
  1. Immediately revoke/quarantine the node's Tailscale ACL tag in Tailscale Admin Console.
  2. Stop the guest (`pct stop {vmid}` or `qm stop {vmid}`) to preserve memory/disk state for Wazuh log analysis before rebuilding from clean IaC.

---

## 5. Change & Audit Log

*Tracks post-implementation changes, periodic reviews, and DR restore tests.*

| Date | Version | Change / Audit Summary | Backup Verified? | Author |
| :--- | :--- | :--- | :---: | :--- |
| 2026-12-01 | `0.1.0` | Initial runbook drafted post-`WS-002` validation | Yes | @{user} |
