---
doc_id: RUN-001
title: "Proxmox VE Bare-Metal Installation & Host Hardening Runbook"
category: operations
status: Active 
version: 2.0.0
created: 2026-12-01
last_reviewed: 2026-12-31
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
* [x] **Virtualization:** Enable `Intel VT-x` and `VT-d` (`AMD-V` / `IOMMU`)
* [x] Secure Boot: Set to `Disable` (prevents unsigned kernel module/bootloader blocks)
* [x] **Power Recovery:** Set **Restore on AC Power Loss** to `Power On`
* [x] **Boot Order:** Set USB / Ventoy drive first for installation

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
  * **Hostname** --> **Updates** --> **Repositories** --> **Disable** --> `pve-enterprise` 
  * **Hostname** --> **Updates** --> **Repositories** --> **Add** --> `pve-no-subscrition`
  * `debian` sources should be listed: `trixie trixie-updates` & `trixie-security`
* Check the IP configuration and hostname.
* Check your Firewall settings.
* Disable Web UI subscription nag (re-run after major proxmox-widget-toolkit updates)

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

**Web UI Permissions for Non-Root Admin (`@pam`):**
  - Creating a Linux `sudo` user via CLI (`adduser` / `usermod -aG sudo`) grants SSH/CLI access only; Web UI access must be explicitly mapped:
    1. Log in as `root@pam` in Web UI.
    2. **Datacenter → Permissions → Users → Add:** Create `{admin-user}` under the `pam` realm (binds to Linux user credentials).
    3. **Datacenter → Permissions → Add → User Permission:** Select Path `/`, User `{admin-user}@pam`, and Role `Administrator`.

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
sudo tee /etc/ssh/sshd_config.d/00-ssh-baseline.conf > /dev/null <<'EOF'                          
PermitRootLogin prohibit-password         # Allows Proxmox Cluster to ssh w/root              
PasswordAuthentication no 
MaxAuthTries 3
AddressFamily inet                        # Only IPv4
EOF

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

### 3.7 Internal v External Services
With `pve-firewall` rules enabled, external network access is restricted to ports `22` (sshd) and `8006` (pveproxy). 
`spiceproxy.service` is an integral Proxmox hypervisor daemon bound to port `3128`; however, `pve-firewall` default `drop` input policy blocks all external connections to it. 

* **Disable non-applicable services and Verify remaining non-loopback Ports:** *127.0.0.1 & [::1] are loopback*
```bash
# Disable non-applicable services and Verify remaining non-loopback Ports - 127.0.0.1 & [::1] are loopback
sudo systemctl disable --now multipathd.service nfs-blkmap.service pve-ha-crm.service pve-ha-lrm.service rpcbind.service rpcbind.socket zfs-zed.service
sudo ss -tulpn | grep -v "127.0.0.1" | grep -v "\[::1\]"
  # Expected: ports 22, 8006, 3128
```

## 4. Guest Lifecycle Smoke Test (LXC & VM)

* **Test Unprivileged LXC:** Create CT (`1 vCPU, 1024 MB RAM, Unprivileged: Yes, DHCP`) → Start → Console login → `ping -c 3 1.1.1.1` → Stop & Destroy.

---

## 5. Post-Build Validation Checklist
**Proxmox WebUI / Terminal Console:**
```bash
# Identify all open ports (loopback + external)
sudo ss -tulpn   # Expected: ports 323, 22, 85, 25, 8006, 3128

# Identify active running services 
systemctl list-units --type=service --state=running
  # Expected: 29 loaded units listed

sudo pve-firewall status                               
  # Expected: Status: enabled/running
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication|maxauthtries|addressfamily"
  # Expected: without-password | no | 3 | inet

sudo ss -tulpn | grep -v "127.0.0.1" | grep -v "\[::1\]"                                        
  # Expected: listening ports (sshd :22, pveproxy :8006, spiceproxy :3128)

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
* [x] Create Backup of host config: `/etc/pve` & `/etc/ssh/sshd_config`
* [x] Record and update `GRC-000` & `WS-001`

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
| 2026-12-30 | `2.0.0` | Verified Runbook - `WS-001` complete | Yes |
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
  * **Hostname** --> **Updates** --> **Repositories** --> **Disable** --> `pve-enterprise` 
  * **Hostname** --> **Updates** --> **Repositories** --> **Add** --> `pve-no-subscrition`
  * `debian` sources should be listed: `trixie trixie-updates` & `trixie-security`
* Check the IP configuration and hostname.
* Check your Firewall settings.
* Disable Web UI subscription nag (re-run after major proxmox-widget-toolkit updates)

#### via CLI (Console or SSH)
```bash
# 1. Disable paid Enterprise PVE & Ceph repos (prevents 401 Unauthorized apt errors)
[ -f /etc/apt/sources.list.d/pve-enterprise.sources ] && echo "Enabled: false" >> /etc/apt/sources.list.d/pve-enterprise.sources
[ -f /etc/apt/sources.list.d/ceph.sources ] && echo "Enabled: false" >> /etc/apt/sources.list.d/ceph.sources

