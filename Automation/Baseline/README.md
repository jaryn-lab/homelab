# System & GRC Baseline Audit (`baseline.sh`)

A read-only, capability-based system audit script that captures point-in-time host and guest configurations in Markdown and detects configuration drift against previous snapshots.

> **Operational Runbook:** For deployment steps, permission hardening, backup policies, and drift remediation, see [`GRC/04_Operations/Baseline/RUN-007_Baseline_Capture.md`](../../GRC/04_Operations/Baseline/RUN-007_Baseline_Capture.md).

## Directory Contents

- `baseline.sh` — Audit script deployed to `/usr/local/sbin/baseline.sh` (`root:root`, mode `750`).
- `base-vm-test-2027-01-01-init.md.example` — Sanitized sample output from an Ubuntu VM guest.
- `base-lxc-test-2027-01-01-init.md.example` — Sanitized sample output from an LXC guest *(planned)*.

## What It Captures

1. **OS & Hardware:** Kernel version, pending reboot status, OS release, and CPU topology.
2. **Memory & Storage:** RAM/swap usage, filesystem mounts, block devices (`lsblk`), and ZFS pool health.
3. **Hypervisor & Backup Platform:** Proxmox VE (`qm`/`pct` lists) and Proxmox Backup Server datastores (when present).
4. **Network & ZTNA Overlay:** Interfaces, default routes, Tailscale mesh status, and listening TCP/UDP sockets (`ss`).
5. **Security & GRC Posture:** Active firewall rules (`pve-firewall`, `ufw`, `firewalld`, `nftables`/`iptables`), effective `sshd -T` settings, privileged groups, custom Root CAs, and telemetry/backup agents (`wazuh-agent`, `fail2ban`, `restic`, `rclone`).
6. **Services & Timers:** Running `systemd` units and active scheduled timers.
7. **Container Runtimes:** Docker or Podman containers and networks.
8. **Identity & Access Control:** Human/root local accounts, password lock status, SSH `authorized_keys` counts, and Proxmox VE (`pveum`) users/ACLs.

## Quick Usage

```bash
# Capture a named milestone snapshot
sudo baseline.sh init

# Run a routine drift audit (automatically diffs against the latest snapshot)
sudo baseline.sh
```

*All generated reports are saved to `/var/log/baseline/base-<hostname>-YYYY-MM-DD[-<tag>].md` with mode `600` and are excluded from Git version control.*
