---
doc_id: RUN-005
title: "Vaultwarden Micro-service Operational Runbook"
category: operations
status: Active
version: 1.0.0
created: 2026-12-22
last_reviewed: 2026-12-23
tags: [runbook, bare-metal, srv-sec-01, vaultwarden, secrets, baseline]
criticality: Tier-1 # Tier-1 (Critical) | Tier-2 (High) | Tier-3 (Low)
rto: "30m"
rpo: "1h"
---

# RUN-005: Vaultwarden Micro-Service Operational Runbook

> **Status:** Active | **Node:** `srv-sec-01` | **Guest:** N/A | **Origin:** `[[WS-003_Core_Services]]`
> **OPSEC & Placeholder Notice:** The IP subnets (`192.168.{vlan}.{host}`), domain examples (`*.TESTING.cronos.internal`), and illustrative host placements documented below are sanitized reference models intended to illustrate segmentation logic. Actual production deployments utilize an isolated, non-default multi-site addressing scheme maintained strictly offline.

## 1. Service Profile & Blast Radius

* **Purpose:** Deploy and harden Vaultwarden as the self-hosted, zero-knowledge credential vault and break-glass secrets repository for `*.TESTING.cronos.internal`.
* **Runtime & Network Specs:**
  * **Host Baseline:** `Ubuntu Server`
  * **Primary IP:** `192.168.3.137` (VLAN ID: `3` — Name: `Default MGMT` / Zone: `Untrusted`)
  * **Internal FQDN:** `https://vault.TESTING.cronos.internal`
  * **Resource Allocation:** TBD
  * **Listening Ports:** `:8080/tcp` *(Internal backend; HTTPS/WebCrypto enforced via `[[RUN-004_npm]]`)*
* **Criticality & Continuity Targets:**
  * **Tier:** **Tier 1 (Critical)** — *central identity, API token & break-glass credential store*
  * **RTO (Max Downtime):** `30 minutes`
  * **RPO (Max Data Loss):** `1 hour`
* **Dependencies & Blast Radius:**
  * **Upstream Dependencies:** *Hardware resources, `[[RUN-003_pihole]]` (Local DNS), `[[RUN-004_npm]]` (Mandatory TLS termination for WebCrypto API)*
  * **Downstream Impact:** *Loss of real-time credential retrieval & break-glass access across all lab nodes (mitigated via offline KeePassXC / encrypted Restic vault snapshots)*

---

## 2. Zero Trust & Security Controls

* **Access & Ingress Control:**
  * **Tailscale ACL Tag:** `TBD` *(Planned: `tag:sec` — accessible only by `tag:admin` / `tag:homelab-client`)*
  * **Exposure Boundary:** Internal LAN (`192.168.1.0/24`) only; **zero WAN ports exposed** on Perimeter-Gateway *(Tailscale mesh TBD)*.
  * **Host Firewall:** Default `deny`; restricted to `:22/tcp` (MGMT) and `:8080/tcp` strictly from Reverse Proxy (`192.168.3.122`) and authorized subnets.
* **Identity & Secrets Management:**
  * **Authentication:** Host SSH `key-only` *(Vaultwarden Master Password + TOTP / WebAuthn MFA; `/admin` panel disabled post-bootstrap or protected by Argon2id `ADMIN_TOKEN`)*
  * **Secrets Location:** Break-glass master password & Argon2id `ADMIN_TOKEN` stored offline in encrypted physical media *(Bootstrap secrets migrated out of `docker-compose.yml` into `chmod 600 .env`)*
* **Data Protection & Internal PKI:**
  * **Data Classification:** `Restricted` *(Encrypted SQLite/PostgreSQL vault database, RSA keys, attachments)*
  * **Persistent Paths:** `/opt/vaultwarden/data` *(Contains `db.sqlite3`, `rsa_key*`, `attachments/`, `sends/`)*
  * **TLS Certificate:** **Mandatory** via `[[RUN-004_npm]]` *(Modern browsers block WebCrypto API over plain HTTP; uses Internal Root CA `*.TESTING.cronos.internal` via Step-CA)*
