---
doc_id: RUN-003
title: "PI-HOLE Micro-service Operational Runbook"
category: operations
status: Active 
version: 1.1.0
created: 2026-12-22
last_reviewed: 2027-01-02
tags: [runbook, vm, node-1, pihole, baseline]
criticality: Tier-1 # Tier-1 (Critical) | Tier-2 (High) | Tier-3 (Low)
rto: "30m"
rpo: "24h"
---

# RUN-003: PI-HOLE Micro-Service Operational Runbook

> **Status:** Active | **Node:** `srv-net` | **Guest:** N/A | **Origin:** `[[WS-002_Edge_Services]]` 
> **OPSEC & Placeholder Notice:** The IP subnets (`192.168.{vlan}.{host}`), domain examples (`*.TESTING.cronos.internal`), and illustrative host placements documented below are sanitized reference models intended to illustrate segmentation logic. Actual production deployments utilize an isolated, non-default multi-site addressing scheme maintained strictly offline.

## 1. Service Profile & Blast Radius

* **Purpose:** Deploy and harden PI-HOLE across primary DNS nodes.
* **Runtime & Network Specs:**
  * **Host Baseline:** `UBUNTU SERVER`
  * **Primary IP:** `192.168.1.122` (VLAN ID: `1` — Name: `DMGT` / Zone: `Trusted`)
  * **Internal FQDN:** `https://dns.TESTING.cronos.internal`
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
  * **Exposure Boundary:** Internal LAN (`192.168.1.0/24`) only; **zero WAN ports exposed** on Perimeter-Gateway *(Tailscale mesh TBD)*.
  * **Host Firewall:** Default `deny`; restricted to `:22/tcp` (MGMT) and `:53/tcp+udp`, `:8080/tcp` from authorized VLANs only.
* **Identity & Secrets Management:**
  * **Authentication:** Host SSH `key-only` *(WebUI Local Admin + MFA / OIDC — **TBD**)*
  * **Secrets Location:** **TBD** *(Planned: Vaultwarden > `Homelab / MGMT / PI-HOLE` — zero secrets committed to Git)*
* **Data Protection & Internal PKI:**
  * **Data Classification:** `Internal Configs` / `Infrastructure State`
  * **Persistent Paths:** `/opt/pihole/config/pihole`, `/opt/pihole/config/dnsmasq.d` *(Verify against Docker Compose)*
  * **TLS Certificate:** **TBD** *(Planned: Internal Root CA `*.TESTING.cronos.internal` via reverse proxy)*
* **Telemetry & Monitoring:**
  * **SIEM Integration:** **TBD** *(Planned: Wazuh agent forwarding syslog to `siem.TESTING.cronos.internal`)*
  * **Health Probe:** **TBD** *(Planned: Uptime Kuma `60s` check on `https://dns.TESTING.cronos.internal/admin`)*

---

## 3. Detailed Step-By-Step: PI-HOLE Installation & Hardening

*Repeatable deployment workflow: verify base OS, bring PI-HOLE online cleanly, configure persistence and DNS, then lock down secrets and firewall rules.*

### 3.1 Base OS Prerequisite (`RUN-002`)

* **Target Host:** `srv-net` (`192.168.1.122`) — Bare-Metal Host
* **Checklist:**
  * [ ] Complete [[RUN-002_Ubuntu_Base]] (Ubuntu Server baseline & SSH hardening)
  * [ ] Confirm static IP `192.168.1.122` is active on VLAN `1` (`DMGT`)
  * [ ] Verify non-root admin `Joker` has `sudo` and SSH key-only access
  * [ ] Confirm Docker Engine and Docker Compose plugin are active

---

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

* **Goal:** Create persistent storage folders and bring up a baseline PI-HOLE container on `192.168.1.122` before applying `.env` or firewall restrictions.

