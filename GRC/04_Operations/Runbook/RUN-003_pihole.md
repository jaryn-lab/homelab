---
doc_id: RUN-003
title: "Pi-hole DNS & Ad-Blocker Micro-service Operational Runbook"
category: operations
status: Active 
version: 1.0.0
created: 2026-12-22
last_reviewed: 2026-12-22
tags: [runbook, vm, node-1, pihole, baseline]
criticality: Tier-1 # Tier-1 (Critical) | Tier-2 (High) | Tier-3 (Low)
rto: "30m"
rpo: "24h"
---

# RUN-003: Pi-hole DNS & Ad-Blocker Micro-Service Operational Runbook

> **Status:** Active | **Node:** `srv-net` | **Guest:** N/A | **Origin:** `[[WS-002_Edge_Services]]` 
> **OPSEC & Placeholder Notice:** The IP subnets (`192.168.{vlan}.{host}`), domain examples (`*.cronos.internal`), and illustrative host placements documented below are sanitized reference models intended to illustrate segmentation logic. Actual production deployments utilize an isolated, non-default multi-site addressing scheme maintained strictly offline.

## 1. Service Profile & Blast Radius

* **Purpose:** Deploy and harden Pi-hole DNS & Ad-Blocker across primary and failover DNS nodes.
* **Runtime & Network Specs:**
  * **Host Baseline:** `Ubuntu Server`
  * **Primary IP:** `192.168.3.122` (VLAN ID: `3` — Name: `Control Servers` / Zone: `Trusted`)
  * **Failover IP:** `192.168.3.120` (VLAN ID: `3` — Name: `Control Servers` / Zone: `Trusted`)
  * **Internal FQDN:** `https://dns.cronos.internal`
  * **Resource Allocation:** TBD
  * **Listening Ports:** `:53/tcp+udp`, `:8080/tcp`
* **Criticality & Continuity Targets:**
  * **Tier:** **Tier 1 (Critical)** — *core service dependencies*
  * **RTO (Max Downtime):** `30 minutes`
  * **RPO (Max Data Loss):** `24 hours`
* **Dependencies & Blast Radius:**
  * **Upstream Dependencies:** *Hardware resources, WAN*
  * **Downstream Impact:** *Network-wide DNS resolution & ad-blocking*

---

## 2. Zero Trust & Security Controls

* **Access & Ingress Control:**
  * **Tailscale ACL Tag:** `TBD` *(Planned: `tag:net` — accessible only by `tag:admin` / `tag:homelab-client`)*
  * **Exposure Boundary:** Internal LAN (`192.168.3.0/24`) only; **zero WAN ports exposed** on Perimeter-Gateway *(Tailscale mesh TBD)*.
  * **Host Firewall:** Default `deny`; restricted to `:22/tcp` (MGMT) and `:53/tcp+udp`, `:8080/tcp` from authorized VLANs only.
* **Identity & Secrets Management:**
  * **Authentication:** Host SSH `key-only` *(WebUI Local Admin + MFA / OIDC — **TBD**)*
  * **Secrets Location:** **TBD** *(Planned: Vaultwarden > `Homelab / CTRL / Pi-hole DNS & Ad-Blocker` — zero secrets committed to Git)*
* **Data Protection & Internal PKI:**
  * **Data Classification:** `Internal Configs` / `Infrastructure State`
  * **Persistent Paths:** `/opt/pihole/etc-pihole`, `/opt/pihole/etc-dnsmasq.d` *(Verify against Docker Compose)*
  * **TLS Certificate:** **TBD** *(Planned: Internal Root CA `*.cronos.internal` via reverse proxy)*
* **Telemetry & Monitoring:**
  * **SIEM Integration:** **TBD** *(Planned: Wazuh agent forwarding syslog to `siem.cronos.internal`)*
  * **Health Probe:** **TBD** *(Planned: Uptime Kuma `60s` check on `https://dns.cronos.internal/admin`)*

---

## 3. Pi-hole DNS & Ad-Blocker Installation & Hardening

*Repeatable deployment workflow: verify base OS, bring Pi-hole DNS & Ad-Blocker online cleanly, configure persistence and DNS, then lock down secrets and firewall rules.*

### 3.1 Base OS Prerequisite (`RUN-002`)