* **Telemetry & Monitoring:**
  * **SIEM Integration:** **TBD** *(Planned: Wazuh agent monitoring `/opt/vaultwarden/data/vaultwarden.log` for failed login bursts & `/admin` access to `siem.TESTING.cronos.internal`)*
  * **Health Probe:** **TBD** *(Planned: Uptime Kuma `60s` check on `https://vault.TESTING.cronos.internal/alive`)*

---

## 3. Vaultwarden Installation & Hardening

*Repeatable deployment workflow: verify base OS, bring Vaultwarden online cleanly, configure reverse proxy TLS and DNS records, then lock down secrets, signups, and firewall rules.*

### 3.1 Base OS Prerequisite (`RUN-002`)

* **Target Host:** `srv-sec-01` (`192.168.3.137`)
* **Checklist:**
  * [ ] Complete `[[RUN-002_Ubuntu_Base]]` (Ubuntu Server baseline & SSH hardening)
  * [ ] Confirm static IP `192.168.3.137` is active on VLAN `3` (`Default MGMT`)
  * [ ] Verify non-root admin `Joker` has `sudo` and SSH key-only access
  * [ ] Confirm Docker Engine and Docker Compose plugin are active
  * [ ] Verify port `:8080` is unoccupied (`sudo ss -tulpn | grep :8080`)


### 3.2 Reverse Proxy & DNS Prerequisite (`RUN-003` & `RUN-004`)

Modern browsers block the WebCrypto API required by Vaultwarden over plain HTTP (`http://`). Before creating your master account, map the internal FQDN and configure HTTPS termination:

1. **Add Local DNS A-Record in Pi-hole (`[[RUN-003_pihole]]`):**
   * In Pi-hole WebUI (**Local DNS -> DNS Records**), map `vault.TESTING.cronos.internal` -> `192.168.3.122` (Nginx Proxy Manager).
2. **Create HTTPS Proxy Host in Nginx Proxy Manager (`[[RUN-004_npm]]`):**
   * Under **Hosts -> Proxy Hosts -> Add Proxy Host**:
     * **Domain Names:** `vault.TESTING.cronos.internal`
     * **Scheme / Forward Host / Port:** `http` / `192.168.3.137` / `8080`
     * **Security:** Enable **Block Common Exploits** and **Websockets Support** (required for live vault sync).
     * **SSL Tab:** Select your `*.TESTING.cronos.internal` Internal Root CA certificate and enable **Force SSL**.


### 3.3 Initial Container Deployment

* **Goal:** Create persistent storage folders and bring up a baseline Vaultwarden container bound explicitly to `192.168.3.137` before migrating secrets to `.env` or applying firewall restrictions.

```bash
# 1. Create persistent host directory for Vaultwarden SQLite DB, RSA keys, and attachments
sudo mkdir -p /opt/vaultwarden/data

# 2. Transfer ownership to your non-root admin user so you can manage configs without root
sudo chown -R Joker:Joker /opt/vaultwarden

# 3. Generate a minimal docker-compose.yml bound explicitly to 192.168.3.137
cat << 'EOF' > /opt/vaultwarden/docker-compose.yml
services:
  vaultwarden:
    container_name: vaultwarden
    # Pin to specific release tag (never :latest)
    image: vaultwarden/server:1.38.0
    ports:
      # Bind WebUI/API explicitly to host IP so Docker doesn't hijack 0.0.0.0
      - "192.168.3.137:8080:80"
    environment:
      TZ: "America/New_York"
      DOMAIN: "https://vault.TESTING.cronos.internal"
      # Allow initial admin account creation during bootstrap (disabled in Step 3.5)
      SIGNUPS_ALLOWED: "true"
      # Temporary bootstrap admin token (replaced with Argon2id hash in .env in Step 3.5)
      ADMIN_TOKEN: "changeme_bootstrap_token"
    volumes:
      # Persist SQLite database, cryptographic keys, attachments, and sends
      - "./data:/data"
    restart: unless-stopped
EOF

# 4. Pull the pinned image and start the container in detached (background) mode
cd /opt/vaultwarden && docker compose up -d

# 5. Verify container status shows "Up" and "(healthy)"
docker ps --filter "name=vaultwarden"
```