# 2. Configure standard Debian repositories (DEB822 .sources format)
cat <<EOF > /etc/apt/sources.list.d/debian.sources
Types: deb
URIs: http://deb.debian.org/debian
Suites: trixie trixie-updates
Components: main contrib non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg

Types: deb
URIs: http://security.debian.org/debian-security
Suites: trixie-security
Components: main contrib non-free-firmware
Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg
EOF

# 3. Enable free No-Subscription PVE repo
cat <<EOF > /etc/apt/sources.list.d/pve-no-subscription.sources
Types: deb
URIs: http://download.proxmox.com/debian/pve
Suites: trixie
Components: pve-no-subscription
Signed-By: /usr/share/keyrings/proxmox-archive-keyring.gpg
EOF

# 4. Update package lists, upgrade system, configure unattended-upgrades, and set timezone
apt update && apt full-upgrade -y

# 5. Disable Web UI subscription nag (re-run after major proxmox-widget-toolkit updates)
sed -i '/.*data\.status.*active/{s/!//; s/active/NoMoreNagging/}' /usr/share/javascript/proxmox-widget-toolkit/proxmoxlib.js && systemctl restart pveproxy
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

**Web UI Permissions for Non-Root Admin (`@pam`):**
  - Creating a Linux `sudo` user via CLI (`adduser` / `usermod -aG sudo`) grants SSH/CLI access only; Web UI access must be explicitly mapped:
    1. Log in as `root@pam` in Web UI.
    2. **Datacenter → Permissions → Users → Add:** Create `{admin-user}` under the `pam` realm (binds to Linux user credentials).
    3. **Datacenter → Permissions → Add → User Permission:** Select Path `/`, User `{admin-user}@pam`, and Role `Administrator`.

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
# Create baseline SSH drop-in config (logged in as {admin-user} on Proxmox VE)
sudo tee /etc/ssh/sshd_config.d/00-ssh-baseline.conf > /dev/null << 'EOF'
PermitRootLogin prohibit-password       # Allows Proxmox Cluster to ssh w/ root (set to 'no' on standalone nodes)
PasswordAuthentication no
MaxAuthTries 3
AddressFamily inet                      # Only IPv4
EOF

# Validate syntax, verify active settings, and reload SSH
sudo sshd -t
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication|maxauthtries|addressfamily"
sudo systemctl reload ssh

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

### 8.7 Internal v External Services

With `pve-firewall` rules enabled, external network access is restricted to ports `22` (sshd) and `8006` (pveproxy). 
`spiceproxy.service` is an integral Proxmox hypervisor daemon bound to port `3128`; however, `pve-firewall` default `drop` input policy blocks all external connections to it. 

