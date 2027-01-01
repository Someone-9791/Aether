<div align="center">

<img src="assets/aether_icon.png" alt="Aether Logo" width="104" height="104" />

# Aether

### Optimize. Maintain. Secure.

**Aether** is an all-in-one, lightweight Windows desktop suite for real-time hardware monitoring, safe system tweaking, performance maintenance, software management, and on-demand malware scanning — designed with a clean, modern dark interface.

[![Latest Release](https://img.shields.io/badge/release-v2.0.0--rc.1-4ade80?style=flat-square)](https://github.com/Someone-9791/Aether/releases/tag/v2.0.0-rc.1)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011%20(x64)-38bdf8?style=flat-square)](https://github.com/Someone-9791/Aether/releases/latest)
[![Runtime](https://img.shields.io/badge/dependencies-Standalone%20%C2%B7%20No%20WebView-a78bfa?style=flat-square)](#why-aether)
[![License](https://img.shields.io/badge/license-Proprietary-64748b?style=flat-square)](LICENSE)

[**⬇ Download Aether Installer (v2.0.0-rc.1)**](https://github.com/Someone-9791/Aether/releases/download/v2.0.0-rc.1/AetherSetup-2.0.0-rc.1.exe) · [Release Notes](https://github.com/Someone-9791/Aether/releases/tag/v2.0.0-rc.1) · [FAQ](#faq) · [License & Terms](LICENSE)

</div>

---

## Why Aether?

Most Windows utility suites bundle heavy browser runtimes, run permanently as Administrator, display guessed sensor readings, or wrap slow scripts behind a UI. Aether takes a different approach:

- **Fast & Lightweight** — Built as a native Windows desktop application with zero Electron, WebView2, Chromium, or Python runtime required.
- **Honest Real-Time Telemetry** — Reads live hardware metrics directly from your PC. Unsupported sensors are clearly shown as *Unavailable* instead of fabricated numbers.
- **Least-Privilege Security** — Runs as a standard user by default and asks for UAC elevation only when you trigger a privileged action.
- **Safe & Reversible Changes** — Tweaks inspect your real Windows configuration, recognize changes made outside Aether, and support safe rollback plus System Restore Point creation.
- **All-in-One Utility** — Replaces half a dozen disconnected tools for monitoring, cleanup, startup control, WinGet apps, network diagnostics, and on-demand antivirus scanning.

---

## What's Included

### Overview & Monitoring
| Module | What It Does |
|---|---|
| **Dashboard** | Clean 3-tier overview with live greeting, smooth CPU/GPU/RAM curves, Storage & Overall Health radial gauges, dual-line Network activity, Quick Actions, Recent Activity, Tweak Status, and Security Status. |
| **Hardware Monitoring** | Detailed real-time view of CPU (utilization, cores/threads, frequency, temperature where supported), GPU (NVIDIA/AMD/Intel detection, VRAM, utilization, temp, clock), RAM/commit usage, storage drives, and network adapters with a dual-line **System Performance** chart. |
| **Health & Alerts** | Calculates a live system health score (`0–100`), triggers threshold alerts for elevated CPU/RAM/disk usage, and surfaces rising-memory and low-disk-space predictions. |

### Optimization, Tweaks & Maintenance
| Module | What It Does |
|---|---|
| **Tweaks** | Manage **28+ curated Windows 10 & 11 tweaks** (including Copilot, Recall AI snapshots, Taskbar End Task, Start menu recommendations, lock screen tips, privacy, UI, gaming, and performance). Supports 5-state live detection (*Applied*, *Not Applied*, *Partially Applied*, *Unsupported*, *Unknown*), category filtering, search, rollback, and automatic cancellable updates from community tweak definitions. |
| **Optimize & Repair** | Real RAM trimming with before/after measurement, DNS cache flush, live memory pressure report, **Power Plan Switcher**, **System Restore Point** creation, and **DISM / SFC** Windows integrity tools. |
| **Cleanup** | Scans and removes disposable temporary files, Windows logs, caches, recent documents, Run MRU history, and Recycle Bin contents across 9 safe categories with exact reclaimable size calculation and confirmation prompts. |
| **Task Scheduler** | Schedule recurring maintenance tasks (Daily, Weekly, Monthly) with persistent storage, instant *Run Now*, pause/resume, and automatic background execution while Aether runs. |

### System Management
| Module | What It Does |
|---|---|
| **Apps & WinGet** | Lists installed machine and per-user applications with safe uninstall launching, plus integrated **WinGet** search, install, and upgrade-all. |
| **Network Tools** | Live IPv4 TCP connection table, ping latency test, DNS flush, Windows Firewall status & quick launcher, nearby Wi-Fi network scanner, and one-click network diagnostics. |
| **Startup Manager** | Discovers startup items across registry Run/RunOnce keys and Startup folders with reversible enable/disable (no silent deletion). |
| **Process Manager** | Live process list with memory usage, per-process CPU %, all 5 Windows priority classes (*Idle* to *High*), search, and protected-process safety guards. |
| **Service Manager** | Fast Windows service browser with descriptions, state filters, Start/Stop controls, startup-type switching (*Auto*, *Manual*, *Disabled*), and critical-service guards. |

### Security, Diagnostics & Preferences
| Module | What It Does |
|---|---|
| **Antivirus (ClamAV)** | Pre-bundled **ClamAV 1.5.5** with virus definitions (`3.6M+` signatures) for **Quick**, **Full System**, and **Custom** on-demand scans, definition updates, and scan cancellation — all inside the GUI. |
| **Quarantine** | Securely isolates detected threats with SHA-256 integrity verification, conflict-safe restoration (never silently overwrites), and explicit confirmation before permanent deletion. |
| **Reports & Logs** | Generates live diagnostic system reports (exportable as `.txt`) and includes a built-in viewer for Aether's operational log files. |
| **Settings & System Tray** | Centralized persistent settings for monitoring intervals, notifications, startup repo updates, **Start with Windows**, **Start Minimized to System Tray**, **Keep Running in Tray on Close**, and on-demand UAC elevation. Includes a **Quick Search** bar in the header and a **System Tray** menu (*Open Aether*, *Quick Antivirus Scan*, *Open Cleanup*, *Exit Aether*). |

---

## System Requirements

- **OS:** Windows 10 or Windows 11 (64-bit / x64)
- **Privileges:** Standard user supported (Administrator elevation requested only when using privileged features such as HKLM tweaks, services, System Restore Points, or DISM/SFC)
- **Internet:** Optional (only required for updating tweak definitions, ClamAV virus signatures, or using WinGet)
- **Additional Runtimes:** None required — ClamAV and all UI assets are bundled inside the installer.

---

## Download & Installation

1. Download **[AetherSetup-2.0.0-rc.1.exe](https://github.com/Someone-9791/Aether/releases/download/v2.0.0-rc.1/AetherSetup-2.0.0-rc.1.exe)** (`~129 MB`, includes Aether + ClamAV 1.5.5 + virus definitions).
2. Run the installer and follow the setup wizard.
3. Launch **Aether** from your Start Menu or Desktop shortcut.

> **Uninstall note:** Removing Aether preserves your personal configuration (`%APPDATA%\Aether`) and any quarantined files (`%LOCALAPPDATA%\Aether\quarantine`) so your data is never lost accidentally.

---

## FAQ

**Does Aether provide real-time antivirus protection?**  
No. Aether integrates **ClamAV 1.5.5** strictly for **on-demand scanning** (Quick, Full System, and Custom scans) plus quarantine management. It complements — rather than replaces — Windows Defender or your primary real-time antivirus.

**Does Aether require running as Administrator?**  
No. Aether runs normally as a standard user. You can click **Elevate** in the header whenever you want to use features that genuinely require Administrator access.

**Why does a temperature or GPU metric show "Unavailable"?**  
Aether only displays readings exposed by real hardware and Windows interfaces. If a device or driver doesn't expose a sensor, Aether reports *Unavailable* instead of guessing.

**Is this repository open source?**  
No. This repository is used solely to distribute the official compiled Aether installer.

---

## License & Intellectual Property

**Copyright © 2026–2027 Someone-9791. All Rights Reserved.**

Aether is proprietary, closed-source software. You are welcome to download and use the official installer for personal, non-commercial use. Copying, redistributing, modifying, reverse-engineering, decompiling, scraping, plagiarizing, or incorporating any part of Aether into another project without prior written permission is strictly prohibited. Full terms and anti-plagiarism warnings are in [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md).

**Third-Party Components:** Aether bundles unmodified **ClamAV 1.5.5** (licensed separately under GPLv2, notices installed under `clamav\COPYING\`, upstream source: [Cisco-Talos/clamav](https://github.com/Cisco-Talos/clamav)) and uses the **Montserrat** typeface (SIL Open Font License 1.1). These licenses apply strictly to those components and do not extend to Aether itself.
