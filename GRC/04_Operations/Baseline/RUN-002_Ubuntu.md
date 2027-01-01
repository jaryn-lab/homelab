---
doc_id: RUN-002
title: "Ubuntu Installation & Host Hardening Runbook"
category: operations
status: Active 
version: 1.0.0
created: 2026-12-01
last_reviewed: 2026-12-31
tags: [runbook, proxmox, hardening, node-1, node-2]
criticality: Tier-1 # Tier-1 (Critical) | Tier-2 (High) | Tier-3 (Low)
rto: "30m"
rpo: "24h"
---

# RUN-002: Ubuntu OS Install Operational Runbook

> **Status:** Active | **Node:** `pve-node-01` | **Guest:** N/A | **Origin:** `[[WS-002_Edge_Services]]` 
> **OPSEC & Placeholder Notice:** The IP subnets (`192.168.{vlan}.{host}`), domain examples (`*.{lab}.internal`), and illustrative host placements documented below are sanitized reference models intended to illustrate segmentation logic. Actual production deployments utilize an isolated, non-default multi-site addressing scheme maintained strictly offline.

## 1. Service Profile & Blast Radius

* **Purpose:** Deploy and harden a standardized Ubuntu Server 24.04 LTS base image for virtual machines and bare
metal nodes before deploying microservices.
* **Runtime & Network Specs:**
  * **Host Baseline:** TBD
  * **Sanitized IP / VLAN:** `192.168.{vlan}.Y` (VLAN `{id}` — `{Zone Name}`)
  * **Internal FQDN:** `https://{service}.{lab}.internal`
  * **Resource Allocation:** TBD
  * **Listening Ports:** `:22/tcp`
* **Criticality & Continuity Targets:**
  * **Tier:** **Tier 1 (Critical)** — *core service dependencies*
  * **RTO (Max Downtime):** `{30 minutes}`
  * **RPO (Max Data Loss):** `{24 hours}`
* **Dependencies & Blast Radius:**
  * **Upstream Dependencies:** *Hardware resources, WAN*
  * **Downstream Impact:** *Hosts Guests*

---

## 2. Zero Trust & Security Controls

* **Access & Ingress Control:**
  * **Tailscale ACL Tag:** `tag:{service-tag}` *(Accessible only by `tag:admin` / `tag:homelab-client`)*
  * **Exposure Boundary:** Internal Tailscale mesh / LAN only; **zero WAN ports exposed** on Perimeter-Gateway.
  * **Host Firewall:** Restricted to required ports (`:443/tcp` & `:22/tcp`) from authorized VLANs only.
* **Identity & Secrets Management:**
  * **Authentication:** *[e.g., Local Admin + TOTP MFA / OIDC / SSH Key-only] **(TBD)***
  * **Secrets Location: TBD** Vaultwarden > `Homelab / {Plane} / {Service Name}` *(Zero secrets committed to Git)*
* **Data Protection & Internal PKI:**
  * **Data Classification:** `Internal Configs` / `Sensitive (Credentials/PII)`
  * **Persistent Paths: N/A** `/opt/{service}/data`, `/etc/{service}/`
  * **TLS Certificate: TBD** Issued by Internal Root CA (`*.{lab}.internal`); renewed via `{method/cron}`.
* **Telemetry & Monitoring:**
  * **SIEM Integration: TBD** Wazuh agent active; logs forwarded to Node 2 (`[[RUN-00X_Wazuh]]`).
  * **Health Probe: TBD** Monitored via Uptime Kuma (`60s` interval on `https://{service}.{lab}.internal/health`).

---

## 3. Ubuntu Installation Steps

*Repeatable procedures for routine verification, patching, and backup checks.*

### 3.1 Health Verification
* **Option A (Proxmox VM):** Confirm VM Settings 
  * [ ] Set machine to `q35`
  * [x] BIOS to `OVMF` (disable Secure Boot Keys)
  * [x] Disk controller to `VirtIO SCSI single`
  * [x] Network to VirtIO (`vmbr0`)
  * [x] Enable guest agent option
* **Option B (Bare Metal):** Confirm Pre-install BIOS / UEFI Checklist
  * [ ] **Virtualization:** Enable `Intel VT-x` and `VT-d` (`AMD-V` / `IOMMU`)
  * [ ] Secure Boot: Set to `Disable` (prevents unsigned kernel module/bootloader blocks)
  * [ ] **Power Recovery:** Set **Restore on AC Power Loss** to `Power On`
  * [ ] **Boot Order:** Set USB / Ventoy drive first for installation