* **Verify open ports and active services:**
```bash
# Identify all open ports (loopback + external)
sudo ss -tulpn   # Expected: ports 111, 323, 22, 85, 25, 8006, 3128

# Identify active running services 
sudo systemctl list-units --type=service --state=running
  # Expected: 35 loaded units listed -- *See table below to explain the services*

# Disable non-applicable services and Verify remaining non-loopback Ports - 127.0.0.1 & [::1] are loopback
sudo systemctl disable --now multipathd.service nfs-blkmap.service pve-ha-crm.service pve-ha-lrm.service rpcbind.service rpcbind.socket zfs-zed.service
sudo ss -tulpn | grep -v "127.0.0.1" | grep -v "\[::1\]"
  # Expected: ports 22, 8006, 3128
```
* **Active Systemd Services Baseline (`systemctl list-units --type=service --state=running`):**

    | Service Unit | Category / Plane | Function / Purpose | Phase 1 Action & Re-Enable Trigger |
    | :--- | :--- | :--- | :--- |
    | `chrony.service` | OS Core / Time | NTP client/server that keeps system clocks synchronized for valid TLS/PKI certificates and accurate SIEM logs. | **Keep** (Mandatory) |
    | `cron.service` | OS Core / Scheduling | Executes scheduled background jobs, log rotation, and `unattended-upgrades` security patching. | **Keep** (Mandatory) |
    | `dbus.service` | OS Core / IPC | System message bus allowing systemd and background daemons to communicate locally. | **Keep** (Mandatory) |
    | `dm-event.service` | Storage | Monitors Device-Mapper events for LVM and `local-lvm` thin-provisioning volumes. | **Keep** (Mandatory for `local-lvm`) |
    | `getty@tty1.service` | OS Core / Console | Manages the local physical keyboard/monitor login prompt (`tty1`) for emergency out-of-band recovery. | **Keep** (Mandatory) |
    | `ksmtuned.service` | Hypervisor / Memory | Kernel Samepage Merging daemon; deduplicates identical RAM pages across VMs to conserve memory on 16 GB nodes. | **Keep** (Mandatory) |
    | `lxc-monitord.service` | Container Runtime | Monitors state changes (start, stop, crash) for LXC containers. | **Keep** (Mandatory) |
    | `lxcfs.service` | Container Runtime | FUSE filesystem that virtualizes `/proc` and `/sys` so LXC containers see their assigned vCPU/RAM limits instead of host totals. | **Keep** (Mandatory) |
    | `multipathd.service` | Storage (SAN) | Manages redundant paths to enterprise Fiber Channel or iSCSI storage arrays. | **Disable** (`systemctl disable --now`) — Unused on single-NVMe host. Re-enable *only* if attaching dual-path SAN storage. |
    | `nfs-blkmap.service` | Storage (Network) | Maps parallel NFS (pNFS) block layouts to local storage devices. | **Disable** (`systemctl disable --now`) — Unused without pNFS mounts. Re-enable in **Phase 4+** *only* if mounting pNFS shares. |
    | `postfix.service` | OS Core / Alerting | Local Mail Transfer Agent (bound to `127.0.0.1:25`) that routes `cron` output and Proxmox host alerts. | **Keep** (Mandatory) |
    | `proxmox-firewall.service` | Security / Firewall | Next-generation `nftables`-based Proxmox firewall engine. | **Keep** (Mandatory) |
    | `pve-cluster.service` | Hypervisor Control | Mounts and synchronizes the `/etc/pve` cluster configuration filesystem (required even on standalone nodes). | **Keep** (Mandatory) |
    | `pve-firewall.service` | Security / Firewall | Proxmox VE firewall management daemon that compiles Datacenter/Node/Guest rules. | **Keep** (Mandatory) |
    | `pve-ha-crm.service` | Hypervisor Cluster | Cluster High Availability (HA) Resource Manager that orchestrates automated VM failover across cluster nodes. | **Disable** (`systemctl disable --now`) — Unused on standalone single node. Re-enable in **Phase 5+** if forming a multi-node HA cluster. |
    | `pve-ha-lrm.service` | Hypervisor Cluster | Local High Availability (HA) Resource Manager that executes HA state commands on the local node. | **Disable** (`systemctl disable --now`) — Unused on standalone single node. Re-enable in **Phase 5+** if forming a multi-node HA cluster. |
    | `pve-lxc-syscalld.service` | Container Runtime | Mediates and safely emulates restricted system calls for unprivileged LXC containers. | **Keep** (Mandatory) |
    | `pve-notify-worker.service` | Hypervisor Control | Dispatches Proxmox system notifications (backup status, storage alerts, updates). | **Keep** (Mandatory) |
    | `pvedaemon.service` | Hypervisor Control | Privileged backend API worker daemon (`127.0.0.1:85`) that executes root-level VM/LXC management tasks. | **Keep** (Mandatory) |
    | `pvefw-logger.service` | Security / Telemetry | Captures `pve-firewall` packet drop/accept logs for auditing and future Wazuh SIEM ingestion. | **Keep** (Mandatory) |
    | `pveproxy.service` | Hypervisor Control | Unprivileged frontend web server (`:8006/tcp`) serving the Proxmox Web UI and REST API. | **Keep** (Mandatory) |
    | `pvescheduler.service` | Hypervisor Control | Triggers scheduled Proxmox tasks such as automated PBS backups and replication jobs. | **Keep** (Mandatory) |
    | `pvestatd.service` | Hypervisor Control | Collects real-time CPU, RAM, disk, and network telemetry for the node and all running guests. | **Keep** (Mandatory) |
    | `qmeventd.service` | Hypervisor / VM | Listens for QEMU virtual machine lifecycle events (clean guest shutdowns, crashes, stops). | **Keep** (Mandatory) |
    | `rpcbind.service` | Storage (Network) | SunRPC portmapper (`:111/tcp+udp`) required to negotiate NFS network mounts. | **Disable** (`systemctl disable --now rpcbind.service rpcbind.socket`) — Closes external port `111`. Re-enable in **Phase 4+** *only* if mounting NFS shares. |
    | `rrdcached.service` | Hypervisor / Telemetry | Caches time-series performance metrics in memory before writing RRD graph files to disk (reduces NVMe wear). | **Keep** (Mandatory) |
    | `smartmontools.service` | Storage / Health | Monitors NVMe/SSD SMART attributes and alerts on impending hardware or flash wear failures. | **Keep** (Mandatory) |
    | `spiceproxy.service` | Hypervisor / Console | Local proxy (`127.0.0.1:3128`) for SPICE graphical remote console sessions. | **Keep** (Mandatory) |
    | `ssh.service` | Security / Access | OpenSSH server daemon (`:22/tcp`) hardened via `00-ssh-baseline.conf` for key-only administrative CLI access. | **Keep** (Mandatory) |
    | `systemd-journald.service` | OS Core / Logging | Core systemd structured logging daemon; collects kernel, service, and auth logs (ingested later by Wazuh). | **Keep** (Mandatory) |
    | `systemd-logind.service` | OS Core / Access | Manages user login sessions, seats, and privilege scopes across SSH and console terminals. | **Keep** (Mandatory) |
    | `systemd-udevd.service` | OS Core / Hardware | Kernel device manager that dynamically detects and configures PCIe, USB, NVMe, and network hardware. | **Keep** (Mandatory) |
    | `user@0.service` | OS Core / Session | Per-user systemd service manager instance for UID `0` (`root`), active whenever a root session/task runs. | **Keep** (Managed automatically by systemd) |
    | `watchdog-mux.service` | Hypervisor / Reliability | Multiplexes hardware/softdog watchdog timers to automatically reboot the host if the kernel hangs. | **Keep** (Mandatory) |
    | `zfs-zed.service` | Storage (ZFS) | ZFS Event Daemon that monitors ZFS pools, drives, and scrub errors. | **Disable** (`systemctl disable --now`) — Host uses `ext4` + `local-lvm` (`zpool status` = no pools). Re-enable *only* if adding ZFS storage pools. |
