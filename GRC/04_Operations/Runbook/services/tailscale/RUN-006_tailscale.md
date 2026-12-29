---
doc_id: RUN-006
title: "TAILSCALE Micro-service Operational Runbook"
category: operations
status: Active
version: 1.0.0
created: 2026-12-22
last_reviewed: 2026-12-29
tags: [runbook, bare-metal, ['pve-node'], vaultwarden, secrets, baseline]
criticality: Tier-1 # Tier-1 (Critical) | Tier-2 (High) | Tier-3 (Low)
rto: "30m"
rpo: "1h"
---

# RUN-006: TAILSCALE Micro-Service Operational Runbook

> **Status:** Active | **Primary:** `vm-net` | **Failover:** `None` | **Origin:** `[[WS-002_Edge_Services]]`
> **Sanitization Notice:** Subnets, Tailscale overlay IPs, and `*.TESTING.cronos.internal` domains shown here are sanitized placeholders. Production addressing and ACL policies stay offline.

## 1. Service Profile & Blast Radius

* **Purpose:** Provide encrypted Zero Trust remote access and subnet routing across primary edge gateways without opening inbound WAN ports.
* **Runtime & Network Specs:**
  * **Host OS:** `Ubuntu Server`
  * **Primary Node:** `vm-net` — LAN `192.168.3.120` (VLAN 3: CTRL SRVs) | Overlay ` tgt.tail_ip `
  * **ACL Tags:** Gateway `444` | Clients `444`
  * **Listening Ports:** `:41641/udp` (WireGuard direct peer transport)
* **Criticality & Continuity Targets:**
  * **Tier:** **Tier 1 (Critical)** — *sole encrypted remote ingress and subnet router*
  * **RTO / RPO:** `15 minutes` (automatic HA route failover) / `1 hour` (versioned ACL policy)
* **Dependencies & Blast Radius:**
  * **Upstream:** Outbound HTTPS (`443/tcp`) to Tailscale coordination servers, `[[RUN-003_pihole]]` (`192.168.3.120`) for split-DNS
  * **Downstream:** Loss of remote admin access if both `vm-net` go offline simultaneously

---

## 2. Zero Trust & Security Controls

* **Access & Ingress Control:**
  * **Zero WAN Exposure:** Zero ports forwarded on perimeter router; ingress requires authenticated identity + device posture tagged `444`.
  * **Host Firewall:** Default `deny`; allow `:41641/udp` inbound for direct WireGuard tunnels and restrict SSH (`:22/tcp`) to `192.168.2.0/24` and `tailscale0`.
* **Identity & Secrets Management:**
  * **Authentication:** SSO/IdP with MFA enforced on Tailscale tailnet; `444` nodes provisioned via reusable, ephemeral-disabled auth keys stored in Vaultwarden (`Homelab / CTRL / TAILSCALE`).
* **Data Protection & Split-DNS:**
  * **Data Classification:** `Confidential` *(Tailnet ACL JSON, node state keys in `/var/lib/tailscale/`)*
  * **Split-DNS:** Tailscale Global Nameservers restricted to `192.168.3.120` for `TESTING.cronos.internal` queries.
* **Telemetry & Monitoring:**
  * **SIEM & Probes:** Wazuh agent monitoring `tailscaled` journal logs on `vm-net`; Uptime Kuma ICMP/SSH probe over `tailscale0`.

---

## 3. TAILSCALE Installation & Hardening

### 3.1 Host Prerequisites (`RUN-002`)

* **Primary Gateway:** `vm-net` (`192.168.3.120`)
* Confirm Ubuntu baseline hardening (`[[RUN-002_Ubuntu_Base]]`) is complete and outbound HTTPS (`443/tcp`) is reachable.

### 3.2 Kernel IP Forwarding

Enable IPv4 and IPv6 packet forwarding on `vm-net` so they can act as subnet routers:

```bash
cat << 'EOF' | sudo tee /etc/sysctl.d/99-tailscale.conf
net.ipv4.ip_forward = 1
net.ipv6.conf.all.forwarding = 1
EOF
sudo sysctl -p /etc/sysctl.d/99-tailscale.conf
```

