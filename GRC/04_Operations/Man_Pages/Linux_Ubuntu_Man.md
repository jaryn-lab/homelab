---
doc_id: MAN-001
title: "Understand Linux / Ubuntu"
category: reference
status: Approved
version: 1.0.0
created: 2026-11-24
last_reviewed: 2026-11-24
tags: [manual, node-1, node-2, node-3, node-4, node-5, ztna]
---

# Understand Linux / Ubuntu

This is NOT a complete breakdown of linux or its capabilities. May this serve as a general consolidated documentation of how its contents are laid out and where to go to customize your system.

## Filesystem Hierarchy Standard (FHS)

Unlike windows, everything is represented as a file in a folder to include the kernel, OS, binaries, storage devices.


```
/ (Root - top layer)
│
├── ── ── CORE SYSTEM & MERGED SYMLINKS ── ──
├── bin  ──> usr/bin         (Symlink: Essential user commands)
├── sbin ──> usr/sbin        (Symlink: Essential admin/root commands)
├── lib  ──> usr/lib         (Symlink: Shared libraries & kernel modules)
├── lib64 ──> usr/lib64      (Symlink: 64-bit dynamic linker/libraries)
├── lib32 ──> usr/lib32      (Symlink: 32-bit compatibility libraries)
├── libx32 ──> usr/libx32    (Symlink: x32 ABI libraries)
│
├── usr/                     (The actual home for OS programs & libraries)
│   ├── bin/                 (All standard executables: ls, curl, python3, apt)
│   ├── sbin/                (System binaries: reboot, ufw, fdisk)
│   ├── lib/                 (Where all those /lib symlinks actually point)
│   ├── local/               (Software you compile manually from source)
│   └── share/               (Architecture-independent data: docs, icons, timezones)
│
├── ── ── CONFIGURATION & BOOT ── ──
├── boot/                    (Linux kernel, initrd image, GRUB bootloader)
│   └── efi/                 (Your NVMe's EFI boot partition: /dev/nvme0n1p1)
├── etc/                     (System-wide text configuration files)
│
├── ── ── LIVE DATA & STORAGE ── ──
├── var/                     (Variable files that grow/change over time)
│   ├── log/                 (System, kernel, and auth logs)
│   ├── lib/                 (App state data, databases, apt package lists)
│   └── cache/               (Cached downloads, like .deb files from apt)
├── tmp/                     (Temporary scratch files; cleared on reboot)
├── snap/                    (Ubuntu's containerized Snap packages, e.g., core22)
│
├── ── ── VIRTUAL & RAM-ONLY FILESYSTEMS (0 bytes on NVMe) ── ──
├── dev/                     (Hardware device nodes: nvme0n1, tty, usb)
├── proc/                    (Virtual kernel/process info in 16GB RAM)
├── sys/                     (Virtual hardware/driver controls in 16GB RAM)
├── run/                     (Runtime PID files & sockets in 16GB RAM)
│
└── ── ── USER SPACE & MOUNT POINTS ── ──
    ├── home/                (Personal folders for regular users, e.g., /home/you)
    ├── root/                (Home folder strictly for the root superuser)
    ├── opt/                 (Empty: Third-party self-contained software)
    ├── srv/                 (Empty: Data served by the system, like web/FTP files)
    ├── mnt/                 (Empty: Manual mount point for extra drives)
    └── media/               (Empty: Auto-mount point for removable USB drives)
```

## The 4-Folder Rule: App Installation

> All those directories seem daunting. When you install an app, its contents are automatically split across these predictable folders:

`/usr/bin/`: The actual executable program
* Holds the compiled binary or script that runs when you type the app's name into the terminal

`/etc/{appName}/`: Text files (`config`) that control how the app behaves
* Stores human-readable configuration files (like `.conf`, `.yaml`, or `.json`) where you customize ports, permissions, and app behavior. (Tip: Always back up a config file before editing it).

`/var/log/{appName}/`: App record book / history
* The app log files can provide details to why the app crashed, who accessed the app, or changes made. Very useful for identifying malicious activity.

`/var/lib/{appName}/`: App details / info 
* Depending on the app, it may have state data (i.e., databases, storage, other files) for it to run properly. They all are placed and referenced here while the app is running.

> Note: Run `whereis {appName}` in terminal to reveal its exact folder paths

## Server Administration

`/home/{username}/`: Personal files and scripts, Git Clones
* If this were Windows, your `/Documents/`, `/Pictures/`, or `/Desktop/` are located here. You own this area and can do/run any file you create or add here.

