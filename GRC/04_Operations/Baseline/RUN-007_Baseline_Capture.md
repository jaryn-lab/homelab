---
doc_id: RUN-007
title: System & GRC Baseline Capture Runbook
category: operations
status: Active
version: 1.1.0
created: 2026-12-28
last_reviewed: 2027-01-01
tags: [runbook, proxmox, ubuntu, docker, baseline]
criticality: Tier-2
rto: 15m
rpo: 24h
---

# RUN-007: System & GRC Baseline Capture Operational Runbook

**Status:** Active | **Node:** All Hosts & Guests | **Guest:** All VMs & LXCs | **Origin:** [[WS-001_Proxmox_Baseline]]
**OPSEC & Placeholder Notice:** Generated baseline reports contain sensitive host identifiers, internal IP addressing (`192.168.{vlan}.{host}`), open sockets, and local security postures. All `.md` audit outputs stored in `/var/log/baseline/` are strictly isolated from Git version control and backed up exclusively to encrypted private storage.

## 1. Service Profile & Blast Radius

- **Purpose:** Deploy and execute an automated capability-based audit script (`baseline.sh`) across all hypervisors, bare-metal servers, VMs, and LXCs to capture point-in-time system configurations and detect configuration drift.
- **Runtime & Storage Specs:**
  - **Script Path:** `/usr/local/sbin/baseline.sh` (`chmod 750`, owned by `root:root`)
  - **Output Directory:** `/var/log/baseline/` (`chmod 750`)
  - **Report Naming:** `base-{hostname}-YYYY-MM-DD[-{tag}].md` (`chmod 600`)
  - **Supported Platforms:** Proxmox VE, Proxmox Backup Server, Ubuntu Server, Kali Linux, LXC/Docker guests
- **Continuity Targets:**
  - **Tier:** **Tier 2 (Operational Audit)**
  - **RTO / RPO:** 15m / 24h
- **Blast Radius:**
  - **Upstream:** Root privileges (`sudo`), local OS utilities
  - **Downstream:** Read-only system inspection; zero impact on running services

## 2. Zero Trust & Security Controls

- **Access & File Hardening:**
  - **Script Execution:** Restricted to `root` / `sudo` users (`EUID -eq 0` enforced at startup).
  - **Output Confidentiality:** Reports enforce `chmod 600` so unprivileged service accounts cannot read local socket, user, or firewall maps.
- **Data Classification & Off-Site Sync:**
  - **Classification:** Sensitive Internal State.
  - **Backup Strategy:** Swept from `/var/log/baseline/` to encrypted off-site storage via Restic/Rclone.

## 3. Baseline Deployment & Execution Steps

*Repeatable procedures for installing `baseline.sh`, capturing build milestones, and running routine drift audits.*

### 3.1 Deploy Script on Target Host or Guest

*Run via SCP via Powershell or Linux console (recommended):*
```bash
# 1. Identify script path - ./Automation/Baseline/baseline.sh

# 2. Secure copy to node
scp ./Automation/Baseline/baseline.sh {admin-user}@IP:

# 3. Move from {admin-user} -> /usr/local/sbin/
sudo mv baseline.sh /usr/local/sbin

# 4. Enforce root ownership and executable permissions
sudo chown root:root /usr/local/sbin/baseline.sh
sudo chmod 750 /usr/local/sbin/baseline.sh
```

*Run via SSH or console as `{admin-user}`:*

```bash
# 1. Create script file in system admin binary path
sudo nano /usr/local/sbin/baseline.sh
# (Paste contents from Automation/Baseline/baseline.sh)

# 2. Enforce root ownership and executable permissions
sudo chown root:root /usr/local/sbin/baseline.sh
sudo chmod 750 /usr/local/sbin/baseline.sh
```

### 3.2 Capture Milestone Snapshot (Post-Build)

*Run immediately after completing any OS install or microservice deployment:*

```bash
# Syntax: sudo baseline.sh <milestone-tag>
sudo baseline.sh init      # Day-0 OS baseline (RUN-001 / RUN-002)
sudo baseline.sh pi        # Post Pi-hole deployment (RUN-003)
sudo baseline.sh npm       # Post Nginx Proxy Manager deployment (RUN-004)
sudo baseline.sh tail      # Post Tailscale ZTNA enrollment
```

### 3.3 Routine Configuration Drift Audit

*Run periodically without arguments to generate a DTG snapshot and inspect terminal `diff` output:*

```bash
sudo baseline.sh
```

## 4. Smoke Test

- **Dry-Run & Permission Verification:** 
  - Execute `sudo baseline.sh smoke`
    - Verify output file exists in `/var/log/baseline/` with `-rw-------` (`600`) permissions
  - Remove test file (`sudo rm /var/log/baseline/base-*-smoke.md`).

## 5. Post-Build Validation Checklist

**Target Host / Guest Terminal:**

```bash
ls -la /usr/local/sbin/baseline.sh          # Expected: -rwxr-x--- root root
sudo baseline.sh init                       # Expected: "Baseline saved (mode 600): /var/log/baseline/base-<host>-YYYY-MM-DD-init.md"
sudo ls -la /var/log/baseline/              # Expected: directory 750, report file -rw------- (600)
```

- [ ] Confirm `baseline.sh` is committed to `Automation/Baseline/baseline.sh` (sanitized template only; zero production reports committed).
- [ ] Verify `/var/log/baseline/` is included in encrypted off-site backup sweep (`Restic` / `Rclone`).
- [ ] Record and update `GRC-000` & active Workstream log.

## 6. Remediation Playbooks

- **Scenario A — Unauthorized Configuration Drift Detected in `diff`:**
  1. Inspect changed lines in terminal `diff` output (new listening sockets, modified `sshd -T` posture, unexpected `sudo` members, or altered `DOCKER-USER` chains).
  2. Cross-reference against approved Change Management (`05_Change_Management/`) and recent runbook executions.
  3. If unauthorized, revert modified config files from backup, restart affected services, and re-run `sudo baseline.sh` to verify clean state.

- **Scenario B — `/var/log/baseline/` Disk Consumption Growth:**
  1. Connect to terminal and check directory size:
     ```bash
     sudo du -sh /var/log/baseline/ && sudo ls -lt /var/log/baseline/
     ```
  2. Confirm snapshots are synced to off-site encrypted storage, then prune routine untagged snapshots older than 90 days while retaining milestone-tagged baselines (`*-init.md`, `*-pi.md`, etc.):
     ```bash
     sudo find /var/log/baseline/ -maxdepth 1 -type f -name "base-*-????-??-??.md" -mtime +90 -delete
     ```

- **Scenario C — Script Execution Fails (`Permission denied` or `command not found`):**
  1. Verify root execution (`sudo baseline.sh`) and file mode (`sudo chmod 750 /usr/local/sbin/baseline.sh`).
  2. Check line endings if copied from a Windows workstation (`sudo sed -i 's/\r$//' /usr/local/sbin/baseline.sh`).

## 7. Change & Audit Log

*Tracks post-implementation changes, periodic reviews, and DR restore tests.*

| Date | Version | Change / Audit Summary | Backup Verified? |
| :--- | :--- | :--- | :--- |
| 2027-01-01 | 1.1.0 | Validated runbook for baseline capture | Yes |
| 2026-12-28 | 1.0.0 | Initial runbook drafted for capability-based baseline capture (`baseline.sh`) | No |

<center>
<strong>— END OF QUICK RUNBOOK  —</strong>
</center>