### 3.3 Package Install & Subnet Router Enrollment

1. Install the official Tailscale package via APT on `vm-net` (`sudo apt update && sudo apt install -y tailscale`).
2. Generate an auth key tagged `444` in the Tailscale admin console, then enroll both gateways advertising `192.168.1.0/24,192.168.2.0/24,192.168.3.0/24,192.168.4.0/24,192.168.5.0/24,192.168.6.0/24`:

```bash
sudo tailscale up \
  --advertise-routes=192.168.1.0/24,192.168.2.0/24,192.168.3.0/24,192.168.4.0/24,192.168.5.0/24,192.168.6.0/24 \
  --advertise-tags=444 \
  --accept-dns=false
```

3. Approve the advertised subnet routes in the Tailscale admin console (or via ACL `autoApprovers` for `444`). Because both `vm-net` advertise identical routes, Tailscale automatically handles high-availability route failover.

### 3.4 Host Firewall & Routing Hardening (UFW)

Lock down host ingress on `vm-net`, permit direct WireGuard UDP traffic (`:41641`), and enable routed forwarding from `tailscale0`:

```bash
# Allow direct peer-to-peer WireGuard tunnels and overlay interface traffic
sudo ufw allow 41641/udp comment 'Tailscale WireGuard'
sudo ufw allow in on tailscale0 comment 'Tailscale Overlay Ingress'
# Enable routed subnet forwarding in /etc/default/ufw (DEFAULT_FORWARD_POLICY="ACCEPT")
sudo sed -i 's/DEFAULT_FORWARD_POLICY="DROP"/DEFAULT_FORWARD_POLICY="ACCEPT"/' /etc/default/ufw
sudo ufw reload
```

---

## 4. Persistence & Reboot Test

Reboot both gateways (`sudo reboot`) and confirm `tailscaled` reconnects and re-advertises routes automatically before proceeding to **Section 5**.

---

## 5. Validation Checklist

Run on `vm-net` (`192.168.3.120`):

```bash
systemctl is-active tailscaled
tailscale status
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
sudo ufw status verbose
```

* [ ] Both gateways appear online with `444` and approved routes (`192.168.1.0/24, 192.168.2.0/24, 192.168.3.0/24, 192.168.4.0/24, 192.168.5.0/24, 192.168.6.0/24`) in the Tailscale admin console.
* [ ] Remote client tagged `444` resolves `dns.TESTING.cronos.internal` via `192.168.3.120` and reaches `https://None.TESTING.cronos.internal`.
* [ ] Store reusable auth keys and HuJSON ACL policy backups offline; update `GRC-000` and `[[WS-002_Edge_Services]]`.

---

## 6. Remediation Playbooks

* **Scenario A — Primary Gateway Outage (`vm-net` Offline):**
  1. Verify `secondary gateway` (`N/A`) assumes active subnet routing automatically within 15–30 seconds.
  2. Restore `vm-net` (`192.168.3.120`) via Proxmox/console, confirm `tailscaled` rejoins the tailnet, and verify via **Section 5**.

* **Scenario B — Route Advertisement Dropped or Expired:**
  1. Re-apply subnet flags on the affected node: `sudo tailscale up --advertise-routes=192.168.1.0/24,192.168.2.0/24,192.168.3.0/24,192.168.4.0/24,192.168.5.0/24,192.168.6.0/24 --advertise-tags=444 --accept-dns=false`.
  2. Confirm key expiry is disabled for `444` devices in the Tailscale admin console.

* **Scenario C — Split-DNS Resolution Failure on Remote Clients:**
  1. Verify `192.168.3.120` allows UDP/TCP `:53` from `tailscale0` or CGNAT (`100.64.0.0/10`) in UFW (`[[RUN-003_pihole]]`).
  2. Confirm `TESTING.cronos.internal` is mapped to `192.168.3.120` under Tailscale **DNS -> Nameservers**.

---

## 7. Change Log

* **2026-12-22 (`1.0.0`):** Initial Tailscale ZTNA edge gateway runbook drafted post-`WS-002` baseline.
