#!/usr/bin/env bash
# ==============================================================================
# System & GRC Baseline Audit Script (RUN-007)
# Usage: sudo baseline.sh [optional-tag]
# Example: sudo baseline.sh init  -> /var/log/baseline/base-node01-2026-12-31-init.md
#          sudo baseline.sh       -> /var/log/baseline/base-node01-2026-12-31.md
# ==============================================================================

set -euo pipefail

# 1. Privilege Gate
if [[ "${EUID}" -ne 0 ]]; then
  echo "Error: This script must be run with sudo or as root." >&2
  exit 1
fi

# 2. Metadata & Output Setup
OUT_DIR="/var/log/baseline"
mkdir -p "${OUT_DIR}"
chmod 750 "${OUT_DIR}"

HOSTNAME_STR=$(hostname -s)
DATE_STR=$(date +%F)
TIMESTAMP_STR=$(date -u +"%Y-%m-%dT%H:%M:%SZ")

# Sanitize optional tag (allow alphanumeric, hyphens, underscores only)
RAW_TAG="${1:-}"
CLEAN_TAG=$(echo "${RAW_TAG}" | tr -cd '[:alnum:]-_')

if [[ -n "${CLEAN_TAG}" ]]; then
  OUT_FILE="${OUT_DIR}/base-${HOSTNAME_STR}-${DATE_STR}-${CLEAN_TAG}.md"
else
  OUT_FILE="${OUT_DIR}/base-${HOSTNAME_STR}-${DATE_STR}.md"
fi

# Find the most recent previous baseline (excluding the target file if overwriting)
PREV_FILE=$(find "${OUT_DIR}" -maxdepth 1 -type f -name "base-${HOSTNAME_STR}-*.md" ! -path "${OUT_FILE}" -printf "%T@ %p\n" 2>/dev/null | sort -n | tail -n 1 | cut -d' ' -f2- || true)

VIRT_TYPE=$(systemd-detect-virt 2>/dev/null || true)

echo "Gathering system baseline for ${HOSTNAME_STR} (Context: ${VIRT_TYPE})..."