* **Target Host:** `srv-net` (`192.168.3.122`)
* **Checklist:**
  * [ ] Complete `[[RUN-002_Ubuntu_Base]]` (Ubuntu Server baseline & SSH hardening)
  * [ ] Confirm static IP `192.168.3.122` is active on VLAN `3` (`Control Servers`)
  * [ ] Verify non-root admin `Joker` has `sudo` and SSH key-only access
  * [ ] Confirm Docker Engine and Docker Compose plugin are active


### 3.2 Free Port 53 (`systemd-resolved`)
Ubuntu Server binds `systemd-resolved` to `127.0.0.53:53` by default. Disable the stub listener so port `:53` is free:

```bash
# 1. Disable the local stub listener in systemd-resolved config (prevents port 53 conflict)
sudo sed -i 's/#DNSStubListener=yes/DNSStubListener=no/' /etc/systemd/resolved.conf

# 2. Point /etc/resolv.conf directly to upstream resolver list instead of the local 127.0.0.53 stub
sudo ln -sf /run/systemd/resolve/resolv.conf /etc/resolv.conf

# 3. Restart systemd-resolved to apply the config change and release port 53
sudo systemctl restart systemd-resolved

# 4. Verify nothing is bound to port 53 (should return empty)
sudo ss -tulpn | grep :53
```


### 3.3 Initial Container Deployment

* **Goal:** Create persistent storage folders and bring up a baseline Pi-hole DNS & Ad-Blocker container on `192.168.3.122` before applying `.env` or firewall restrictions.

```bash
# 1. Create persistent host directories for Pi-hole configs and custom dnsmasq rules
sudo mkdir -p /opt/pihole/{etc-pihole,etc-dnsmasq.d}

# 2. Transfer ownership to your non-root admin user so you can edit configs without root
sudo chown -R Joker:Joker /opt/pihole

# 3. Generate a minimal docker-compose.yml bound explicitly to 192.168.3.122
cat << 'EOF' > /opt/pihole/docker-compose.yml
services:
  pihole:
    container_name: pihole
    # Pin to latest v6 image (or lock to a specific release tag after testing)
    image: pihole/pihole:2026.12.0
    ports:
      # Bind DNS (TCP/UDP) and WebUI explicitly to host IP so Docker doesn't hijack 0.0.0.0
      - "192.168.3.122:53:53/tcp"
      - "192.168.3.122:53:53/udp"
      - "192.168.3.122:8080:80/tcp"
    environment:
      # Set container timezone for accurate query log timestamps
      TZ: "America/New_York"
      # Temporary bootstrap password (migrated to .env in Step 3.5)
      FTLCONF_webserver_api_password: "password!"
    volumes:
      # Persist Pi-hole database, gravity lists, and custom DNS/dnsmasq configs
      - "./etc-pihole:/etc/pihole"
      - "./etc-dnsmasq.d:/etc/dnsmasq.d"
    cap_add:
      # Required if enabling DHCP or adjusting network interface/time settings
      - NET_ADMIN
    restart: unless-stopped
EOF

# 4. Pull the image and start the container in detached (background) mode
cd /opt/pihole && docker compose up -d

# 5. Verify container status shows "Up" and "healthy"
docker ps --filter "name=pihole"
```



### 3.4 WebUI, Persistence & DNS Configuration

* **Goal:** Verify volume persistence, configure upstream DNS resolvers, enable Conditional Forwarding for client visibility, and add local `*.cronos.internal` records.

1. **Authenticate to WebUI:**
   * Open `http://192.168.3.122:8080/admin` and sign in using `password!`.
2. **Verify Host Persistence:**
   * Confirm Pi-hole populated its SQLite database (`pihole-FTL.db`) and config files (`pihole.toml`) inside `/opt/pihole/etc-pihole/` on `srv-net`.
3. **Configure Upstream DNS & DNSSEC:**
   * Navigate to **Settings -> DNS**.
   * Select upstream resolvers (e.g., **Quad9 `9.9.9.9` / `149.112.112.112`** or **Cloudflare `1.1.1.1` / `1.0.0.1`**).
   * Enable **DNSSEC** validation.
4. **Enable Conditional Forwarding (Client Hostname Resolution):**
   * Under **Settings -> DNS -> Conditional Forwarding**, enable forwarding so Pi-hole logs real LAN client IPs/hostnames instead of only showing the router:
     * **Local network in CIDR notation:** `192.168.0.0/16`
     * **IP address of your DHCP server (router):** `192.168.3.101`
     * **Local domain name:** `cronos.internal`
