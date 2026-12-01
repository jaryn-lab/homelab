---
doc_id: RUN-001
title: "Proxmox VE Bare-Metal Installation & Host Hardening Runbook"
category: operations
subcategory: Baseline
status: Draft
version: 0.1.0
created: 2026-12-01
last_reviewed: 2026-12-01
tags: [runbook, proxmox, hardening, node-1, node-2]
---

# RUN-002: Proxmox VE Bare-Metal Baseline

> **Target:** Bare-Metal Hypervisor Nodes (`Node 1`, `Node 2`) | **Related WS:** `WS-001`

---

## 1. Pre-Install BIOS / UEFI Checklist
* [ ] **Virtualization:** Enable `Intel VT-x` and `VT-d` (or `AMD-V` / `IOMMU`).
* [ ] **Secure Boot:** Set to `Disabled` (prevents unsigned kernel module/bootloader blocks).
* [ ] **Power Recovery:** Set **Restore on AC Power Loss** to `Power On` *(Node 1 always-on control plane)*.
* [ ] **Boot Order:** Set USB / Ventoy drive first for installation.

---

## 2. Installer Wizard Settings
* **Target Disk:** Select internal NVMe SSD (`ext4` default for single-disk nodes; `ZFS RAID0` only if dedicating full NVMe to ZFS snapshots).
* **Hostname (FQDN):** `{hostname}.name.internal` *(e.g., `pve-node1.name.internal`)*.
* **Management IP:** Static IP reserved on Perimeter-Gateway (`192.168.X.X/24`).
* **Gateway & DNS:** Point both to Perimeter-Gateway router IP during initial bootstrap *(update DNS to Pi-hole in `WS-002`)*.

---

## 3. Repository Switch & System Updates
*Run via local console or initial root SSH session immediately after first boot:*

```bash
# 1. Disable paid Enterprise PVE repo (prevents 401 Unauthorized apt errors)
sed -i 's/^deb/#deb/' /etc/apt/sources.list.d/pve-enterprise.list

# 2. Disable paid Enterprise Ceph repo (if present on Proxmox 8+)
[ -f /etc/apt/sources.list.d/ceph.list ] && sed -i 's/^deb/#deb/' /etc/apt/sources.list.d/ceph.list

# 3. Enable free No-Subscription PVE repo (uses Debian bookworm/trixie codename dynamically)
echo "deb http://proxmox.com \((. /etc/os-release && echo\)VERSION_CODENAME) pve-no-subscription" > /etc/apt/sources.list.d/pve-no-subscription.list

# 4. Update package lists, upgrade system, and set timezone
apt update && apt full-upgrade -y
timedatectl set-timezone America/New_York
```

---

## 4. Non-Root Admin User & `sudo` Setup
*Proxmox ships without `sudo` installed and defaults to `root`. Create a dedicated admin account:*

```bash
apt install sudo -y                                    # Install sudo package
adduser {admin-user}                                   # Create non-root admin user (set strong password)
usermod -aG sudo {admin-user}                          # Grant sudo privileges to new user
```

*From your **local workstation**, push your SSH public key to the new user:*
```bash
ssh-copy-id {admin-user}@{proxmox-ip}                  # Copy workstation SSH key to Proxmox admin user
```

---

## 5. SSH Hardening & `fail2ban`
*Log in as `{admin-user}` first to verify `sudo` works, then lock down SSH:*

```bash
sudo cp /etc/ssh/sshd_config /etc/ssh/sshd_config.bak  # Backup default SSH configuration
sudo nano /etc/ssh/sshd_config                         # Set: PermitRootLogin no | PasswordAuthentication no | MaxAuthTries 3
sudo systemctl reload ssh                              # Reload SSH daemon without dropping active session

sudo apt install fail2ban -y                           # Install brute-force intrusion prevention
sudo systemctl enable --now fail2ban                   # Enable fail2ban on boot and start immediately
```

---

## 6. Proxmox Native Firewall (`pve-firewall`)
*Note: Do NOT install `ufw` on Proxmox hosts (breaks `vmbr0` bridge forwarding). Configure via Web UI (`https://{proxmox-ip}:8006` using `{admin-user}` with Realm: **Linux PAM standard authentication**):*

1. **Datacenter → Firewall → Options:**
   * Set **Firewall:** `Yes`
   * Set **Input Policy:** `DROP`
   * Set **Output Policy:** `ACCEPT`
2. **Datacenter → Firewall → Add (Security Rules):**
   * **Rule 1 (SSH):** Direction `in` | Action `ACCEPT` | Protocol `tcp` | Dest. Port `22` | Source `{lan-subnet}` *(e.g., `192.168.1.0/24`)*
   * **Rule 2 (Web UI):** Direction `in` | Action `ACCEPT` | Protocol `tcp` | Dest. Port `8006` | Source `{lan-subnet}`
3. **Node (`pve-node1`) → Firewall → Options:**
   * Confirm **Firewall:** `Yes` is enabled at the node level.

---

## 7. Guest Lifecycle Smoke Test (LXC & VM)
*Verify container templates, ISO storage, and bridged networking (`vmbr0`) before deploying real services:*

```bash
pveam update                                           # Update list of available LXC container templates
pveam available --section system | grep ubuntu         # List available Ubuntu LXC templates
pveam download local ubuntu-24.04-standard_24.04-2_amd64.tar.zst # Download Ubuntu 24.04 LXC template to local storage
```

* **Test Unprivileged LXC:** Create CT (`1 vCPU, 1024 MB RAM, Unprivileged: Yes, DHCP`) → Start → Console login → `ping -c 3 1.1.1.1` → Stop & Destroy.
* **Test Ubuntu VM:** Upload Ubuntu Server ISO to `local` → Create VM (`1 vCPU, 1024 MB RAM, VirtIO SCSI, VirtIO Net`) → Boot installer → Stop & Destroy.

---

## 8. Post-Build Validation Checklist
```bash
sudo pve-firewall status                               # Expected: Status: enabled/running
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication" # Expected: both set to "no"
sudo fail2ban-client status sshd                       # Expected: Active sshd jail
sudo ss -tulpn                                         # Audit listening ports (sshd :22, pveproxy :8006)
pveversion                                             # Record exact Proxmox VE kernel & version in WS-001
```