# 3. Generate Markdown Report
{
  echo "# System Baseline: ${HOSTNAME_STR}"
  echo "- **Generated (UTC):** ${TIMESTAMP_STR}"
  echo "- **Milestone Tag:** ${CLEAN_TAG:-routine-audit}"
  echo "- **Virtualization Context:** ${VIRT_TYPE}"
  echo ""

  # ----------------------------------------------------------------------------
  # LAYER 1: OS, Hardware & Storage
  # ----------------------------------------------------------------------------
  echo "## 1. OS & Hardware"
  echo '```text'
  uname -a
  echo -n "Reboot Status: "
  [[ -f /var/run/reboot-required ]] && echo "REBOOT REQUIRED" || echo "OK"
  echo "---"
  echo ""
  grep -E '^(PRETTY_NAME|VERSION_ID)=' /etc/os-release || true
  if [[ "${VIRT_TYPE}" != "lxc" ]]; then
    echo "---"
    echo ""
    lscpu | grep -E 'Model name|Socket|Thread|Core|CPU\(s\):' || true
  fi
  echo '```'
  echo ""

  echo "## 2. Memory, Storage & Filesystems"
  echo '```text'
  free -h
  echo "---"
  echo ""
  df -h -x tmpfs -x devtmpfs -x squashfs -x overlay
  if [[ "${VIRT_TYPE}" != "lxc" ]] && command -v lsblk &>/dev/null; then
    echo "---"
    echo ""
    lsblk -o NAME,SIZE,TYPE,MOUNTPOINT,FSTYPE
  fi
  if command -v zpool &>/dev/null; then
    echo "--- ZFS Pools ---"
    zpool status -x || true
    zpool list || true
  fi
  echo '```'
  echo ""

  # ----------------------------------------------------------------------------
  # LAYER 2: Hypervisor & Backup Appliance Capabilities
  # ----------------------------------------------------------------------------
  echo "## 3. Proxmox Platform & Workloads"
  if command -v pveversion &>/dev/null || command -v proxmox-backup-manager &>/dev/null; then
    echo '```text'
    if command -v pveversion &>/dev/null; then
      echo "--- Proxmox VE ---"
      pveversion
      echo "--- QEMU VMs ---"
      qm list || true
      echo "--- LXC Containers ---"
      pct list || true
    fi
    if command -v proxmox-backup-manager &>/dev/null; then
      echo "--- Proxmox Backup Server ---"
      proxmox-backup-manager versions || true
      echo "--- PBS Datastores ---"
      proxmox-backup-manager datastore list || true
    fi
    echo '```'
    echo ""
  else
    echo "No hypervisor detected."
    echo ""
  fi

  # ----------------------------------------------------------------------------
  # LAYER 3: Network, Overlay Mesh & Listening Sockets
  # ----------------------------------------------------------------------------
  echo "## 4. Network, ZTNA Overlay & Listening Ports"
  echo '```text'
  ip -brief address
  echo ""
  echo "--- Default Routes ---"
  ip route show default
  echo ""
  echo "--- Tailscale ZTNA Mesh ---"
  if command -v tailscale &>/dev/null; then
    tailscale status || echo "Tailscale installed but not connected/running"
  else
    echo "Tailscale not installed"
  fi
  echo ""
  echo "--- Listening TCP/UDP Sockets ---"
  ss -lntup | sort
  echo '```'
  echo ""

  # ----------------------------------------------------------------------------
  # LAYER 4: Security & GRC Posture
  # ----------------------------------------------------------------------------
  echo "## 5. Security & GRC Posture"
  echo '```text'
  echo "--- Host & Container Firewall Layers ---"
  FW_DETECTED=false

  if command -v pve-firewall &>/dev/null; then
    echo "[Proxmox VE Firewall]"
    pve-firewall status || true
    FW_DETECTED=true
    echo ""
  fi

  if command -v ufw &>/dev/null; then
    echo "[UFW Status]"
    ufw status verbose || true
    FW_DETECTED=true
    echo ""
  fi

  if command -v firewall-cmd &>/dev/null; then
    echo "[Firewalld Status]"
    firewall-cmd --list-all || true
    FW_DETECTED=true
    echo ""
  fi

  if command -v docker &>/dev/null && command -v iptables &>/dev/null; then
    echo "[Docker Netfilter / DOCKER-USER Chain]"
    iptables -L DOCKER-USER -n -v 2>/dev/null || echo "DOCKER-USER chain not present"
    echo ""
    echo "[Docker Published Port NAT Rules]"
    iptables -t nat -L DOCKER -n 2>/dev/null || echo "Docker NAT chain not present"
    FW_DETECTED=true
    echo ""
  fi

  if [[ "${FW_DETECTED}" == "false" ]]; then
    if command -v nft &>/dev/null; then
      echo "[Raw nftables Ruleset]"
      nft list ruleset | head -n 50
    elif command -v iptables &>/dev/null; then
      echo "[Raw iptables Ruleset]"
      iptables -L -n -v
    else
      echo "No firewall manager or netfilter tool detected"
    fi
  fi
  echo ""

  echo "--- Effective SSH Hardening ---"
  if command -v sshd &>/dev/null; then
    sshd -T 2>/dev/null | grep -E '^(port|permitrootlogin|passwordauthentication|pubkeyauthentication|maxauthtries|addressfamily) ' | sort || echo "sshd -T unavailable"
  else
    echo "SSH server not installed"
  fi
  echo ""

  echo "--- Privileged Groups (Least Privilege) ---"
  getent group sudo wheel adm docker 2>/dev/null || true
  echo ""
  echo "--- Internal PKI Custom Root CAs ---"
  if [[ -d /usr/local/share/ca-certificates ]] && [[ -n "$(ls -A /usr/local/share/ca-certificates 2>/dev/null)" ]]; then
    ls -1 /usr/local/share/ca-certificates/
  else
    echo "No custom Root CAs installed in /usr/local/share/ca-certificates/"
  fi
  echo""

  echo "--- Security Telemetry & Backup Agents ---"
  SEC_AGE=false
  for svc in wazuh-agent fail2ban auditd proxmox-backup-proxy tailscaled; do
    if systemctl list-unit-files "${svc}.service" &>/dev/null; then
      STATE=$(systemctl is-active "${svc}.service" 2>/dev/null || true)
      echo "${svc}: ${STATE}"
      SEC_AGE=true
    fi
  done
  echo ""
  for bin in restic rclone proxmox-backup-client; do
    if command -v "${bin}" &>/dev/null; then
      echo "${bin}: installed ($(command -v "${bin}"))"
      SEC_AGE=true
    fi
  done
  if [[ "${SEC_AGE}" == "false" ]]; then
    echo "No security telemetry or backup agents detected"
  fi
  echo '```'
  echo ""

  # ----------------------------------------------------------------------------
  # LAYER 5: Services, Timers & Container Runtimes
  # ----------------------------------------------------------------------------
  echo "## 6. Running Systemd Services & Timers"
  echo '```text'
  echo "--- Running Services ---"
  systemctl --type=service --state=running --no-pager --no-legend | awk '{print $1}' | sort
  echo ""
  echo "--- Active Timers ---"
  systemctl list-timers --all --no-pager --no-legend | awk '{print $NF}' | sort
  echo '```'
  echo ""

  echo "## 7. Container Runtimes (Docker / Podman)"
  echo '```text'
  if command -v docker &>/dev/null; then
    echo "--- Docker Containers ---"
    docker ps -a --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
    echo ""
    echo "--- Docker Networks ---"
    docker network ls --format "table {{.Name}}\t{{.Driver}}\t{{.Scope}}"
  elif command -v podman &>/dev/null; then
    echo "--- Podman Containers ---"
    podman ps -a --format "table {{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}"
  else
    echo "No Docker or Podman runtime detected"
  fi
  echo '```'
  echo ""

  # ----------------------------------------------------------------------------
  # LAYER 6: Identity, Users & Access Control
  # ----------------------------------------------------------------------------
  echo "## 8. Users & Access Control"
  echo '```text'
  echo "--- Local Human & Root OS Accounts (/etc/passwd) ---"
  awk -F: '($3 >= 1000 && $3 != 65534) || $3 == 0 {printf "%-18s UID:%-6s Shell:%s\n", $1, $3, $7}' /etc/passwd
  echo ""
  echo "--- Account Password & Lock Status (/etc/shadow) ---"
  awk -F: '($3 >= 1000 && $3 != 65534) || $3 == 0 {print $1}' /etc/passwd | while read -r usr; do
    passwd -S "${usr}" 2>/dev/null || true
  done
  echo ""
  echo "--- Authorized SSH Keys Present ---"
  awk -F: '($3 >= 1000 && $3 != 65534) || $3 == 0 {print $1 ":" $6}' /etc/passwd | while IFS=: read -r usr homedir; do
    if [[ -f "${homedir}/.ssh/authorized_keys" ]]; then
      KEY_COUNT=$(grep -vcE '^\s*(#|$)' "${homedir}/.ssh/authorized_keys" || true)
      echo "${usr}: ${KEY_COUNT} key(s) in ${homedir}/.ssh/authorized_keys"
    else
      echo "${usr}: none"
    fi
  done
  echo ""
  if command -v pveum &>/dev/null; then
    echo "--- Proxmox Web UI Users & API Tokens (pveum) ---"
    pveum user list 2>/dev/null || true
    pveum user token list 2>/dev/null || true
    echo "--- Proxmox Web UI ACL Permissions ---"
    pveum acl list 2>/dev/null || true
  fi
  echo '```'

} > "${OUT_FILE}"

# 4. Harden Report Permissions (Root Read/Write Only)
chmod 600 "${OUT_FILE}"

echo "Baseline saved (mode 600): ${OUT_FILE}"

# 5. Terminal Diff Summary Against Previous Snapshot
if [[ -n "${PREV_FILE}" && -f "${PREV_FILE}" ]]; then
  echo ""
  echo "=================================================================="
  echo "Diff Summary vs Previous Snapshot: $(basename "${PREV_FILE}")"
  echo "=================================================================="
  diff -u "${PREV_FILE}" "${OUT_FILE}" || true
fi