### 3.4 Vault Onboarding, MFA & Folder Taxonomy

* **Goal:** Verify volume persistence, create the primary admin vault over HTTPS, enforce MFA, and establish the GRC folder structure before locking down public signups.

1. **Create Primary Admin Account:**
   * Open `https://vault.TESTING.cronos.internal` from Primary MGMT (`192.168.1.0/24`).
   * Click **Create Account**, register your primary admin email, and set a high-entropy **Master Password** *(record break-glass copy offline in encrypted physical storage)*.
2. **Enforce Multi-Factor Authentication (MFA):**
   * Sign into the Web Vault -> **Settings -> Security -> Two-step Login**.
   * Configure **Authenticator App (TOTP)** and/or **Passkey / WebAuthn**, and store the recovery code offline alongside your master password.
3. **Verify Host Persistence:**
   * Confirm Vaultwarden populated `db.sqlite3`, `rsa_key.pem`, and `rsa_key.pub.pem` inside `/opt/vaultwarden/data/` on `srv-sec-01`.
4. **Initialize GRC Vault Folder Taxonomy:**
   * Create top-level folders aligned to your control planes (`vars_pub.yml` `plane` attributes) so secrets remain cleanly segregated:
     * `Homelab / MGMT` *(Hypervisors, switches, router, IPMI)*
     * `Homelab / CTRL` *(Pi-hole, NPM, Tailscale, Step-CA, Wazuh, Ansible)*
     * `Homelab / DATA` *(PBS, Nextcloud, Immich, Home Assistant)*
     * `Homelab / Break-Glass` *(Root CA private key passphrases, offline recovery tokens)*


### 3.5 Secrets & Registration Hardening (`.env` Migration & Argon2id)

* **Goal:** Disable open user signups (`SIGNUPS_ALLOWED=false`), hash the admin token using Vaultwarden's built-in Argon2id generator inside a `chmod 600` `.env` file, lock down `/opt/vaultwarden/data` permissions (`chmod 700`), and comment out the temporary `environment:` block.

```bash
# 1. Generate a random 32-byte admin token and hash it with Vaultwarden's Argon2id utility
RAW_TOKEN=\$(openssl rand -base64 32)
HASHED_TOKEN=\$(docker exec vaultwarden /vaultwarden hash --preset owasp <<< "\$RAW_TOKEN" | grep 'ADMIN_TOKEN=')

# 2. Print the raw token once so you can store it offline for emergency /admin access
echo "SAVE OFFLINE -> Raw Admin Token: \$RAW_TOKEN"

# 3. Write hardened runtime config to .env (disables open signups and injects Argon2id hash)
cat << EOF > /opt/vaultwarden/.env
TZ=America/New_York
DOMAIN=https://vault.TESTING.cronos.internal
SIGNUPS_ALLOWED=false
INVITATIONS_ALLOWED=false
SHOW_PASSWORD_HINT=false
LOG_FILE=/data/vaultwarden.log
LOG_LEVEL=warn
EXTENDED_LOGGING=true
\$HASHED_TOKEN
EOF

# 4. Clear sensitive shell variables from current session memory
unset RAW_TOKEN HASHED_TOKEN

# 5. Restrict permissions on .env (600) and /opt/vaultwarden/data (700) to protect SQLite DB & RSA keys
chmod 600 /opt/vaultwarden/.env
chmod 700 /opt/vaultwarden/data

# 6. Update docker-compose.yml to load .env via env_file and comment out temporary bootstrap secrets
cat << 'EOF' > /opt/vaultwarden/docker-compose.yml
services:
  vaultwarden:
    container_name: vaultwarden
    image: vaultwarden/server:1.38.0
    env_file:
      # Automatically injects hardened config & Argon2id ADMIN_TOKEN from /opt/vaultwarden/.env
      - .env
    # environment:                                          # Remove after initial install
    #   TZ: "America/New_York"                              # Remove after initial install
    #   DOMAIN: "https://vault.TESTING.cronos.internal" # Remove after initial install
    #   SIGNUPS_ALLOWED: "true"                             # Remove after initial install
    #   ADMIN_TOKEN: "changeme_bootstrap_token"             # Remove after initial install
    ports:
      - "192.168.3.137:8080:80"
    volumes:
      - "./data:/data"
    restart: unless-stopped
EOF

# 7. Recreate the container to apply .env hardening (persisted vault DB & RSA keys stay intact)
cd /opt/vaultwarden && docker compose up -d --force-recreate

# 8. Verify container health and inspect startup logs
docker ps --filter "name=vaultwarden" && docker logs --tail 20 vaultwarden
```