`/opt/docker/` or `/srv/`: Docker Compose stacks & configs 
* Create different containers and have them isolated from personal files or OS 

`/mnt/media/` or `/mnt/backup/`: External Drives or Bulk Media 
* If there are multiple hard drives or an external USB drive, they will be here 

## Default System Harden

1. **System Updates & Auto-Patching:** Ensure your system is running the latest packages and automatically installs daily security patches.
   * Update manually right now:
     `sudo apt update && sudo apt upgrade -y`
   * Enable automatic security updates (if you want to test the update via sandbox, don't enable this):
     `sudo apt install unattended-upgrades -y`
     `sudo dpkg-reconfigure --priority=low unattended-upgrades` *(Select "Yes")*

2. **SSH Hardening (`/etc/ssh/sshd_config`):** Lock down remote access by disabling root login and requiring SSH keys instead of passwords. *(Tip: Generate an SSH key on your main PC with `ssh-keygen` and copy it over using `ssh-copy-id {user}@{server-ip}` BEFORE disabling passwords).*
   * Open the SSH config file:
     `sudo nano /etc/ssh/sshd_config`
   * Find and update these lines:
     `PermitRootLogin no` *(Disables direct root SSH login)*
     `PasswordAuthentication no` *(Disables password login; forces SSH key use)*
     `MaxAuthTries 3` *(Disconnects after 3 failed login attempts)*
   * Reload SSH to apply changes *(test in a second terminal before closing your current session!)*:
     `sudo systemctl reload ssh`

3. **Firewall (`ufw`):** Block all incoming connections by default and only open ports explicitly as services need them.
   * Set default policies:
     `sudo ufw default deny incoming`
     `sudo ufw default allow outgoing`
   * Whitelist SSH *before* enabling so you don't lock yourself out:
     `sudo ufw allow OpenSSH`
   * Turn on the firewall and verify rules:
     `sudo ufw enable`
     `sudo ufw status verbose`
   * *(Note for later: Docker bypasses `ufw` by default. Bind internal containers to `127.0.0.1:PORT:PORT` unless you want them exposed to the network).*

4. **Intrusion Prevention (`fail2ban`):** Automatically ban IP addresses that repeatedly fail SSH login attempts (monitors `/var/log/auth.log`).
   * Install and start the service:
     `sudo apt install fail2ban -y`
     `sudo systemctl enable --now fail2ban`

5. **System Audit & Time Sync:** Verify no unexpected services are listening on the network and ensure log timestamps are accurate.
   * Check all active listening ports (`TCP`/`UDP`):
     `sudo ss -tulpn`
   * Set your local timezone (keeps `/var/log/` timestamps accurate):
     `sudo timedatectl set-timezone America/New_York`

## Hardening Validation & System Baseline

Run these checks after hardening (and before installing apps) to confirm your security rules are active in memory and capture a clean snapshot of your server.

### 1. Validate Hardening Rules
* **Verify Firewall State (`ufw`):**
  `sudo ufw status verbose`
  * *Expected:* `Status: active`, `Default: deny (incoming), allow (outgoing)`, and only `22/tcp (OpenSSH)` listed under `ALLOW IN`.
* **Verify Active SSH Daemon Settings (Live Memory):**
  `sudo sshd -T | grep -E "permitrootlogin|passwordauthentication|maxauthtries"`
  * *Expected:* `permitrootlogin no`, `passwordauthentication no`, `maxauthtries 3`. *(Reads what `sshd` actually loaded, catching any syntax typos or overriding drop-in files in `/etc/ssh/sshd_config.d/`).*
* **Test SSH Lockout (From your main PC):**
  `ssh -o PubkeyAuthentication=no {user}@{server-ip}`
  * *Expected:* Immediate `Permission denied (publickey)`—proving password logins are completely dead.
* **Verify `fail2ban` Jail Status:**
  `sudo fail2ban-client status sshd`
  * *Expected:* Service is active and actively monitoring `/var/log/auth.log` (or `systemd` journal).
* **Verify Auto-Updates (`unattended-upgrades`):**
  `sudo unattended-upgrades --dry-run --debug | tail -n 10`
  * *Expected:* Completes cleanly without errors and confirms security origins are enabled.

### 2. Capture Your Clean Baseline (Before Installing Apps)
Save the output of these commands so you know what "normal" looks like on a healthy, idle system:
* **Listening Network Ports:**
  `sudo ss -tulpn`
  * *Baseline:* Only `sshd` (port 22) and `systemd-resolved` (`127.0.0.53:53`) should be listening. Any new port here later means a new service is exposed.
* **Running System Services:**
  `systemctl list-units --type=service --state=running`
  * *Baseline:* Gives you a clean list of default background daemons (~25–35 services).
* **Disk & Partition Layout (1TB NVMe):**
  `df -h && lsblk`
  * *Baseline:* Confirms `/dev/nvme0n1p2` is mounted on `/` using ~4–6GB, leaving ~925GB free.
* **Idle RAM & CPU Load (16GB DDR4 / N100):**
  `free -h && uptime`
  * *Baseline:* Idle RAM usage should sit around ~300MB–500MB, with load averages near `0.00`.

## Essential Linux Server Cheat Sheet (Top 20)

### 1. Navigation & Finding Things
1. `pwd` — **Print Working Directory:** Shows the exact folder path you are currently standing in.
2. `ls -lah` — **List Files:** Lists all files (`-a` includes hidden `.dot` files) in a detailed list (`-l`) with human-readable sizes (`-h`).
3. `cd /path/to/dir` — **Change Directory:** Move into a folder (`cd ~` jumps home; `cd ..` goes up one level; `cd -` jumps back to your previous folder).
4. `find /etc -name "*ssh*"` — **Find Files:** Searches inside `/etc` for any file or folder with `ssh` in its name.
5. `which {app}` / `whereis {app}` — **Locate Binaries:** Shows where a program's executable, config, and manual pages live.

### 2. Reading & Editing Files
6. `cat {file}` — **Concatenate/Print:** Dumps the entire contents of a short text file straight to your terminal screen.
7. `less {file}` — **Scrollable Reader:** Opens long files/logs safely without flooding your screen (use Arrow keys to scroll, `/word` to search, `q` to quit).
8. `tail -f /var/log/syslog` — **Follow Live Logs:** Shows the last 10 lines of a log file and updates live in real time as new events happen (`Ctrl + C` to exit).
9. `grep -rn "PermitRootLogin" /etc/ssh/` — **Search Inside Text:** Recursively (`-r`) searches every file in a folder for a specific word and shows the line number (`-n`).
10. `nano {file}` — **Terminal Text Editor:** Simple editor for config files (`Ctrl + O` then `Enter` to save; `Ctrl + X` to exit).

### 3. Managing Files & Permissions
11. `cp -r {source} {dest}` — **Copy:** Copies files or entire folders (`-r` recursive). Great for backing up configs (`sudo cp file.conf file.conf.bak`).
12. `mv {old} {new}` — **Move or Rename:** Moves a file to another folder or renames it in place.
13. `mkdir -p /opt/docker/plex` — **Make Directory:** Creates new folders (`-p` automatically creates any missing parent folders along the way).
14. `rm -i {file}` — **Remove (Delete):** Deletes a file (`-i` asks for confirmation). *Caution: `rm -rf` force-deletes folders permanently with no Recycle Bin.*
15. `chown -R {user}:{user} /opt/docker` — **Change Ownership:** Gives your user ownership of a folder so you don't need `sudo` to edit files inside it.

### 4. System Health, Services & Networking
16. `sudo systemctl status {service}` — **Check Service State:** Shows if a background app (like `ssh`, `ufw`, or `docker`) is active, running, or throwing errors. *(Swap `status` for `start`, `stop`, or `restart`).*
17. `htop` *(or `top`)* — **Live Resource Monitor:** Interactive dashboard showing live CPU usage across your 4 N100 cores, 16GB RAM usage, and running processes (`q` to quit).
18. `df -h` — **Disk Free:** Shows total, used, and available space on your 1TB NVMe and any mounted drives.
19. `du -sh *` — **Disk Usage:** Shows the total size (`-s`) of every folder inside your current directory—essential for finding what is eating up storage.
20. `ip a` — **IP Address:** Shows your network interfaces and your mini PC's local IP address.

---

### Getting Help on Any Command
You don't need to memorize flags—Linux has built-in manuals for every command:
* **`man {command}`** *(e.g., `man ufw`)* — Opens the full offline **Man**ual page right in your terminal (`q` to quit).
* **`{command} --help`** *(e.g., `ls --help`)* — Prints a quick, single-screen summary of all flags and options.
* **Online Reference:** [Explain Shell](https://explainshell.com "explainshell.com command line argument matcher"), [Ubuntu Server Documentation](https://ubuntu.com "Ubuntu Server official documentation"), and [Linux Man Pages (die.net)](https://die.net "Linux man pages online") *(great for searching flags in a browser)*, or install **`tldr`** (`sudo apt install tldr`) for short, practical examples right in your terminal (e.g., `tldr tar`).
