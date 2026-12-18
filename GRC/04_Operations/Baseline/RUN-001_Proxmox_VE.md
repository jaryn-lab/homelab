---
doc_id: RUN-001
title: "Proxmox VE Bare-Metal Installation & Host Hardening Runbook"
category: operations
status: Active 
version: 1.0.0
created: 2026-12-01
last_reviewed: 2026-12-03
tags: [runbook, proxmox, hardening, node-1, node-2]
criticality: Tier-1 # Tier-1 (Critical) | Tier-2 (High) | Tier-3 (Low)
rto: "30m"
rpo: "24h"
---

# RUN-001: Proxmox VE OS Install Operational Runbook

> **Status:** Active | **Node:** `pve-node-01` | **Guest:** N/A | **Origin:** `[[WS_001_Proxmox_Baseline]]` 
> **OPSEC & Placeholder Notice:** The IP subnets (`192.168.{vlan}.{host}`), domain examples (`*.{lab}.internal`), and illustrative host placements documented below are sanitized reference models intended to illustrate segmentation logic. Actual production deployments utilize an isolated, non-default multi-site addressing scheme maintained strictly offline.

## 1. Service Profile & Blast Radius

* **Purpose:** Perform initial Proxmox VE bare-metal installation, BIOS/hardware validation, and host security hardening to establish a repeatable hypervisor baseline before deploying microservices.
* **Runtime & Network Specs:**
  * **Host Baseline:** Built on Node 1 - `pve-node-01`
  * **Sanitized IP / VLAN:** `192.168.{vlan}.Y` (VLAN `{id}` — `{Zone Name}`)
  * **Internal FQDN:** `https://{service}.{lab}.internal`
  * **Resource Allocation:** `N95` CPU | `16GB` RAM | `256GB` NVMe | Privileged : `No`
  * **Listening Ports:** `:8006/tcp`, `:22/tcp`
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
  * **Host Firewall:** Restricted to required ports (`:8006/tcp` & `:22/tcp`) from authorized VLANs only.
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

## 3. Proxmox Installation Steps

*Repeatable procedures for routine verification, patching, and backup checks.*

### 3.1 Health Verification
Confirm Pre-install BIOS / UEFI Checklist
* [ ] **Virtualization:** Enable `Intel VT-x` and `VT-d` (`AMD-V` / `IOMMU`)
* [ ] Secure Boot: Set to `Disable` (prevents unsigned kernel module/bootloader blocks)
* [ ] **Power Recovery:** Set **Restore on AC Power Loss** to `Power On`
* [ ] **Boot Order:** Set USB / Ventoy drive first for installation

### 3.2 Installer Wizard Settings

* **Boot:** Boot into Proxmox VE (**Install Proxmox VE (Graphical, Debug Mode)** *recommended*)
* **Target Disk:** Select internal NVMe SSD (`ext4` default for single-disk nodes; `ZFS RAID0` only if dedicating full NVMe to ZFS snapshots).
* **Hostname (FQDN):** , `pve-node1.{lab}.internal`
* **Management IP:** Static IP reserved on Perimeter-Gateway (`192.168.{vlan}.Y/24`).
* **Gateway & DNS:** Point both to Perimeter-Gateway router IP (`192.168.{vlan}.1`) *(update DNS to Pi-hole in `WS-002`)*.

### 3.3 Repository Switch & System Updates
*Run via local console, initial root SSH, or Web Console immediately after first boot:*

#### Via Web Console *(recommended)*:

* Point your browser to the IP address given during the installation and port 8006, for example: `https://192.168.{vlan}.Y:8006`
* Log in using the root (realm PAM) username and the password chosen during installation.
* Set up one of the public, less tested package repositories to get updates for security fixes, bug fixes, and new features *(if you have a subscription key, upload those instead)*.
* Check for updates: **`Updates`** => **`Refresh`** => **`Upgrade`**
* Check the IP configuration and hostname.
* Check the timezone.
* Check your Firewall settings: `disable` for now.
* Enable via `CLI` unattended security updates (`unattended-upgrades`) for Debian security patches

#### via CLI (Console or SSH): See Section 8

---

### 3.4 Non-Root Admin 

**On web console, open shell terminal:** Proxmox ships without `sudo` and defaults to `root`.
```bash
apt install sudo -y  
adduser {admin-user}
usermod -aG sudo {admin-user} 

# VALIDATE {admin-user}
ssh {admin-user}@192.168.{vlan}.Y
whoami && sudo whoami      # Expected: {admin-user} | root
```

### 3.5 SSH Harden 
> **Close all shell instances, and log back in as {admin-user}**

**Create Key-Pair:** This is the device you plan to SSH from. (***DO NOT** generate key pair on Proxmox VE*)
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
sudo cp /etc/ssh/sshd_config /etc/ssh/sshd_config.bak 
sudo nano /etc/ssh/sshd_config                          
      # PermitRootLogin prohibit-password               
      # PasswordAuthentication no 
      # MaxAuthTries 3