### 3.2 Installer Wizard Settings

* **Boot:** Boot into Ubuntu Server
* **Target Disk (Opt B):** Select internal NVMe SSD (`ext4` default for single-disk nodes; `ZFS RAID0` only if dedicating full NVMe to ZFS snapshots).
* **Hostname (FQDN):** `{hostname}.{lab}.internal`
* **Management IP:** Static IP reserved on Perimeter-Gateway (`192.168.{vlan}.Y/24`).
* **Gateway & DNS:** Point both to Perimeter-Gateway router IP (`192.168.{vlan}.1`) *(update DNS to Pi-hole in `WS-002`)*.
* **OpenSSH Server:** Select `Install Openssh server` or SSH won't start 
* **Admin User:** Follow prompts to create non-root (`sudo`) user


### 3.3 System Updates
*Run via local console or initial SSH {admin-user} immediately after first boot:*

```bash
sudo apt update

# VM only
sudo apt install -y qemu-guest-agent
sudo systemctl enable --now qemu-guest-agent
##

sudo apt full-upgrade -y

# Cap Ubuntu systemd journal logs (max 200MB total)
sudo mkdir -p /etc/systemd/journald.conf.d
sudo tee /etc/systemd/journald.conf.d/00-size-limit.conf > /dev/null << 'EOF'
[Journal]
SystemMaxUse=200M
EOF
sudo systemctl restart systemd-journald
```

---

### 3.4 Additional Non-Root Admin 
> **Note:** Install wizard already created non-root admin. Only do this for multiple users.
```bash 
sudo adduser {admin-user}
sudo usermod -aG sudo {admin-user} 

# VALIDATE {admin-user}
ssh {admin-user}@192.168.{vlan}.Y
whoami && sudo whoami      # Expected: {admin-user} | root
```

### 3.5 SSH Harden 
> **Close all shell instances, and log back in as {admin-user}**

**Create Key-Pair:** This is the device you plan to SSH from. (***DO NOT** generate key pair on this Ubuntu*)
**Windows Powershell:**
```powershell
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_{id} -C "user@{id}"
Get-Content ~/.ssh/id_ed25519_{id}.pub | ssh {admin-user}@192.168.{vlan}.Y `
"mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"

### **Validate SSH:**
ssh -i ~/.ssh/id_ed25519_{id} {admin-user}@192.168.{vlan}.Y
# Expected: Prompt for passphrase
``` 
*(Linux key copy & ~/.ssh/config shorthand => see **Section 8.5**)*

**Re-configure `sshd_config`:**
```bash 
# Create high-priority SSH hardening drop-in config
sudo tee /etc/ssh/sshd_config.d/00-ssh-baseline.conf > /dev/null << 'EOF'
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
EOF

# Validate syntax and reload SSH service
sudo sshd -t && sudo systemctl reload ssh

```

### 3.6 Native Firewall `ufw`
> **Note:** `Docker` runs in front of `ufw`, so rules in `ufw` will not apply to `Docker` 

```bash
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow from 192.168.{vlan}.0/24 to any port 22 proto tcp
sudo ufw --force enable 
```

### 3.7. Configure Docker Container

```bash
# 1. Install prerequisites and add Docker's official GPG key
sudo apt update && sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# 2. Add Docker repository to Apt sources
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 3. Install Docker Engine, CLI, and Compose plugin
sudo apt update && sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 4. Cap Docker container logs (max 30MB per container: 3 files x 10MB)
sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF
sudo systemctl restart docker

# 5. Grant non-root admin user access to Docker (requires re-login to take effect)
sudo usermod -aG docker {admin-user}
```

### 3.8 Internal v External Services
* **Verify open ports and active services:**
```bash
# Disable non-applicable services and Verify remaining non-loopback Ports - 127.0.0.* & [::1] are loopback
sudo systemctl disable --now ModemManager.service multipathd.service udisks2.service unattended-upgrades.service upower.service
sudo ss -tulpn | grep -v "127.0.0." | grep -v "\[::1\]"
  # Expected: ports 22
```
---

## 4. Smoke Test 

* **System Reboot:** In Proxmox VE (or node itself), reboot the system. Confirm persistence by completing **Section 5**.

---

## 5. Post-Build Validation Checklist
**Ubuntu WebUI / Terminal Console:**
```bash
ip -br a && ping -c 2 8.8.8.8
  # Expected: Static IP on interface & 0% packet loss