5. **Add Local DNS Records:**
   * Navigate to **Local DNS -> DNS Records** and map internal service FQDNs:
     * `dns.cronos.internal` -> `192.168.3.122`
     * *(Add reverse proxy / internal service A-records as deployed)*
6. **Update Gravity (Blocklists):**
   * Navigate to **Tools -> Update Gravity** and click **Update** to verify outbound list retrieval succeeds.


### 3.5 Secrets Hardening (`.env` Migration)

* **Goal:** Generate a strong local password inside a `chmod 600` `.env` file, switch `docker-compose.yml` to `env_file`, and comment out the temporary `environment:` block *(migrate credential to Vaultwarden once deployed)*.

```bash
# 1. Generate a 24-character random password and write it directly to .env (avoids shell history)
cat << EOF > /opt/pihole/.env
TZ=America/New_York
FTLCONF_webserver_api_password=$(openssl rand -base64 18)
EOF

# 2. Restrict .env permissions so only the file owner (Joker) can read or write it
chmod 600 /opt/pihole/.env

# 3. Print the generated password once so you can record it offline and log into the WebUI
grep FTLCONF_webserver_api_password /opt/pihole/.env

# 4. Update docker-compose.yml to load .env via env_file and comment out temporary bootstrap secrets
cat << 'EOF' > /opt/pihole/docker-compose.yml
services:
  pihole:
    container_name: pihole
    image: pihole/pihole:2026.12.0
    env_file:
      # Automatically injects all variables from /opt/pihole/.env into the container
      - .env
    # environment:                                    # Remove after initial install
    #   TZ: "America/New_York"                        # Remove after initial install
    #   FTLCONF_webserver_api_password: "password!"   # Remove after initial install
    ports:
      - "192.168.3.122:53:53/tcp"
      - "192.168.3.122:53:53/udp"
      - "192.168.3.122:8080:80/tcp"
    volumes:
      - "./etc-pihole:/etc/pihole"
      - "./etc-dnsmasq.d:/etc/dnsmasq.d"
    cap_add:
      - NET_ADMIN
    restart: unless-stopped
EOF

# 5. Recreate the container to apply the .env secret (persisted configs in ./etc-pihole stay intact)
cd /opt/pihole && docker compose up -d --force-recreate

# 6. Verify the container is healthy and inspect logs for any startup/auth errors
docker ps --filter "name=pihole" && docker logs --tail 20 pihole
```



### 3.6 Network Hardening (Host Firewall / UFW)

* **Goal:** Lock down host ingress—allow DNS queries (`:53`) only from defined internal VLAN subnets and restrict Admin WebUI access (`:8080`) strictly to `Primary MGMT` (`192.168.2.0/24`).

```bash
# 1. Allow DNS queries (TCP & UDP) strictly from defined internal VLAN subnets
sudo ufw allow from 192.168.1.0/24 to 192.168.3.122 port 53 proto tcp comment 'DNS TCP - Default MGMT'
sudo ufw allow from 192.168.1.0/24 to 192.168.3.122 port 53 proto udp comment 'DNS UDP - Default MGMT'
sudo ufw allow from 192.168.2.0/24 to 192.168.3.122 port 53 proto tcp comment 'DNS TCP - Primary MGMT'
sudo ufw allow from 192.168.2.0/24 to 192.168.3.122 port 53 proto udp comment 'DNS UDP - Primary MGMT'
sudo ufw allow from 192.168.3.0/24 to 192.168.3.122 port 53 proto tcp comment 'DNS TCP - Control Servers'
sudo ufw allow from 192.168.3.0/24 to 192.168.3.122 port 53 proto udp comment 'DNS UDP - Control Servers'
sudo ufw allow from 192.168.4.0/24 to 192.168.3.122 port 53 proto tcp comment 'DNS TCP - Data Servers'
sudo ufw allow from 192.168.4.0/24 to 192.168.3.122 port 53 proto udp comment 'DNS UDP - Data Servers'
sudo ufw allow from 192.168.5.0/24 to 192.168.3.122 port 53 proto tcp comment 'DNS TCP - End User Wi-Fi'
sudo ufw allow from 192.168.5.0/24 to 192.168.3.122 port 53 proto udp comment 'DNS UDP - End User Wi-Fi'
sudo ufw allow from 192.168.6.0/24 to 192.168.3.122 port 53 proto tcp comment 'DNS TCP - Lab Environment'
sudo ufw allow from 192.168.6.0/24 to 192.168.3.122 port 53 proto udp comment 'DNS UDP - Lab Environment'
# 2. Restrict Pi-hole Admin WebUI access strictly to Primary MGMT (192.168.2.0/24)
sudo ufw allow from 192.168.2.0/24 to 192.168.3.122 port 8080 proto tcp comment 'Pi-hole WebUI MGMT'

# 3. Reload UFW and verify active numbered rules
sudo ufw reload && sudo ufw status numbered
```
---

