<div align="center">

<img src="assets/aether_icon.png" alt="Aether Logo" width="96" height="96" />

# Aether

**Optimize. Maintain. Secure.**

A fast, lightweight, native Windows system monitoring, optimization, maintenance, and on-demand antivirus desktop suite.

[![Release](https://img.shields.io/badge/release-v2.0.0--rc.1-4ade80?style=flat-square)](https://github.com/Someone-9791/Aether/releases/tag/v2.0.0-rc.1)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011%20(x64)-38bdf8?style=flat-square)](https://github.com/Someone-9791/Aether/releases/latest)
[![License](https://img.shields.io/badge/license-Proprietary%20%C2%B7%20All%20Rights%20Reserved-f87171?style=flat-square)](LICENSE)

[**⬇ Download Installer (v2.0.0-rc.1)**](https://github.com/Someone-9791/Aether/releases/download/v2.0.0-rc.1/AetherSetup-2.0.0-rc.1.exe) · [Release Notes](https://github.com/Someone-9791/Aether/releases/tag/v2.0.0-rc.1) · [Legal Notice](NOTICE.md) · [License](LICENSE)

</div>

---

> [!CAUTION]
> **PROPRIETARY, CLOSED-SOURCE SOFTWARE — ALL RIGHTS RESERVED**  
> **Copyright © 2026–2027 Someone-9791.**  
> This repository is for **official installer distribution only**. The source code of Aether is strictly private and is **not** published here.  
> Copying, cloning, redistributing, reverse-engineering, decompiling, scraping, plagiarizing, or incorporating any portion of Aether (binary, UI design, logo, assets, or documentation) into any other project without prior written permission is strictly prohibited and may result in **DMCA takedown notices and legal action**.  
> See [LICENSE](LICENSE) and [NOTICE.md](NOTICE.md) for full terms.

---

## Download & Install

1. Download the official Windows installer from **[GitHub Releases](https://github.com/Someone-9791/Aether/releases/download/v2.0.0-rc.1/AetherSetup-2.0.0-rc.1.exe)**.
2. Run `AetherSetup-2.0.0-rc.1.exe` on **Windows 10 or 11 (64-bit)**.
3. Launch **Aether** from your Start Menu or Desktop shortcut.

No Python, browser runtime, WebView2, or separate antivirus installation is required. Uninstalling Aether preserves your personal settings (`%APPDATA%\Aether`) and quarantined items (`%LOCALAPPDATA%\Aether\quarantine`).

---

## Features

- **Real-Time Hardware Monitoring:** Live CPU, GPU, RAM, Storage, Network, motherboard, BIOS, and temperature metrics (where supported by hardware sensors) with smooth graphs and radial gauges.
- **Windows Tweaks & Safe Sync:** Curated Windows 10/11 tweaks (including Copilot, Recall, Taskbar End Task, Start recommendations, and privacy options) with live state detection and rollback support.
- **Optimize & Repair:** RAM trimming, DNS cache flush, Power Plan switcher, System Restore Point creation, and DISM / SFC integrity tools.
- **Safe Cleanup:** Removes disposable temporary files, logs, caches, and Recycle Bin contents with exact size reporting and confirmation prompts.
- **System Management:** Reversible Startup Manager, Process Manager, Service Manager, Installed Apps & WinGet integration, Network Tools, Task Scheduler, Health & Alerts, and Diagnostic Reports.
- **On-Demand Antivirus & Quarantine:** Bundled **ClamAV 1.5.5** with virus definitions (`3.6M+` signatures) for Quick, Full, and Custom scans plus SHA-256 verified quarantine. *(On-demand scanning only — not real-time background protection.)*
- **System Tray & Least Privilege:** Runs as a standard user by default with on-demand UAC elevation, system tray menu, Start with Windows, Start Minimized, and Close-to-Tray options.

---

## Third-Party Notices

Aether bundles independent third-party software under separate open-source licenses:
- **ClamAV 1.5.5** — Licensed under **GPLv2** (full notices installed under `{app}\clamav\COPYING\`). Official source: https://github.com/Cisco-Talos/clamav
- **Montserrat** — Licensed under the **SIL Open Font License 1.1**.

These third-party licenses apply strictly to those components and do **not** grant any rights to Aether itself.