sudo ufw status
  # Expected: Status: active (22/tcp ALLOW IN from 192.168.{vlan}.0/24)
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication|maxauthtries|addressfamily|pubkeyauthentication"
  # Expected: no | no | 3 | inet | yes
sudo ss -tulpn | grep -v "127.0.0." | grep -v "\[::1\]"
  # Expected: ports 22
sudo systemctl list-units --type=service --state=running
  # Expected: 18 loaded units listed
systemctl is-active ssh docker ufw unattended-upgrades qemu-guest-agent
  # Expected: active (omit qemu-guest-agent on Bare Metal)
docker run --rm hello-world
  # Expected: "Hello from Docker!" (confirms runtime, DNS & non-root group)
docker info --format '{{.LoggingDriver}}'
  # Expected: json-file (verifies /etc/docker/daemon.json loaded without syntax errors)
journalctl --disk-usage
  # Expected: Archived and active journals take up <= 200.0M
lsb_release -ds && uname -r
  # Record exact Ubuntu release & kernel version in WS-002
```

**Windows / Linux Terminal:**
```bash
ssh -i ~/.ssh/id_ed25519_{id} -o PubkeyAuthentication=no {admin-user}@192.168.{vlan}.Y
  # Expected: Permission Denied
ssh -i ~/.ssh/id_ed25519_{id} -o PubkeyAuthentication=no root@192.168.{vlan}.Y
  # Expected: Permission Denied
ssh -i ~/.ssh/id_ed25519_{id} {admin-user}@192.168.{vlan}.Y
  # Expected: Key Passphrase Prompt (NOT user password)