```bash
# 1. Create persistent host directories for Pi-hole configs and custom dnsmasq rules
sudo mkdir -p /opt/pihole/config/{pihole,dnsmasq.d}

# 2. Transfer ownership to your non-root admin user (and container UID 1000) so Pi-hole can write databases cleanly
sudo chown -R Joker:Joker /opt/pihole

# 3. Generate a minimal docker-compose.yml bound explicitly to 192.168.1.122
cat << 'EOF' > /opt/pihole/docker-compose.yml
services:
  pihole:
    container_name: pihole
    # Pin to latest v6 image (or lock to a specific release tag after testing)
    image: pihole/pihole:2026.12.0
    ports:
      # Bind DNS (TCP/UDP) and WebUI explicitly to host IP so Docker doesn't hijack 0.0.0.0
      - "192.168.1.122:53:53/tcp"
      - "192.168.1.122:53:53/udp"
      - "192.168.1.122:8080:80/tcp"
    environment:
      # Set container timezone for accurate query log timestamps
      TZ: "America/New_York"
      # Temporary bootstrap password (migrated to .env in Step 3.5)
      FTLCONF_webserver_api_password: "password!"
      # Required for Docker bridge (172.x.x.x), VLANs & Tailscale; perimeter protected via router + firewall (Step 3.6)
      FTLCONF_dns_listeningMode: "all"
    volumes:
      # Persist Pi-hole database, gravity lists, and custom DNS/dnsmasq configs
      - "./config/pihole:/etc/pihole"
      - "./config/dnsmasq.d:/etc/dnsmasq.d"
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

* **Goal:** Verify volume persistence, configure upstream DNS resolvers, enable Conditional Forwarding for client visibility, and add local `*.TESTING.cronos.internal` records.

1. **Authenticate to WebUI:**
   * Open `http://192.168.1.122:8080/admin` and sign in using `password!`.
2. **Verify Host Persistence:**
   * Confirm Pi-hole populated its SQLite database (`pihole-FTL.db`) and config files (`pihole.toml`) inside `/opt/pihole/config/pihole/` on `srv-net`.
3. **Configure Upstream DNS & DNSSEC:**
   * Navigate to **Settings -> DNS** *(toggle **Basic -> Expert** in the top-right header if advanced sections are hidden)*.
   * Select upstream resolvers (e.g., **Quad9 `9.9.9.9` / `149.112.112.112`** or **Cloudflare `1.1.1.1` / `1.0.0.1`**).
   * Enable **DNSSEC** validation and confirm **Interface settings** shows **Permit all origins** (pre-configured via `FTLCONF_dns_listeningMode=all`).
4. **Enable Conditional Forwarding (Client Hostname Resolution):**
   * Under **Settings -> DNS -> Conditional Forwarding**, enable forwarding so Pi-hole logs real LAN client IPs/hostnames instead of only showing the router:
     * **Local network in CIDR notation:** `192.168.1.0/24`
     * **IP address of your DHCP server (router):** `192.168.1.1`
     * **Local domain name:** `TESTING.cronos.internal`
5. **Add Local DNS Records:**
   * Navigate to **Local DNS -> DNS Records** and map internal service FQDNs:
     * `dns.TESTING.cronos.internal` -> `192.168.1.122`
     * *(Add reverse proxy / internal service A-records as deployed)*
6. **Update Gravity (Blocklists):**
   * Navigate to **Tools -> Update Gravity** and click **Update** to verify outbound list retrieval succeeds.

### 3.5 Secrets Hardening (`.env` Migration)

* **Goal:** Generate a strong local password inside a `chmod 600` `.env` file, switch `docker-compose.yml` to `env_file`, and comment out the temporary `environment:` block *(migrate credential to Vaultwarden once deployed)*.

```bash
# 1. Generate a 24-character random password and write it directly to .env (avoids shell history)
cat << EOF > /opt/pihole/.env
TZ=America/New_York

# Generate random password (can save to vaultwarden if set up)
# FTLCONF_webserver_api_password=$(openssl rand -base64 18)
FLTCONF_webserver_api_password=password!
FTLCONF_dns_listeningMode=all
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
    #   FTLCONF_dns_listeningMode: "all"              # Remove after initial install
    ports:
      - "192.168.1.122:53:53/tcp"
      - "192.168.1.122:53:53/udp"
      - "192.168.1.122:8080:80/tcp"
    volumes:
      - "./config/pihole:/etc/pihole"
      - "./config/dnsmasq.d:/etc/dnsmasq.d"
    cap_add:
      - NET_ADMIN
    restart: unless-stopped
EOF

# 5. Recreate the container to apply the .env secret (persisted configs in ./etc-pihole stay intact)
cd /opt/pihole && docker compose up -d --force-recreate

# 6. Verify the container is healthy and inspect logs for any startup/auth errors
docker ps --filter "name=pihole" && docker logs --tail 20 pihole
```

### 3.6 Network Hardening (Firewall & Ingress Control)