---
## 9. Detailed Step-By-Step: Guest Lifecycle Smoke Test (LXC & VM)

*Verify container templates, ISO storage, and bridged networking (`vmbr0`) before deploying real services:*

```bash
# Update list of available LXC container templates
sudo pveam update   
# List available Ubuntu LXC templates    
sudo pveam available --section system | grep ubuntu 
# Download Ubuntu 24.04 LXC template to local storage
sudo pveam download local ubuntu-24.04-standard_24.04-2_amd64.tar.zst 
```

* **Test Unprivileged LXC:** Create CT (`1 vCPU, 1024 MB RAM, Unprivileged: Yes, DHCP`) → Start → Console login → `ping -c 3 1.1.1.1` → Stop & Destroy.
* **Test Ubuntu VM:** Upload Ubuntu Server ISO to `local` → Create VM (`1 vCPU, 1024 MB RAM, VirtIO SCSI, VirtIO Net`) → Boot installer → Stop & Destroy.
---

## 10. Detailed Step-By-Step: Post-Build Validation Checklist
**Proxmox WebUI / Terminal Console:**
```bash
# Identify all open ports (loopback + external)
sudo ss -tulpn   # Expected: ports 323, 22, 85, 25, 8006, 3128

# Identify active running services 
systemctl list-units --type=service --state=running
  # Expected: 29 loaded units listed

sudo pve-firewall status                               
  # Expected: Status: enabled/running
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication|maxauthtries|addressfamily"
  # Expected: without-password | no | 3 | inet

sudo ss -tulpn | grep -v "127.0.0.1" | grep -v "\[::1\]"                                        
  # Expected: listening ports (sshd :22, pveproxy :8006, spiceproxy :3128)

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
* [x] Create Backup of host config: `/etc/pve` & `/etc/ssh/sshd_config`
* [x] Record and update `GRC-000` & `WS-001`