sudo sshd -t && sudo systemctl reload ssh 
```

### 3.6 Native Firewall `pve-firewall`
> **Note:** DO NOT INSTALL **`ufw`** on Proxmox Hosts. Configure via Web UI 

* **Datacenter** ===> **Firewall** ===> **Add(Security Rule):**
  - **SSH:** Direction `in` | Action `ACCEPT` | Protocol `tcp` | Dest. Port `:22` | Source `192.168.{vlan}.0/24`
  - **Web UI:** Direction `in` | Action `ACCEPT` | Protocol `tcp` | Dest. Port `:8006` | Source `192.168.{vlan}.0/24`
* **Datacenter** ===> **Firewall** ===> **Options:**
  - Set **Firewall**: `yes`
  - Set **Input Policy:** `DROP`
  - Set **Output Policy:** `ACCEPT`

---

## 4. Guest Lifecycle Smoke Test (LXC & VM)

* **Test Unprivileged LXC:** Create CT (`1 vCPU, 1024 MB RAM, Unprivileged: Yes, DHCP`) → Start → Console login → `ping -c 3 1.1.1.1` → Stop & Destroy.

---

## 5. Post-Build Validation Checklist
**Proxmox WebUI / Terminal Console:**
```bash
sudo pve-firewall status                               
  # Expected: Status: enabled/running
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication" 
  # Expected: both set to "prohibit-password | no"
sudo ss -tulpn                                         
  # Audit listening ports (sshd :22, pveproxy :8006)
sudo systemctl is-active unattended-upgrades ssh
  # Expected: active
pveversion                                              
  # Record exact Proxmox VE kernel & version in WS-001
```
**Windows / Linux Terminal:**
```bash
ssh -i ~/.ssh/id_ed25519_{id} -o PubkeyAuthentication=no {admin-user}@192.168.{vlan}.Y
  # Expected: Permission Denied
ssh -i ~/.ssh/id_ed25519_{id} -o PubkeyAuthentication=no root@192.168.{vlan}.Y
  # Expected: Permission Denied
ssh -i ~/.ssh/id_ed25519_{id} {admin-user}@192.168.{vlan}.Y 
  # Expected: Password Prompt (NOT `user` PASSWORD)
```
* [ ] Create Backup of host config: `/etc/pve` & `/etc/ssh/sshd_config`
* [ ] Record and update `GRC-000` & `WS-001`

---

## 6 Remediation Playbooks
* **Scenario A — Service Hung / Unresponsive:**
  1. Restart the Proxmox management services (does not interrupt running guests):
     ```bash
     # Restart the Proxmox web proxy and daemon
     sudo systemctl restart pveproxy pvedaemon
     # If cluster filesystem (/etc/pve) is unresponsive 
     sudo systemctl restart pve-cluster 
     ```
  2. Validate recovery: `reboot` | `power cycle` | `re-install OS`
* **Scenario B — Firewall Lockout:**
  1. Connect physically via keyboard/monitor:  
     ```bash
      # Temporarily stop firewall
      sudo pve-firewall stop
      # After rules are fixed in /etc/pve/firewall/cluster.fw
      sudo pve-firewall start
     ```
  2. Revalidate via **Section 5**.
* **Scenario C — Root Disk / Storage Full (100% Utilization):**
  1. Connect to terminal 
     ```bash
      # Check disk usage across root (ext4) and LVM pools 
      df -h && lvs 
      # Reclaim emergency space
      sudo apt clean
      sudo journalctl --vacuum-time=3d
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

### Step 8.3 Repository Switch & System Updates
*Run via local console, initial root SSH, or Web Console immediately after first boot:*

#### Via Web Console:

* Point your browser to the IP address given during the installation and port 8006, for example: `https://192.168.{vlan}.Y:8006`
* Log in using the root (realm PAM) username and the password chosen during installation.
* Set up one of the public, less tested package repositories to get updates for security fixes, bug fixes, and new features *(if you have a subscription key, upload those instead)*.
* Check the IP configuration and hostname.
* Check the timezone.
* Check your Firewall settings.
* Enable via `CLI` unattended security updates (`unattended-upgrades`) for Debian security patches

#### via CLI (Console or SSH):
```bash
# 1. Disable paid Enterprise PVE repo (prevents 401 Unauthorized apt errors)
sed -i 's/^deb/#deb/' /etc/apt/sources.list.d/pve-enterprise.list

# 2. Disable paid Enterprise Ceph repo (if present on Proxmox 8+)
[ -f /etc/apt/sources.list.d/ceph.list ] && sed -i 's/^deb/#deb/' /etc/apt/sources.list.d/ceph.list

# 3. Enable free No-Subscription PVE repo (uses Debian bookworm/trixie codename dynamically)
echo "deb http://proxmox.com $(. /etc/os-release && echo $VERSION_CODENAME) pve-no-subscription" \
> /etc/apt/sources.list.d/pve-no-subscription.list


# 4. Update package lists, upgrade system, and set timezone
apt install -y unattended-upgrades
DEBIAN_FRONTEND=noninteractive dpkg-reconfigure -plow unattended-upgrades
apt update && apt full-upgrade -y
timedatectl set-timezone {TIMEZONE}
```