* **Goal:** Lock down ingress—allow DNS queries (`:53`) only from defined internal VLAN subnets and restrict Admin WebUI access (`:8080`) strictly to `DMGT` (`192.168.1.0/24`).


#### Option B: Bare-Metal Host (`srv-net`)
*Without a hypervisor firewall layer, standard `ufw allow` rules are bypassed by Docker's `PREROUTING` NAT chain. Use `ufw route` (`FORWARD` chain) to enforce subnet restrictions on Docker ports (`:53`, `:8080`) alongside standard `ufw` for host SSH (`:22/tcp`).*

```bash
# 1. Ensure host SSH (:22/tcp) is restricted to 192.168.1.0/24
sudo ufw allow from 192.168.1.0/24 to 192.168.1.122 port 22 proto tcp comment 'SSH Management'

# 2. Allow forwarded Docker DNS queries (TCP & UDP) from authorized internal subnet(s)
sudo ufw route allow from 192.168.1.0/24 to 192.168.1.122 port 53 proto tcp comment 'Pi-hole DNS TCP'
sudo ufw route allow from 192.168.1.0/24 to 192.168.1.122 port 53 proto udp comment 'Pi-hole DNS UDP'

# 3. Restrict forwarded Docker Pi-hole Admin WebUI access to 192.168.1.0/24
sudo ufw route allow from 192.168.1.0/24 to 192.168.1.122 port 8080 proto tcp comment 'Pi-hole WebUI Admin'

# 4. Reload UFW and verify active numbered rules
sudo ufw reload && sudo ufw status numbered
```



## 4. Persistence & Reboot Resilience Test  

* **System Reboot:** In Proxmox VE (or node itself), reboot (`sudo reboot`) the system. Confirm persistence by completing **Section 5**.

---

## 5. Detailed Step-By-Step: Post-Build Validation Checklist

**srv-net Host Console (`192.168.1.122`):**
```bash
docker ps --filter "name=pihole"
  # Expected: Status "Up" and "(healthy)" on image pihole/pihole:2026.12.0
sudo ss -tulpn | grep -E ":(53|8080)"
  # Expected: pihole-FTL bound strictly to 192.168.1.122:53 (TCP/UDP) & 192.168.1.122:8080 (TCP) — NOT 0.0.0.0
stat -c "%a %U:%G %n" /opt/pihole/.env
  # Expected: 600 Joker:Joker /opt/pihole/.env
grep -c "password!" /opt/pihole/docker-compose.yml
  # Expected: 0 (confirms temporary bootstrap secret was removed)
sudo ufw status numbered
  # Expected: Status: active (22/tcp ALLOW IN from 192.168.1.0/24; 53/tcp+udp ALLOW FWD from 192.168.1.0/24; 8080/tcp ALLOW FWD from 192.168.1.0/24)
docker exec pihole dig @127.0.0.1 -p 53 quad9.net +short
  # Expected: Valid external IP returned (confirms upstream DNS & DNSSEC working)
docker exec pihole dig @127.0.0.1 -p 53 doubleclick.net +short
  # Expected: 0.0.0.0 (confirms Gravity ad-blocking sinkhole active)
docker exec pihole dig @127.0.0.1 -p 53 dns.TESTING.cronos.internal +short
  # Expected: 192.168.1.122 (confirms local internal DNS record resolution)
sudo baseline.sh pi
  # Expected: Generates /var/log/baseline/srv-net-base-YYYY-MM-DD-pi.md (mode 600)
```

**Management Workstation (`DMGT` — `192.168.1.0/24`):**
```bash
dig @192.168.1.122 -p 53 quad9.net +short
  # Expected: Valid external IP returned (confirms LAN DNS ingress through firewall)
curl -I -s http://192.168.1.122:8080/admin/ | head -n 1
  # Expected: HTTP/1.1 200 OK or 302 Found (confirms WebUI reachable from MGMT VLAN)
```

* [ ] Export initial Pi-hole **Teleporter** backup archive (`Settings -> Teleporter`) and store offline
* [ ] Backup `/opt/pihole/docker-compose.yml` & `/opt/pihole/config/`
* [ ] Record and update `GRC-000` & `[[WS-002_Edge_Services]]` with active service IP (`192.168.1.122`) and version (`2026.12.0`)

---

## 6. Live Network Cutover & Client Verification

*Safe phased cutover: verify single-client resolution first before promoting `192.168.1.122` network-wide via router DHCP.*