### 3.6 Network Hardening (Host Firewall / UFW)

* **Goal:** Lock down host ingress—allow HTTP backend traffic (`:8080`) strictly from the Reverse Proxy (`192.168.3.122`) and authorized internal subnets (`192.168.1.0/24`) while preventing unauthorized lateral access.

```bash
# 1. Allow HTTP backend traffic from Nginx Proxy Manager (192.168.3.122) for HTTPS termination
sudo ufw allow from 192.168.3.122 to 192.168.3.137 port 8080 proto tcp comment 'Vaultwarden NPM Reverse Proxy'

# 2. Allow direct backend access from Primary MGMT (192.168.1.0/24) for break-glass/CLI validation
sudo ufw allow from 192.168.1.0/24 to 192.168.3.137 port 8080 proto tcp comment 'Vaultwarden MGMT Admin'

# 3. Reload UFW and verify active numbered rules
sudo ufw reload && sudo ufw status numbered
```

---

## 4. Persistence & Reboot Resilience Test

* **System Reboot:** In Proxmox VE (or node itself), reboot (`sudo reboot`) the system. Confirm persistence by completing **Section 5**.

---

## 5. Post-Build Validation Checklist

**srv-sec-01 Host Console (`192.168.3.137`):**
```bash
docker ps --filter "name=vaultwarden"
  # Expected: Status "Up" and "(healthy)" on image vaultwarden/server:1.38.0
sudo ss -tulpn | grep :8080
  # Expected: docker-proxy bound strictly to 192.168.3.137:8080 — NOT 0.0.0.0
stat -c "%a %U:%G %n" /opt/vaultwarden/.env /opt/vaultwarden/data
  # Expected: 600 on .env and 700 on data owned by Joker:Joker
grep -c "changeme_bootstrap_token" /opt/vaultwarden/docker-compose.yml
  # Expected: 0 (confirms temporary bootstrap secret was removed)
sudo ufw status numbered
  # Expected: Status: active (8080/tcp ALLOW from 192.168.3.122 & 192.168.1.0/24)
curl -s http://192.168.3.137:8080/alive
  # Expected: Timestamp string returned with HTTP 200 OK (confirms Vaultwarden API healthy)
```

**Management Workstation (`Primary MGMT` — `192.168.2.0/24`):**
```bash
curl -I -s https://vault.TESTING.cronos.internal | head -n 1
  # Expected: HTTP/1.1 200 OK (confirms Pi-hole DNS + NPM TLS proxy routing end-to-end)
curl -s https://vault.TESTING.cronos.internal/alive
  # Expected: Timestamp string returned over HTTPS (confirms WebCrypto-safe TLS endpoint)
```