## 4. Persistence & Reboot Resilience Test  

* **System Reboot:** In Proxmox VE (or node itself), reboot (`sudo reboot`) the system. Confirm persistence by completing **Section 5**.

---

## 5. Post-Build Validation Checklist

**srv-net Host Console (`192.168.3.122`):**
```bash
docker ps --filter "name=pihole"
  # Expected: Status "Up" and "(healthy)" on image pihole/pihole:2026.12.0
sudo ss -tulpn | grep -E ":(53|8080)"
  # Expected: pihole-FTL bound strictly to 192.168.3.122:53 (TCP/UDP) & 192.168.3.122:8080 (TCP) — NOT 0.0.0.0
stat -c "%a %U:%G %n" /opt/pihole/.env
  # Expected: 600 Joker:Joker /opt/pihole/.env
grep -c "password!" /opt/pihole/docker-compose.yml
  # Expected: 0 (confirms temporary bootstrap secret was removed)
sudo ufw status numbered
  # Expected: Status: active (53/tcp+udp ALLOW from internal VLANs; 8080/tcp ALLOW strictly from 192.168.2.0/24)
dig @192.168.3.122 -p 53 quad9.net +short
  # Expected: Valid external IP returned (confirms upstream DNS & DNSSEC working)
dig @192.168.3.122 -p 53 doubleclick.net +short
  # Expected: 0.0.0.0 (confirms Gravity ad-blocking sinkhole active)
dig @192.168.3.122 -p 53 dns.cronos.internal +short
  # Expected: 192.168.3.122 (confirms local internal DNS record resolution)
```

**Management Workstation (`Primary MGMT` — `192.168.2.0/24`):**
```bash
dig @192.168.3.122 -p 53 quad9.net +short
  # Expected: Valid external IP returned (confirms LAN DNS ingress through UFW)
curl -I -s http://192.168.3.122:8080/admin/ | head -n 1
  # Expected: HTTP/1.1 200 OK or 302 Found (confirms WebUI reachable from MGMT VLAN)
```

* [ ] Export initial Pi-hole **Teleporter** backup archive (`Settings -> Teleporter`) and store offline
* [ ] Backup `/opt/pihole/docker-compose.yml` & `/opt/pihole/etc-dnsmasq.d/`
* [ ] Record and update `GRC-000` & `[[WS-002_Edge_Services]]` with active service IP (`192.168.3.122`) and version (`2026.12.0`)

---

## 6. Remediation Playbooks

* **Scenario A — Pi-hole Container Unresponsive / DNS Resolution Failure:**
  1. Inspect container status and recent FTL logs on `srv-net` (`192.168.3.122`):
     ```bash
     # Check container health and inspect last 30 log lines for FTL/config errors
     docker ps -a --filter "name=pihole" && docker logs --tail 30 pihole
     # Restart the Pi-hole container
     cd /opt/pihole && docker compose restart
     ```
  2. Escalate if container fails to recover: `cd /opt/pihole && docker compose up -d --force-recreate` → restore latest **Teleporter** backup archive → validate via **Section 5**.

* **Scenario B — Port 53 Bind Conflict (`systemd-resolved` Re-enabled After OS Update):**
  1. Identify the process hijacking port `:53` and disable `systemd-resolved` stub listener:
     ```bash
     # Confirm which daemon is holding port 53
     sudo ss -tulpn | grep :53
     # Re-disable DNSStubListener and restart resolver + Pi-hole
     sudo sed -i 's/^#*DNSStubListener=.*/DNSStubListener=no/' /etc/systemd/resolved.conf
     sudo ln -sf /run/systemd/resolve/resolv.conf /etc/resolv.conf
     sudo systemctl restart systemd-resolved
     cd /opt/pihole && docker compose up -d
     ```
  2. Revalidate via **Section 5**.