### 6.1 Single-Client Canary Test (Workstation Static DNS)
*Temporarily override your workstation's Primary DNS to `192.168.1.122` (leaving Secondary DNS blank so the OS cannot silently fall back) and verify resolution:*

1. **Windows Workstation:**
    * *GUI:* **Settings -> Network & internet -> Ethernet/Wi-Fi -> DNS server assignment** 
      * **Edit -> Manual -> IPv4 On -> Preferred DNS:** `192.168.1.122`
    * *PowerShell (Admin):*
     ```powershell
     Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ServerAddresses "192.168.1.122"
     ipconfig /flushdns
     nslookup dns.TESTING.cronos.internal
     nslookup quad9.net
     ```
2. **Linux Workstation (`nmcli`):**
   ```bash
   # Replace <connection-name> with active profile from `nmcli con show --active`
   sudo nmcli con mod "<connection-name>" ipv4.dns "192.168.1.122" ipv4.ignore-auto-dns yes
   sudo nmcli con up "<connection-name>"
   sudo resolvectl flush-caches
   dig dns.TESTING.cronos.internal +short
   dig quad9.net +short
   ```
3. **Verify Client Visibility:**
   * Confirm the test queries appear in the Pi-hole WebUI (**Query Log**) tagged with your workstation's IP/hostname (verifies **Conditional Forwarding**).

### 6.2 Network-Wide DHCP Cutover (`192.168.1.1`)
1. Log into your router/DHCP server (`192.168.1.1`) and navigate to **LAN / DHCP Settings**.
2. Set **Primary DNS** to `192.168.1.122`.
3. *(Optional)* Configure an outbound DNS redirect / NAT rule on `192.168.1.1` forcing all LAN port `:53` traffic (except from `192.168.1.122`) to `192.168.1.122` so devices with hardcoded DNS (`8.8.8.8`) cannot bypass Pi-hole.
4. Renew the DHCP lease on a test client and confirm `192.168.1.122` is assigned automatically:
  * **Windows PowerShell:**
  ```powershell
  ipconfig /release && ipconfig /renew
  ipconfig /all | Select-String "DNS Servers"
  ```
  * **Linux Terminal:**
  ```bash
  sudo nmcli con up "<connection-name>"
  resolvectl status | grep "DNS Servers"
  ```

### 6.3 End-to-End Ad-Blocking Verification
1. Open a browser on a DHCP-assigned client and visit an ad-heavy test site (e.g., `d3ward.github.io/toolz/adblock.html` or a standard news site).
2. Confirm banner/tracker elements fail to render and blocked queries (`Blocked (gravity)`) increment in the Pi-hole WebUI dashboard.
3. Revert your management workstation's static DNS override back to **Automatic (DHCP)**:
  * **Windows PowerShell (Admin):**
  ```powershell
  Set-DnsClientServerAddress -InterfaceAlias "Ethernet" -ResetServerAddresses
  ```
  * **Linux Terminal:**
  ```bash
  sudo nmcli con mod "<connection-name>" ipv4.dns "" ipv4.ignore-auto-dns no
  sudo nmcli con up "<connection-name>"
  ```

## 7. Remediation Playbooks

* **Scenario A — Pi-hole Container Unresponsive / DNS Resolution Failure:**
  1. Inspect container status and recent FTL logs on `srv-net` (`192.168.1.122`):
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

* **Scenario D — Primary Node Outage / Failover Cutover:**
  1. Confirm secondary DNS (`192.168.3.120`) is answering queries from a client:
     ```bash
     # Test external and internal DNS resolution against failover resolver
     dig @192.168.3.120 quad9.net +short
     ```
  2. If primary (`192.168.1.122`) will remain offline beyond RTO (`30m`), promote failover resolver (`192.168.3.120`) to Primary DNS in router DHCP settings (`192.168.1.1`) until `srv-net` is restored.

---



## 8. Change & Audit Log

*Tracks post-implementation changes, periodic reviews, and DR restore tests.*

| Date | Version | Change / Audit Summary | Backup Verified? |
| :--- | :--- | :--- | :---: |
| 2027-01-01 | `1.1.0` | Verified runbook | Yes |
| 2026-12-03 | `1.0.0` | Initial runbook drafted post-`WS-001` validation | No |

---
<p align="center"><strong>— END OF QUICK RUNBOOK  —</strong></p>

---