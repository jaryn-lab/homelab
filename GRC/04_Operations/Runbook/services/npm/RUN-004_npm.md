---
doc_id: RUN-004
title: "Nginx Proxy Manager Micro-Service Operational Runbook"
category: operations
status: Active
version: 1.0.0
created: 2026-12-22
last_reviewed: 2026-12-22
tags: [runbook, bare-metal, srv-net, npm, reverse-proxy, baseline]
criticality: Tier-1 # Tier-1 (Critical) | Tier-2 (High) | Tier-3 (Low)
rto: "30m"
rpo: "24h"
---

# RUN-004: Nginx Proxy Manager Micro-Service Operational Runbook

> **Status:** Active | **Node:** `srv-net` | **Guest:** N/A | **Origin:** `[[WS-002_Edge_Services]]`
> **OPSEC & Placeholder Notice:** The IP subnets (`192.168.{vlan}.{host}`), domain examples (`*.TESTING.cronos.internal`), and illustrative host placements documented below are sanitized reference models intended to illustrate segmentation logic. Actual production deployments utilize an isolated, non-default multi-site addressing scheme maintained strictly offline.

## 1. Service Profile & Blast Radius

* **Purpose:** Deploy and harden Nginx Proxy Manager as the internal reverse proxy and TLS termination gateway for `*.TESTING.cronos.internal` services.
* **Runtime & Network Specs:**
  * **Host Baseline:** `Ubuntu Server`
  * **Primary IP:** `192.168.3.122` (VLAN ID: `3` — Name: `Default MGMT` / Zone: `Untrusted`)
  * **Failover IP:** `192.168.3.120` (VLAN ID: `3` — Name: `Default MGMT` / Zone: `Untrusted`)
  * **Internal FQDN:** `https://proxy.TESTING.cronos.internal`
  * **Resource Allocation:** TBD
  * **Listening Ports:** `:80/tcp`, `:443/tcp`, `:81/tcp` *(Admin restricted to MGMT)*
* **Criticality & Continuity Targets:**
  * **Tier:** **Tier 1 (Critical)** — *core ingress & TLS termination dependency*
  * **RTO (Max Downtime):** `30 minutes`
  * **RPO (Max Data Loss):** `24 hours`
* **Dependencies & Blast Radius:**
  * **Upstream Dependencies:** *Hardware resources, `[[RUN-003_Pi-hole]]` (Local DNS A/CNAME resolution)*
  * **Downstream Impact:** *Internal HTTPS routing & WebUI access for all `*.TESTING.cronos.internal` services*

---

## 2. Zero Trust & Security Controls

* **Access & Ingress Control:**
  * **Tailscale ACL Tag:** `TBD` *(Planned: `tag:net` — accessible only by `tag:admin` / `tag:homelab-client`)*
  * **Exposure Boundary:** Internal LAN (`192.168.1.0/24`) only; **zero WAN ports exposed** on Perimeter-Gateway *(Tailscale mesh TBD)*.
  * **Host Firewall:** Default `deny`; `:80/tcp` & `:443/tcp` allowed from authorized VLANs; `:81/tcp` restricted strictly to `Primary MGMT` (`192.168.2.0/24`).
* **Identity & Secrets Management:**
  * **Authentication:** Host SSH `key-only` *(NPM Admin UI Local Account — OIDC/SSO **TBD**)*
  * **Secrets Location:** **TBD** *(Planned: Vaultwarden > `Homelab / MGMT / Nginx Proxy Manager` — zero secrets committed to Git)*
* **Data Protection & Internal PKI:**
  * **Data Classification:** `Internal Configs` / `TLS Private Keys & Proxy Hosts`
  * **Persistent Paths:** `/opt/npm/data`, `/opt/npm/letsencrypt`
  * **TLS Certificate:** **TBD** *(Planned: Internal Root CA `*.TESTING.cronos.internal` via Step-CA; temporary self-signed/custom certs during bootstrap)*
* **Telemetry & Monitoring:**
  * **SIEM Integration:** **TBD** *(Planned: Wazuh agent ingesting `/opt/npm/data/logs/*.log` to `siem.TESTING.cronos.internal`)*
  * **Health Probe:** **TBD** *(Planned: Uptime Kuma `60s` check on `https://proxy.TESTING.cronos.internal`)*

---

## 3. Nginx Proxy Manager Installation & Hardening

*Repeatable deployment workflow: verify base OS and port availability, bring Nginx Proxy Manager online cleanly, configure proxy hosts and DNS records, then lock down secrets and firewall rules.*

### 3.1 Base OS Prerequisite (`RUN-002`)

* **Target Host:** `srv-net` (`192.168.3.122`)
* **Checklist:**
  * [ ] Complete `[[RUN-002_Ubuntu_Base]]` (Ubuntu Server baseline & SSH hardening)
  * [ ] Confirm static IP `192.168.3.122` is active on VLAN `3` (`Default MGMT`)
  * [ ] Verify non-root admin `Joker` has `sudo` and SSH key-only access
  * [ ] Confirm Docker Engine and Docker Compose plugin are active
  * [ ] Verify ports `:80`, `:443`, and `:81` are unoccupied (`sudo ss -tulpn | grep -E ":(80|443|81)"`)