* **Scenario C — False-Positive Domain Block Breaking Internal/External Service:**
  1. Identify the blocked domain in Pi-hole WebUI (**Query Log**) or via CLI and temporarily bypass/whitelist it:
     ```bash
     # Whitelist the blocked domain directly via Pi-hole CLI
     docker exec pihole pihole allow <blocked-domain.com>
     # Or temporarily disable ad-blocking for 5 minutes during active troubleshooting
     docker exec pihole pihole disable 5m
     ```
  2. Re-enable blocking (`docker exec pihole pihole enable`) once permanent allowlist rule is verified → validate via **Section 5**.

* **Scenario D — Primary Node Outage / Failover Cutover (`192.168.3.120`):**
  1. Confirm secondary DNS (`192.168.3.120`) is answering queries from a client:
     ```bash
     # Test external and internal DNS resolution against failover resolver
     dig @192.168.3.120 quad9.net +short
     ```
  2. If primary (`192.168.3.122`) will remain offline beyond RTO (`30m`), promote failover resolver (`192.168.3.120`) to Primary DNS in router DHCP settings (`192.168.3.101`) until `srv-net` is restored.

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
##

# Install automatic security update daemon
sudo apt install -y unattended-upgrades

# Enable automatic security updates non-interactively (writes /etc/apt/apt.conf.d/20auto-upgrades)
sudo DEBIAN_FRONTEND=noninteractive dpkg-reconfigure -plow unattended-upgrades


# Upgrade the system and set timezone
sudo apt full-upgrade -y
sudo timedatectl set-timezone {timezone}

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
# Update package lists, then install SSL certificates (for HTTPS) and curl (to download files)
sudo apt update && sudo apt install -y ca-certificates curl
# Create the directory where apt stores trusted repository signing keys (0755 = owner rwx, others rx)
sudo install -m 0755 -d /etc/apt/keyrings
# Download Docker's public GPG key silently (-sS), following redirects (-L), and save (-o) as docker.asc
sudo curl -fsSL https://docker.com -o /etc/apt/keyrings/docker.asc
# Make the GPG key readable by all users (a+r) so apt can verify package signatures
sudo chmod a+r /etc/apt/keyrings/docker.asc

# 2. Add Docker repository to Apt sources
# Build the repo line dynamically using CPU architecture (amd64/arm64), the GPG key path, and Ubuntu codename (e.g., noble), then write it to docker.list
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://docker.com $(. /etc/os-release && echo "$VERSION_CODENAME") stable" | \
  sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

# 3. Install Docker Engine, CLI, and Compose plugin
# Refresh apt so it reads the new Docker repo, then install the engine, CLI, containerd runtime, Buildx, and Compose v2
sudo apt update && sudo apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin

# 4. Cap Docker container logs (max 30MB per container: 3 files x 10MB)
# Write JSON config forcing containers to rotate logs at 10MB and keep at most 3 rotated files
sudo tee /etc/docker/daemon.json > /dev/null << 'EOF'
{
  "log-driver": "json-file",
  "log-opts": {
    "max-size": "10m",
    "max-file": "3"
  }
}
EOF
# Restart Docker daemon so the new logging limits take effect
sudo systemctl restart docker

# 5. Grant non-root admin user access to Docker (requires re-login to take effect)
# Append (-a) the "docker" group (-G) to your admin user so you can run docker commands without sudo
sudo usermod -aG docker {admin-user}

```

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
sudo sshd -T | grep -E "permitrootlogin|passwordauthentication"
  # Expected: both set to "no"
systemctl is-active ssh docker ufw unattended-upgrades qemu-guest-agent
  # Expected: active (omit qemu-guest-agent on Bare Metal)
sudo ss -tulpn
  # Audit listening ports (sshd :22/tcp only; no exposed Docker ports)
docker run --rm hello-world
  # Expected: "Hello from Docker!" (confirms runtime, DNS & non-root group)docker info --format '{{.LoggingDriver}}'# Expected: json-file (verifies /etc/docker/daemon.json loaded without syntax errors)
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


* [ ] Create Backup of host configs: `/etc/ssh/sshd_config.d/00-hardening.conf`, `/etc/netplan/`, `/etc/docker/daemon.json`, & `/etc/systemd/journald.conf.d/00-size-limit.conf`
* [ ] Record and update `GRC-000` & `WS-002`