* [ ] Verify public account registration is blocked (`SIGNUPS_ALLOWED=false` prevents creating new accounts on the login page)
* [ ] Verify Master Password + MFA (TOTP/WebAuthn) login succeeds and recovery codes are stored offline
* [ ] Export an encrypted JSON/CSV backup archive of the initial vault and store offline alongside `/opt/vaultwarden/docker-compose.yml` & `/opt/vaultwarden/data/rsa_key*`
* [ ] Record and update `GRC-000` & `[[WS-003_Core_Services]]` with active service IP (`192.168.3.137`) and version (`1.38.0`)

---


## 6. Remediation Playbooks

* **Scenario A — Vaultwarden Container Unresponsive / 502 Bad Gateway:**
  1. Inspect container status, healthcheck, and recent logs on `srv-sec-01` (`192.168.3.137`):
     ```bash
     # Check container status and inspect last 30 log lines for SQLite lock or startup errors
     docker ps -a --filter "name=vaultwarden" && docker logs --tail 30 vaultwarden
     # Restart the Vaultwarden container
     cd /opt/vaultwarden && docker compose restart
     ```
  2. Escalate if container fails to recover: `cd /opt/vaultwarden && docker compose up -d --force-recreate` → verify upstream TLS proxy host in `[[RUN-004_npm]]` (`192.168.3.122`) → validate via **Section 5**.

* **Scenario B — Browser WebCrypto API Error ("Cannot read properties of undefined (reading 'importKey')"):**
  1. Confirm the client is accessing `https://vault.TESTING.cronos.internal` over HTTPS rather than plain `http://192.168.3.137:8080`.
  2. Verify `vault.TESTING.cronos.internal` resolves to `192.168.3.122` (`dig @192.168.3.122 vault.TESTING.cronos.internal +short`) and that **Force SSL** is enabled on the Nginx Proxy Manager host (`[[RUN-004_npm]]`) → validate via **Section 5**.

* **Scenario C — Lost Master Password, Lost MFA Device, or Compromised `ADMIN_TOKEN`:**
  1. **Lost MFA Device (with Master Password known):** Temporarily enable `/admin` access by rotating `ADMIN_TOKEN` in `/opt/vaultwarden/.env`, recreate the container, log into `https://vault.TESTING.cronos.internal/admin`, and select **Users -> Disable 2FA** for the affected account.
  2. **Master Password Unrecoverable (Zero-Knowledge Architecture):** Vaultwarden cannot reset a forgotten Master Password. Re-initialize `/opt/vaultwarden/data` from the latest encrypted offline vault export or Proxmox Backup Server (`pbs-sto`) snapshot, then re-enroll MFA immediately.
  3. Immediately clear or rotate `ADMIN_TOKEN` in `/opt/vaultwarden/.env` after recovery (`cd /opt/vaultwarden && docker compose up -d --force-recreate`) → validate via **Section 5**.

* **Scenario D — Primary Node Outage / Break-Glass Failover (`192.168.3.137` Offline):**
  1. Because `Vaultwarden` is a single-node Tier-1 service (`srv-sec-01`), retrieve the encrypted offline break-glass archive (`KeePassXC` / Restic snapshot on physical offline media) to access critical infrastructure credentials during the outage.
  2. Once `srv-sec-01` (`192.168.3.137`) is restored within RTO (`30m`), restore `/opt/vaultwarden/data` (`db.sqlite3`, `rsa_key*`, `attachments/`) from `pbs-sto` (`192.168.4.155`) and validate via **Section 5**.

---

## 7. Change & Audit Log

*Tracks post-implementation changes, periodic reviews, and DR restore tests.*

| Date | Version | Change / Audit Summary | Backup Verified? |
| :--- | :--- | :--- | :---: |
| 2026-12-22 | `1.0.0` | Initial runbook drafted post-`WS-003` architecture baseline | No |

---
<p align="center"><strong>— END OF QUICK RUNBOOK // REFERENCE & WALKTHROUGH BELOW —</strong></p>

---