### 3.2 Initial Container Deployment

* **Goal:** Create persistent storage folders and bring up a version-pinned Nginx Proxy Manager container (`jc21/nginx-proxy-manager:2.12.3`) bound explicitly to `192.168.3.122`.

```bash
# 1. Create persistent host directories for NPM SQLite database, proxy configs, and SSL certs
sudo mkdir -p /opt/npm/{data,letsencrypt}

# 2. Transfer ownership to your non-root admin user so you can manage configs without root
sudo chown -R Joker:Joker /opt/npm

# 3. Generate docker-compose.yml pinned to release tag 2.12.3 (never :latest)
cat << 'EOF' > /opt/npm/docker-compose.yml
services:
  npm:
    container_name: npm
    image: jc21/nginx-proxy-manager:2.12.3
    ports:
      # Bind HTTP, HTTPS, and Admin UI explicitly to 192.168.3.122 so Docker doesn't hijack 0.0.0.0
      - "192.168.3.122:80:80"
      - "192.168.3.122:443:443"
      - "192.168.3.122:81:81"
    environment:
      # Set container timezone for accurate proxy access/error log timestamps
      TZ: "America/New_York"
      # Disable IPv6 inside container if host VLAN is IPv4-only
      DISABLE_IPV6: "true"
    volumes:
      # Persist SQLite database, Nginx proxy host configs, access logs, and SSL certificates
      - "./data:/data"
      - "./letsencrypt:/etc/letsencrypt"
    restart: unless-stopped
EOF

# 4. Pull the pinned image and start the container in detached (background) mode
cd /opt/npm && docker compose up -d

# 5. Verify container status shows "Up"
docker ps --filter "name=npm"
```

### 3.3 Admin Onboarding, DNS & Proxy Host Configuration

* **Goal:** Replace default bootstrap credentials, map `*.TESTING.cronos.internal` in Pi-hole (`[[RUN-003_Pi-hole]]`), and configure NPM's first self-hosted proxy route.

1. **Authenticate & Rotate Default Admin Credentials:**
   * Open `http://192.168.3.122:81` from `Primary MGMT` (`192.168.2.0/24`).
   * Sign in with default bootstrap credentials (`admin@example.com` / `changeme`).
   * Immediately update **Name**, **Email**, and set a strong **Admin Password** *(record offline until Vaultwarden is deployed)*.
2. **Verify Host Persistence:**
   * Confirm NPM populated `database.sqlite`, `nginx/`, and `logs/` inside `/opt/npm/data/` on `srv-net`.
3. **Add Local DNS Records in Pi-hole (`[[RUN-003_Pi-hole]]`):**
   * In Pi-hole WebUI (**Local DNS -> DNS Records**), add A-records pointing to `192.168.3.122`:
     * `proxy.TESTING.cronos.internal` -> `192.168.3.122`
     * `dns.TESTING.cronos.internal` -> `192.168.3.122`
4. **Create Proxy Hosts (NPM & Pi-hole):**
   * Under **Hosts -> Proxy Hosts -> Add Proxy Host**:
     * **NPM Admin:** `proxy.TESTING.cronos.internal` -> Forward `http` / `192.168.3.122` / `81` (enable **Block Common Exploits**).
     * **Pi-hole WebUI:** `dns.TESTING.cronos.internal` -> Forward `http` / `srv-net` (`192.168.3.122`) / `8080` (enable **Block Common Exploits**).

### 3.4 Secrets & Config Hardening

* **Goal:** Lock down `/opt/npm/data` permissions (contains SQLite DB and SSL private keys) and move runtime environment variables into a `chmod 600` `.env` file.

```bash
# 1. Create a locked-down .env file for container environment settings
cat << 'EOF' > /opt/npm/.env
TZ=America/New_York
DISABLE_IPV6=true
EOF

# 2. Restrict permissions on .env and /opt/npm/data (protects SQLite DB & TLS private keys)
chmod 600 /opt/npm/.env
chmod 700 /opt/npm/data /opt/npm/letsencrypt

# 3. Update docker-compose.yml to load .env via env_file
cat << 'EOF' > /opt/npm/docker-compose.yml
services:
  npm:
    container_name: npm
    image: jc21/nginx-proxy-manager:2.12.3
    env_file:
      - .env
    ports:
      - "192.168.3.122:80:80"
      - "192.168.3.122:443:443"
      - "192.168.3.122:81:81"
    volumes:
      - "./data:/data"
      - "./letsencrypt:/etc/letsencrypt"
    restart: unless-stopped
EOF

# 4. Recreate container cleanly and verify startup logs
cd /opt/npm && docker compose up -d --force-recreate && docker logs --tail 20 npm
```