```

* [x] Create Backup of host configs: `/etc/ssh/sshd_config.d/00-ssh-baseline.conf`, `/etc/netplan/`, `/etc/docker/daemon.json`, & `/etc/systemd/journald.conf.d/00-size-limit.conf`
* [x] Record and update `GRC-000` & `WS-002`
---

## 6 Remediation Playbooks
* **Scenario A — Core Daemon / Runtime Unresponsive (`docker`, `ssh`, `qemu-guest-agent`):**
  1. Restart the unresponsive service:
     ```bash
     # Restart Docker engine and container runtime
     sudo systemctl restart docker containerd
     # Or restart SSH / QEMU Guest Agent (VM only)
     sudo systemctl restart ssh qemu-guest-agent
     ```
  2. Escalate if service fails to recover: `reboot` → `sudo apt install --reinstall docker-ce` (or affected package) → validate via **Section 5**.


* **Scenario B — SSH / Firewall (`ufw`) Lockout:**
  1. Connect via Proxmox Web Console (VM) or physical keyboard/monitor (Bare Metal):
     ```bash
     # Temporarily disable firewall
     sudo ufw disable
     # Validate SSH syntax and fix rules (ufw allow from 192.168.{vlan}.0/24 to any port 22 proto tcp)
     sudo sshd -t && sudo systemctl reload ssh
     # Re-enable firewall
     sudo ufw --force enable
     ```
  2. Revalidate via **Section 5**.

* **Scenario C — Root Disk / Storage Full (100% Utilization):**
  1. Connect to terminal:
     ```bash
     # Check filesystem usage and Docker disk consumption
     df -h && docker system df
     # Reclaim emergency space (OS caches + unused Docker images/build cache)
     sudo apt clean
     sudo journalctl --vacuum-time=3d
     docker system prune -af
     ```
  2. Revalidate via **Section 5**.

* **Scenario D — Static IP / Netplan Network Loss:**
  1. Connect via Proxmox Web Console (VM) or physical keyboard/monitor (Bare Metal):
     ```bash
     # Inspect active interface names and Netplan config
     ip -br a && sudo nano /etc/netplan/*.yaml
     # Test and apply network configuration safely
     sudo netplan try && sudo netplan apply
     ```
  2. Revalidate via **Section 5**.

---


## 7. Change & Audit Log

*Tracks post-implementation changes, periodic reviews, and DR restore tests.*

| Date | Version | Change / Audit Summary | Backup Verified? |
| :--- | :--- | :--- | :---: |
| 2026-12-03 | `1.0.0` | Initial runbook drafted post-`WS-001` validation | No |

---
<p align="center"><strong>— END OF QUICK RUNBOOK // REFERENCE & WALKTHROUGH BELOW —</strong></p>

---

## 8. Detailed Step-By-Step: Proxmox Installation

### 8.1 Health Verification 

### 8.2 Installer Wizard Settings 

### Step 8.3 System Updates
*Run via local console or initial SSH {admin-user} immediately after first boot:*

```bash
# Download update package lists (if any)
sudo apt update

# VM only - install the qemu agent for Proxmox VE, start the daemon
sudo apt install -y qemu-guest-agent
sudo systemctl enable --now qemu-guest-agent

# Upgrade the system and set timezone
sudo apt full-upgrade -y

## Cap Ubuntu systemd journal logs (max 200MB total) - prevents large log files

# Create config directory for systemd logs 
sudo mkdir -p /etc/systemd/journald.conf.d
# Creates file, and writes the following lines into that file
sudo tee /etc/systemd/journald.conf.d/00-size-limit.conf > /dev/null << 'EOF'
[Journal]
SystemMaxUse=200M
EOF
# Restart the daemon
sudo systemctl restart systemd-journald
```

### 8.4 Additional Non-Root Admin 
> **Note:** Install wizard already created non-root admin. Only do this for multiple users.
```bash 
# Creates new user
sudo adduser {admin-user}
# Adds user to Sudo Group (now has admin privileges)
sudo usermod -aG sudo {admin-user} 

# VALIDATE {admin-user}
ssh {admin-user}@192.168.{vlan}.Y
whoami && sudo whoami      # Expected: {admin-user} | root
```

### 8.5 SSH Harden 
> **Close all shell instances, and log back in as {admin-user}**

**Create Key-Pair:** This is the device you plan to SSH from. (***DO NOT** generate key pair on this Ubuntu*)
**Linux Workstation:**
```bash
# Create a dedicated key for management device - id_ed25519_{ID} 
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_{id} -C "user@{id}"
# Copy public key to Ubuntu Server 
ssh-copy-id -i ~/.ssh/id_ed25519_{id}.pub {admin-user}@192.168.{vlan}.Y

### SSH Short Hand

# Append host configuration to ~/.ssh/config
cat << 'EOF' >> ~/.ssh/config

Host {id}
    HostName 192.168.{vlan}.Y
    User {admin-user}
    IdentityFile ~/.ssh/id_ed25519_{id}
    IdentitiesOnly yes
EOF

# Enforce required permissions
chmod 600 ~/.ssh/config
```
**Windows Workstation:**
```powershell
# Create a dedicated key for management device - id_ed25519_{ID} 
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_{id} -C "user@{id}"
# Copy public key to Ubuntu Server 
Get-Content ~/.ssh/id_ed25519_{id}.pub | ssh {admin-user}@192.168.{vlan}.Y `
"mkdir -p ~/.ssh && chmod 700 ~/.ssh && cat >> ~/.ssh/authorized_keys && chmod 600 ~/.ssh/authorized_keys"

### SSH Short Hand

# Ensure ~/.ssh directory exists and append config
New-Item -ItemType Directory -Force -Path ~/.ssh | Out-Null
Add-Content -Path ~/.ssh/config -Value @"

Host {id}
    HostName 192.168.{vlan}.Y
    User {admin-user}
    IdentityFile ~/.ssh/id_ed25519_{id}
    IdentitiesOnly yes
"@
```

**Validate SSH:**
```bash
# From linux terminal or windows powershell 
ssh -i ~/.ssh/id_ed25519_{id} {admin-user}@192.168.{vlan}.Y

# Shorthand
ssh {id}

# Expected: Prompt for passphrase
``` 

**Re-configure `sshd_config`:**
```bash 
# login as {admin-user} on Ubuntu Server
# Create high-priority SSH hardening drop-in config
sudo tee /etc/ssh/sshd_config.d/00-hardening.conf > /dev/null << 'EOF'
PermitRootLogin no
PasswordAuthentication no
PubkeyAuthentication yes
MaxAuthTries 3
EOF
sudo sshd -t                                            # Validate syntax
sudo systemctl reload ssh                               # Reload ssh w/o dropping active session
```

### 8.6 Native Firewall `ufw`
> **Note:** `Docker` runs in front of `ufw`, so rules in `ufw` will not apply to `Docker`.  
> Explicit `ufw` rules are evaluated **top-to-bottom (first match wins)**, while `default` policies act as the final catch-all fallback if no explicit rule matches.

```bash
# Deny any request into the system
sudo ufw default deny incoming
# Allow any request out of the system
sudo ufw default allow outgoing
# Allow NETWORK to anything on PORT 22 TCP
sudo ufw allow from 192.168.{vlan}.0/24 to any port 22 proto tcp
# Force Start 
sudo ufw --force enable 
```

### 8.7. Configure Docker Container

```bash
# 1. Install prerequisites and add Docker's official GPG key
sudo apt update && sudo apt install -y ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# 2. Add Docker repository to Apt sources
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 3. Install Docker Engine, CLI, and Compose plugin
sudo apt update && sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 4. Cap Docker container logs (max 30MB per container: 3 files x 10MB)
sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF
sudo systemctl restart docker

# 5. Grant non-root admin user access to Docker (requires re-login to take effect)
sudo usermod -aG docker {admin-user}
```
---

### 8.8 Internal v External Services
* **Verify open ports and active services:**
```bash
# Identify all open ports (loopback + external)
sudo ss -tulpn   # Expected: ports 53, 323, 22

# Identify active running services 
sudo systemctl list-units --type=service --state=running
  # Expected: 23 loaded units listed -- *See table below to explain the services*

# Disable non-applicable services and Verify remaining non-loopback Ports - 127.0.0.1 & [::1] are loopback
sudo systemctl disable --now ModemManager.service multipathd.service udisks2.service unattended-upgrades.service upower.service
sudo ss -tulpn | grep -v "127.0.0." | grep -v "\[::1\]"
  # Expected: ports 22
sudo systemctl list-units --type=service --state=running
  # Expected: 18 loaded units listed
```

* **Active Systemd Services Baseline (`systemctl list-units --type=service --state=running`):**

    | Service Unit | Category / Plane | Function / Purpose | Phase 1 Action & Re-Enable Trigger |
    | :--- | :--- | :--- | :--- |
    | `chrony.service` | OS Core / Time | NTP client/server that keeps system clocks synchronized for valid TLS/PKI certificates and accurate SIEM logs. | **Keep** (Mandatory) |
    | `containerd.service` | Container Runtime | Low-level container lifecycle runtime daemon that manages container execution, storage, and networking beneath Docker. | **Keep** (Mandatory for Docker) |
    | `cron.service` | OS Core / Scheduling | Executes scheduled background jobs, system maintenance, and log rotation tasks. | **Keep** (Mandatory) |
    | `dbus.service` | OS Core / IPC | System message bus allowing systemd and background daemons to communicate locally. | **Keep** (Mandatory) |
    | `docker.service` | Container Runtime | Primary Docker Engine daemon managing containers, images, volumes, and bridge networks. | **Keep** (Mandatory) |
    | `getty@tty1.service` | OS Core / Console | Manages the local console login prompt (`tty1`) for emergency out-of-band recovery via Proxmox Web Console. | **Keep** (Mandatory) |
    | `ModemManager.service` | Hardware / Broadband | Manages cellular/3G/4G/5G mobile broadband modems and serial data connections. | **Disable** (`systemctl disable --now`) — Unused on virtualized Ethernet VM. Re-enable *only* if passing through a USB cellular modem. |
    | `multipathd.service` | Storage (SAN) | Manages redundant paths to enterprise Fiber Channel or iSCSI storage arrays. | **Disable** (`systemctl disable --now`) — Unused on single-disk VM. Re-enable *only* if attaching dual-path SAN storage. |
    | `networkd-dispatcher.service` | OS Core / Network | Executes custom hook scripts in response to network interface state changes from `systemd-networkd`. | **Keep** (Mandatory) |
    | `polkit.service` | Security / Access | Authorization manager that mediates privilege checks for unprivileged processes communicating with system services. | **Keep** (Mandatory) |
    | `qemu-guest-agent.service` | Hypervisor / Integration | Communicates with Proxmox VE over a virtual serial channel to report guest IP addresses and execute clean shutdowns/snapshots. | **Keep** (Mandatory on VMs; omit on Bare Metal) |
    | `rsyslog.service` | OS Core / Logging | Traditional syslog daemon that writes plain-text system and auth logs to `/var/log/` for local auditing and Wazuh ingestion. | **Keep** (Mandatory) |
    | `snapd.service` | OS Core / Packaging | Background daemon that manages Snap packages and core Ubuntu system snaps. | **Keep** (Mandatory on standard Ubuntu) |
    | `ssh.service` | Security / Access | OpenSSH server daemon (`:22/tcp`) hardened via `00-hardening.conf` for key-only administrative CLI access. | **Keep** (Mandatory) |
    | `systemd-journald.service` | OS Core / Logging | Core systemd structured logging daemon (capped at `200M` via `00-size-limit.conf`); collects kernel, service, and auth logs. | **Keep** (Mandatory) |
    | `systemd-logind.service` | OS Core / Access | Manages user login sessions, seats, and privilege scopes across SSH and console terminals. | **Keep** (Mandatory) |
    | `systemd-networkd.service` | OS Core / Network | Core network management daemon that applies static IP, gateway, and interface configurations from `/etc/netplan/`. | **Keep** (Mandatory) |
    | `systemd-resolved.service` | OS Core / DNS | Local DNS stub resolver (`127.0.0.53:53`) and caching forwarder for host name resolution. | **Keep** (Mandatory for base OS; disable stub listener in `WS-002` *only* when binding Pi-hole to `:53`) |
    | `systemd-udevd.service` | OS Core / Hardware | Kernel device manager that dynamically detects and configures VirtIO disks, NICs, and virtual hardware. | **Keep** (Mandatory) |
    | `udisks2.service` | Storage / Desktop | D-Bus daemon that queries and auto-mounts removable USB drives and desktop storage media. | **Disable** (`systemctl disable --now`) — Unused on headless server VM. Re-enable *only* if auto-mounting hot-plugged USB drives. |
    | `unattended-upgrades.service` | OS Core / Patching | Automated background daemon that downloads and installs `apt` security upgrades without manual approval. | **Disable** (`systemctl disable --now`) — Disabled per change-control policy so all OS updates are manually validated. |
    | `upower.service` | Hardware / Power | D-Bus daemon that monitors battery levels, AC power state, and UPS devices. | **Disable** (`systemctl disable --now`) — Unused on virtualized VM with no battery or USB UPS. Re-enable *only* if attaching a USB UPS directly to this host. |
    | `user@1000.service` | OS Core / Session | Per-user systemd service manager instance for UID `1000` (`{admin-user}`), active whenever an admin SSH session runs. | **Keep** (Managed automatically by systemd) |

---

## 9. Detailed Step-By-Step: Smoke Test

* **System Reboot:** In Proxmox VE (or node itself), reboot the system. Confirm persistence by completing **Section 10**.

## 10. Detailed Step-By-Step: Post-Build Validation Checklist

**Ubuntu WebUI / Terminal Console:**
```bash
ip -br a && ping -c 2 8.8.8.8
  # Expected: Static IP on interface & 0% packet loss
sudo ufw status
  # Expected: Status: active (22/tcp ALLOW IN from 192.168.{vlan}.0/24)
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication|maxauthtries|addressfamily|pubkeyauthentication"
  # Expected: no | no | 3 | inet | yes
sudo ss -tulpn | grep -v "127.0.0." | grep -v "\[::1\]"
  # Expected: ports 22
sudo systemctl list-units --type=service --state=running
  # Expected: 18 loaded units listed
systemctl is-active ssh docker ufw unattended-upgrades qemu-guest-agent
  # Expected: active (omit qemu-guest-agent on Bare Metal)
docker run --rm hello-world
  # Expected: "Hello from Docker!" (confirms runtime, DNS & non-root group)
docker info --format '{{.LoggingDriver}}'
  # Expected: json-file (verifies /etc/docker/daemon.json loaded without syntax errors)
journalctl --disk-usage
  # Expected: Archived and active journals take up <= 200.0M
lsb_release -ds && uname -r
  # Record exact Ubuntu release & kernel version in WS-002
```

**Windows / Linux Terminal:**
```bash
ssh -i ~/.ssh/id_ed25519_{id} -o PubkeyAuthentication=no {admin-user}@192.168.{vlan}.Y
  # Expected: Permission Denied
ssh -i ~/.ssh/id_ed25519_{id} -o PubkeyAuthentication=no root@192.168.{vlan}.Y
  # Expected: Permission Denied
ssh -i ~/.ssh/id_ed25519_{id} {admin-user}@192.168.{vlan}.Y
  # Expected: Key Passphrase Prompt (NOT user password)
```

* [ ] Create Backup of host configs: `/etc/ssh/sshd_config.d/00-ssh-baseline.conf`, `/etc/netplan/`, `/etc/docker/daemon.json`, & `/etc/systemd/journald.conf.d/00-size-limit.conf`
* [ ] Record and update `GRC-000` & `WS-002`