### 8.4 Non-Root Admin 

**On web console, open shell terminal:** Proxmox ships without `sudo` and defaults to `root`.
```bash
#Create a dedicated admin account:**
apt install sudo -y             # Install sudo package 
adduser {admin-user}            # Create non-root user (set strong password)
usermod -aG sudo {admin-user}   # Grant Sudo privileges to new user

# VALIDATE {admin-user}
ssh {admin-user}@192.168.{vlan}.Y
whoami                          # Expected: {admin-user}
sudo whoami                     # Expected: root
```

### 8.5 SSH Harden 
> **Close all shell instances, and log back in as {admin-user}**

**Create Key-Pair:** This is the device you plan to SSH from. (***DO NOT** generate key pair on Proxmox VE*)
**Linux Workstation:**
```bash
# Create a dedicated key for management device - id_ed25519_{ID} 
ssh-keygen -t ed25519 -f ~/.ssh/id_ed25519_{id} -C "user@{id}"
# Copy public key to Proxmox VE 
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
# Copy public key to Proxmox VE 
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
# login as {admin-user} on Proxmox VE
sudo cp /etc/ssh/sshd_config /etc/ssh/sshd_config.bak   # Backup default SSH Config 
sudo nano /etc/ssh/sshd_config                          
      # PermitRootLogin prohibit-password               # Allows Proxmox Cluster to SSH w/ Root 
      # PasswordAuthentication no 
      # MaxAuthTries 3
sudo sshd -t                                            # Validate syntax
sudo systemctl reload ssh                               # Reload ssh w/o dropping active session
```

### 8.6 Native Firewall `pve-firewall`
> **Note:** DO NOT INSTALL **`ufw`** on Proxmox Hosts. Configure via Web UI 

* **Datacenter** ===> **Firewall** ===> **Options:**
  - Set **Firewall**: `yes`
  - Set **Input Policy:** `DROP`
  - Set **Output Policy:** `ACCEPT`
* **Datacenter** ===> **Firewall** ===> **Add(Security Ruled):**
  - **SSH:** Direction `in` | Action `ACCEPT` | Protocol `tcp` | Dest. Port `:22` | Source `192.168.{vlan}.0/24`
  - **Web UI:** Direction `in` | Action `ACCEPT` | Protocol `tcp` | Dest. Port `:8006` | Source `192.168.{vlan}.0/24`
---

## 9. Detailed Step-By-Step: Guest Lifecycle Smoke Test (LXC & VM)

*Verify container templates, ISO storage, and bridged networking (`vmbr0`) before deploying real services:*

```bash
# Update list of available LXC container templates
pveam update   
# List available Ubuntu LXC templates    
pveam available --section system | grep ubuntu 
# Download Ubuntu 24.04 LXC template to local storage
pveam download local ubuntu-24.04-standard_24.04-2_amd64.tar.zst 
```

* **Test Unprivileged LXC:** Create CT (`1 vCPU, 1024 MB RAM, Unprivileged: Yes, DHCP`) → Start → Console login → `ping -c 3 1.1.1.1` → Stop & Destroy.
* **Test Ubuntu VM:** Upload Ubuntu Server ISO to `local` → Create VM (`1 vCPU, 1024 MB RAM, VirtIO SCSI, VirtIO Net`) → Boot installer → Stop & Destroy.
---

## 10. Detailed Step-By-Step: Post-Build Validation Checklist
**Proxmox WebUI / Terminal Console:**
```bash
sudo pve-firewall status                               
  # Expected: Status: enabled/running
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication" 
  # Expected: both set to "prohibit-password | no"
sudo ss -tulpn                                         
  # Audit listening ports (sshd :22, pveproxy :8006)
sudo systemctl is-active unattended-upgrades ssh
  # Expected: active
pveversion                                              
  # Record exact Proxmox VE kernel & version in WS-001
```
**Windows / Linux Terminal:**
```bash
ssh -i ~/.ssh/id_ed25519_{id} -o PubkeyAuthentication=no {admin-user}@192.168.{vlan}.Y
  # Expected: Permission Denied
ssh -i ~/.ssh/id_ed25519_{id} -o PubkeyAuthentication=no root@192.168.{vlan}.Y
  # Expected: Permission Denied
ssh -i ~/.ssh/id_ed25519_{id} {admin-user}@192.168.{vlan}.Y 
  # Expected: Password Prompt (NOT `user` PASSWORD)
```
* [ ] Create Backup of host config: `/etc/pve` & `/etc/ssh/sshd_config`
* [ ] Record and update `GRC-000` & `WS-001`