### 3.5 Network Hardening (Host Firewall / UFW)

* **Goal:** Allow HTTP/HTTPS proxy traffic (`:80`, `:443`) from defined internal VLANs while locking Admin port `:81` strictly to `Primary MGMT` (`192.168.2.0/24`).

```bash
# 1. Allow HTTP (:80) and HTTPS (:443) proxy traffic from authorized subnet(s)
sudo ufw allow from 192.168.1.0/24 to 192.168.3.122 port 80 proto tcp comment 'NPM HTTP'
sudo ufw allow from 192.168.1.0/24 to 192.168.3.122 port 443 proto tcp comment 'NPM HTTPS'

# 2. Restrict NPM Admin UI (:81) to 192.168.1.0/24
sudo ufw allow from 192.168.1.0/24 to 192.168.3.122 port 81 proto tcp comment 'NPM Admin UI'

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
docker ps --filter "name=npm"
  # Expected: Status "Up" on image jc21/nginx-proxy-manager:2.12.3
sudo ss -tulpn | grep -E ":(80|443|81)"
  # Expected: nginx bound strictly to 192.168.3.122:80, :443, & :81 — NOT 0.0.0.0
stat -c "%a %U:%G %n" /opt/npm/.env /opt/npm/data /opt/npm/letsencrypt
  # Expected: 600 on .env; 700 on data & letsencrypt owned by Joker:Joker
sudo ufw status numbered
  # Expected: Status: active (80 & 443 ALLOW from internal VLANs; 81 ALLOW strictly from 192.168.2.0/24)
```

**Management Workstation (`Primary MGMT` — `192.168.2.0/24`):**
```bash
curl -I -s http://proxy.TESTING.cronos.internal | head -n 1
  # Expected: HTTP/1.1 200 OK or 302 Found (confirms Pi-hole DNS + NPM proxy host routing end-to-end)
curl -I -s http://dns.TESTING.cronos.internal/admin/ | head -n 1
  # Expected: HTTP/1.1 200 OK or 302 Found (confirms reverse proxy routing to Pi-hole WebUI)
```

* [ ] Verify `admin@example.com` default login is disabled/replaced
* [ ] Create offline backup archive of `/opt/npm/data/database.sqlite`, `/opt/npm/data/nginx/`, and `/opt/npm/docker-compose.yml`
* [ ] Record and update `GRC-000` & `[[WS-002_Edge_Services]]` with active service IP (`192.168.3.122`) and version (`2.12.3`)

---

## 6. Remediation Playbooks

* **Scenario A — Reverse Proxy 502 Bad Gateway on Upstream Service:**
  1. Verify the target upstream container/service is running and reachable from `srv-net` (`192.168.3.122`):
     ```bash
     # Test direct connectivity from NPM host to upstream backend IP:port
     curl -I -s http://<upstream-ip>:<upstream-port> | head -n 1
     # Inspect NPM Nginx proxy error logs for connection refused or timeout details
     tail -n 30 /opt/npm/data/logs/proxy-host-*_error.log
     ```
  2. Correct the **Forward Hostname / IP**, **Port**, or **Scheme (`http` vs `https`)** in NPM Proxy Host settings → validate via **Section 5**.

* **Scenario B — NPM Container Fails to Start / Port 80 or 443 Conflict:**
  1. Identify any service holding `:80` or `:443` and inspect container logs:
     ```bash
     sudo ss -tulpn | grep -E ":(80|443|81)"
     docker logs --tail 30 npm
     ```
  2. Stop conflicting web daemon (e.g., `apache2` or host `nginx`) or recreate container (`cd /opt/npm && docker compose up -d --force-recreate`) → validate via **Section 5**.

* **Scenario C — Locked Out of NPM Admin UI (`:81`) or Misconfigured Proxy Host:**
  1. Connect via SSH (`ssh Joker@192.168.3.122`), temporarily allow `:81` from `192.168.2.0/24` in UFW if blocked, and inspect generated Nginx configs:
     ```bash
     sudo ufw allow from 192.168.2.0/24 to 192.168.3.122 port 81 proto tcp
     ls -la /opt/npm/data/nginx/proxy_host/
     ```
  2. Fix or disable the broken proxy host in NPM WebUI (`http://192.168.3.122:81`) → validate via **Section 5**.

* **Scenario D — Primary Proxy Node Outage / Failover Cutover (`192.168.3.120`):**
  1. Confirm secondary NPM instance (`192.168.3.120`) is up and holding synced `/opt/npm/data` configs.
  2. Update `*.TESTING.cronos.internal` A-records in Pi-hole (`[[RUN-003_Pi-hole]]`) to point to `192.168.3.120` until `srv-net` is restored.

---

## 7. Change Log & Audit

| Version | Date | Author | Summary of Changes |
| :--- | :--- | :--- | :--- |
| `1.0.0` | `2026-12-22` | `Joker` | Initial Nginx Proxy Manager (`2.12.3`) deployment, UFW hardening, and validation baseline |
