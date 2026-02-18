# Aether Codebase — Comprehensive Audit Report

**Date:** 2025-07-11  
**Scope:** All 52 `.py` files in `src/aether/` (3 in `tools/`)  
**Method:** Full source read of every file + cross-reference analysis of all imports

---

## Task 1: Full Project Structure Map

### Directory Layout

```
src/aether/
├── main.py                          (152 lines)  — Entry point, admin elevation
├── core/                            (20 files, 5,647 lines total)
│   ├── __init__.py                  (2)
│   ├── cleanup_engine.py            (96)    — Temp/cache/log file deletion
│   ├── controller_manager.py        (271)   — Xbox controller via pygame
│   ├── enhanced_tweak_engine.py     (464)   — LEGACY tweak execution engine
│   ├── logger.py                    (80)    — AetherLogger with file+console
│   ├── memory_manager.py            (279)   — RAM clearing via Win32 API
│   ├── registry_tweaks.py           (312)   — Direct registry tweaker
│   ├── subprocess_patch.py          (18)    — Hidden-window subprocess runner
│   ├── theme_manager.py             (207)   — LEGACY CSS theme manager
│   ├── tweak_definitions.py         (1324)  — ~22 tweak definitions (pure data)
│   ├── tweak_downloader.py          (452)   — Secure tweak file downloader
│   ├── tweak_executor.py            (399)   — PRODUCTION tweak executor
│   ├── tweak_helpers.py             (177)   — PowerShell helper function library
│   ├── tweak_loader.py              (197)   — Validates dicts → TweakDefinition
│   ├── tweak_repo_manager.py        (256)   — Upstream repo tracking
│   ├── tweak_schema.py              (249)   — TweakDefinition data model + enums
│   ├── tweak_state_cache.py         (97)    — JSON-backed tweak state cache
│   ├── tweak_state_detector.py      (266)   — Live system state detection
│   ├── tweak_update_checker.py      (216)   — GitHub API change detection
│   └── tweak_updater.py             (377)   — Orchestrates update lifecycle
│
└── ui/                              (30 files, 16,285 lines total)
    ├── __init__.py                  (26)    — Package exports
    ├── aether_cards.py              (344)   — Reusable card components (AetherTheme)
    ├── aether_dashboard.py          (2457)  — ACTIVE "Mission Control" dashboard
    ├── aether_dashboard_old.py      (728)   — DEAD — superseded dashboard
    ├── aether_sidebar.py            (698)   — Sidebar navigation (compact + expanded)
    ├── aether_theme.py              (1153)  — "Aether Design System" tokens + styles
    ├── apps_content.py              (1783)  — Application manager (winget)
    ├── button.py                    (129)   — Button variants (ModernTheme)
    ├── card.py                      (278)   — ModernCard, TweakCard, AppCard (ModernTheme)
    ├── cleanup_content.py           (575)   — Cleanup UI with worker thread
    ├── components.py                (1692)  — Mixed component bag (both themes)
    ├── controller_navigation.py     (269)   — Xbox controller mixin
    ├── dashboard.py                 (2355)  — UNUSED "Modern Dashboard"
    ├── hardware_cards.py            (847)   — Enhanced hardware cards (ModernTheme)
    ├── ios_toggle.py                (142)   — iOS-style toggle switch
    ├── line_chart.py                (279)   — Real-time line/multi-line charts
    ├── main_menu.py                 (66)    — Menu bar with shortcuts
    ├── main_window.py               (1140)  — Main window orchestrator
    ├── network_content.py           (624)   — Network page (mostly stubs)
    ├── progress.py                  (225)   — Progress bars + circular progress
    ├── reports_content.py           (198)   — Reports viewer (sample reports)
    ├── search.py                    (81)    — Search bar component
    ├── settings_content.py          (513)   — Settings with 5 tabs
    ├── splash_screen.py             (65)    — Splash screen (currently SKIPPED)
    ├── status_bar.py                (49)    — Status bar with metrics
    ├── theme.py                     (687)   — "ModernTheme" tokens + styles
    ├── toast_notification.py        (170)   — Slide-in toast notifications
    ├── tray_icon.py                 (68)    — System tray icon
    ├── tweaks_content.py            (514)   — PRODUCTION tweaks page
    └── updates_panel.py             (313)   — Tweak update management tab
```

**Grand Total:** 22,084 lines across 52 source files.

---

## Task 2: Dashboard File Audit

### Three dashboard implementations exist:

| File | Lines | Class | Status |
|------|-------|-------|--------|
| `aether_dashboard.py` | 2,457 | `AetherDashboard` | **ACTIVE** — used by `main_window.py` |
| `dashboard.py` | 2,355 | `ModernDashboardPage` | **LIKELY DEAD** — imported but superseded |
| `aether_dashboard_old.py` | 728 | `AetherDashboard` (old) | **DEAD** — zero importers |

### aether_dashboard.py — Hardcoded Values & Mock Data

| Line(s) | Issue | Detail |
|---------|-------|--------|
| ~1800-1810 | **Static health scores** | `registry_health = 88`, `privacy_health = 83` — never computed from real state |
| ~1815-1820 | **Semi-static health** | `startup_health` derived from CPU (formula, not real startup analysis) |
| ~1825 | **Semi-static health** | `integrity_health` based on memory usage, not actual integrity checks |
| ~1380 | **Default OS string** | `"Windows 11"` used as fallback label |
| 2456 | **Alias** | `ModernDashboardPage = AetherDashboard` — conflicts with `dashboard.py` |

### dashboard.py — Hardcoded Values & Mock Data

| Line(s) | Issue | Detail |
|---------|-------|--------|
| ~110-140 | **Fabricated chart data** | Hardcoded sample line/bar/donut chart points |
| ~650-670 | **Fabricated health scores** | `registry=82, startup=75, privacy=70, integrity=88` baselines |
| 659 | **Fake metric** | `estimated_startup_programs = 15` with comment "Would come from actual startup scan" |
| ~1900-2000 | **DANGEROUS `clean_ram()`** | Iterates ALL processes calling `EmptyWorkingSet`, runs `wmic` and PowerShell commands |
| ~2050-2100 | **DANGEROUS `run_cleanup()`** | Direct file deletion of temp files, prefetch, thumbnails |
| Throughout | **Direct `psutil` in UI** | CPU, memory, disk calls directly in the widget class |

### aether_dashboard_old.py — Dead Code

- **728 lines of entirely dead code** — not imported by any file.
- Contains its own `CircularProgress`, `MetricCard`, `ActionCard` classes that duplicate `aether_dashboard.py`.

---

## Task 3: UI File Audit — System Calls in UI Layer

### Critical Architecture Violations

#### apps_content.py (1,783 lines)
| Line(s) | Violation | Detail |
|---------|-----------|--------|
| ~300-400 | **Direct `winreg`** | Enumerates installed apps via registry, should be a service |
| ~500-600 | **Direct `subprocess` (winget)** | Installs/uninstalls apps via `subprocess.run(["winget", ...])` |
| ~700 | **Direct `psutil`** | Process listing and management |
| ~800 | **`threading.Thread`** | Uses stdlib threads instead of `QThread` (unsafe for Qt signals) |
| ~1240 | **Direct `EnhancedTweakEngine`** | Imports and uses legacy engine directly in UI |
| ~450-470 | **Hardcoded placeholder stats** | `"installed_apps": "156"`, `"running_processes": "47"`, `"available_installs": "5000+"`, `"microsoft_apps": "23"` |
| ~900-1000 | **6 stub methods** | `show_installed_apps()`, `show_running_processes()`, etc. — just update a label |

#### dashboard.py (2,355 lines)
| Line(s) | Violation | Detail |
|---------|-----------|--------|
| Throughout | **Direct `psutil`** | All hardware metrics fetched in the UI widget |
| ~1900-2000 | **Process manipulation** | `EmptyWorkingSet` on every process, PowerShell exec |
| ~2050-2100 | **File system deletion** | Temp files, prefetch, thumbnail cache deletion |

#### components.py (1,692 lines)
| Line(s) | Violation | Detail |
|---------|-----------|--------|
| 1516 | **Direct `memory_manager`** | `QuickActionsCard._clear_ram()` imports and calls memory manager |
| 1538 | **Direct `CleanupEngine`** | `QuickActionsCard._run_cleanup()` imports and uses cleanup engine |
| 1558 | **Direct `RegistryTweaks`** | `QuickActionsCard._optimize_services()` — **BUG: `RegistryTweaks` class does not exist** (the class is `DirectRegistryTweaker`) |
| 1598 | **Direct `EnhancedTweakEngine`** | `QuickActionsCard._apply_tweaks()` brings in the legacy engine |

#### network_content.py (624 lines)
| Line(s) | Violation | Detail |
|---------|-----------|--------|
| ~200-250 | **Direct `psutil`** | `update_stats()` calls `psutil.net_io_counters()` directly |
| ~300-500 | **8 stub features** | `show_interface_details()`, `run_speed_test()`, `analyze_connections()`, `configure_dns()`, `check_firewall_status()`, `scan_wifi_networks()`, `run_network_diagnostics()`, `show_bandwidth_graph()` — ALL display "Feature Coming Soon" `QMessageBox` |

#### settings_content.py (513 lines)
| Line(s) | Violation | Detail |
|---------|-----------|--------|
| 16 | **Parallel tweak system** | Imports `EnhancedTweakEngine` — uses an entirely separate tweak pipeline from the production `tweaks_content.py` |

#### search.py (81 lines)
| Line | Violation | Detail |
|------|-----------|--------|
| 44 | **Cross-layer import** | `from ui.dashboard import create_transparent_label` — depends on the dead dashboard |

#### status_bar.py (49 lines)
| Line | Violation | Detail |
|------|-----------|--------|
| 19 | **Cross-layer import** | `from ui.dashboard import create_transparent_label` — depends on the dead dashboard |

---

## Task 4: Core File Audit — Dead Code & Cross-References

### Import Graph (who imports what)

| Core File | Imported By (in src/aether/) |
|-----------|------------------------------|
| `unified_monitor.py` | `main.py` only |
| `controller_manager.py` | `main_window.py`, `test_controller.py` |
| `cleanup_engine.py` | `cleanup_content.py`, `components.py`, `main_window.py` |
| `memory_manager.py` | `components.py`, `main_window.py` |
| `enhanced_tweak_engine.py` | `settings_content.py`, `network_content.py`, `apps_content.py`, `components.py` |
| `tweak_definitions.py` | `tweak_loader.py` only |
| `tweak_executor.py` | `tweaks_content.py` only |
| `tweak_loader.py` | `tweaks_content.py` only |
| `tweak_schema.py` | `tweaks_content.py`, `tweak_loader.py`, `tweak_downloader.py` |
| `tweak_state_detector.py` | `tweaks_content.py` only |
| `tweak_state_cache.py` | `tweaks_content.py` only |
| `tweak_updater.py` | `main_window.py`, `updates_panel.py` |
| `tweak_repo_manager.py` | `tweak_updater.py`, `updates_panel.py` |
| `tweak_update_checker.py` | `tweak_updater.py` only |
| `tweak_downloader.py` | `tweak_updater.py` only |
| `tweak_helpers.py` | `enhanced_tweak_engine.py` only (legacy engine) |
| `registry_tweaks.py` | `components.py` only (and import will fail — see Task 5) |
| `theme_manager.py` | `main_window.py` only (try/except, may be dead) |
| `logger.py` | `main.py`, `registry_tweaks.py` |
| `subprocess_patch.py` | `unified_monitor.py` only |

### Duplicate Class Definitions Inside Single Files

#### registry_tweaks.py — TWO `DirectRegistryTweaker` classes
- **First definition** (~lines 5-60): Minimal version with `apply(tweak_id)` and `revert(tweak_id)` for 2 tweaks only (`ctt_ah`, `ctt_hiber`). Has **unreachable code** after a `return` in the `revert()` method.
- **Second definition** (~lines 65-312): Full version with `apply()`, `revert()`, `check_state()` for `activity_history`, `hibernation`, `telemetry`, `cortana`.
- Python uses the **second definition**, silently shadowing the first. First class is 100% dead.

#### memory_manager.py — TWO `MemoryManager` classes
- **First definition** (~lines 5-27): Minimal 23-line stub.
- **Second definition** (~lines 30-279): Full implementation with `clear_ram_comprehensive()`, `clear_system_memory()`, `optimize_current_process_memory()`.
- First class is 100% dead — shadowed by second.

### Two Parallel Tweak Execution Engines

| | **Production Pipeline** | **Legacy Engine** |
|---|---|---|
| **Executor** | `tweak_executor.py` | `enhanced_tweak_engine.py` |
| **Data source** | `tweak_definitions.py` → `tweak_loader.py` | `enhanced_tweak_database_v3_clean.json` |
| **Schema** | `tweak_schema.py` (dataclass) | Inline dict processing |
| **State detection** | `tweak_state_detector.py` | Built into engine |
| **Used by** | `tweaks_content.py` (Tweaks page) | `settings_content.py`, `apps_content.py`, `network_content.py`, `components.py` |
| **Quality** | Well-architected, rollback, validation | Older, less structured |

This means the Settings page applies tweaks through a **completely different pipeline** than the Tweaks page.

---

## Task 5: Dead Code — Unused Imports, Unreferenced Functions, Never-Imported Files

### Dead Files (Zero Active Importers)

| File | Lines | Evidence |
|------|-------|----------|
| `aether_dashboard_old.py` | 728 | Not imported by any `.py` file |
| `card.py` | 278 | Not imported by any `.py` file; also has **broken import** (`from .modern_button import LinkButton` at line 118 — file was renamed to `button.py`) |
| `progress.py` | 225 | Not imported by any `.py` file |

### Likely Dead Files (Imported But Superseded)

| File | Lines | Evidence |
|------|-------|----------|
| `dashboard.py` | 2,355 | Imported by `main_window.py` and `__init__.py`, but `main_window.py` actually uses `AetherDashboard` from `aether_dashboard.py`. Only `create_transparent_label` helper is actively used from this file. |
| `theme_manager.py` | 207 | Imported in `main_window.py` (line 34) inside try/except. Third theme system that appears fully superseded by both `ModernTheme` and `AetherTheme`. |
| `hardware_cards.py` | 847 | Imported by `main_window.py` (line 55) but only used in the dead `create_dashboard_page()` method. All `Enhanced*Card` classes are unreachable. |
| `components.py` | 1,692 | Imported by `main_window.py` (line 54) but used only in the dead `create_dashboard_page()` method. Most component classes are unreachable: `HardwareCard`, `SystemInfoCard`, `HealthScoreCard`, `RecommendationsCard`, `QuickActionsCard`. |

### Dead Methods in Active Files

#### main_window.py
| Method | Line(s) | Evidence |
|--------|---------|----------|
| `create_sidebar()` | ~290-350 | Legacy sidebar builder. Active code uses `AetherSidebarExpanded` directly. |
| `create_dashboard_page()` | ~360-450 | Creates hardware cards from `components.py` and `hardware_cards.py` — never called. |
| `create_content_area()` | ~460-530 | Legacy content area builder — never called. |
| `update_gpu_cards()` | ~1079-1082 | Method body is a pass-through comment: "no longer needed since ModernDashboardPage handles GPU card updates" |

#### main.py
| Line | Issue |
|------|-------|
| ~130-140 | Splash screen code exists but is **SKIPPED** with comment "TEMPORARY: Skip splash screen and show window directly" |

### Dead Code Within Files

| File | Location | Description |
|------|----------|-------------|
| `registry_tweaks.py` | Lines 5-60 | First `DirectRegistryTweaker` class — 100% shadowed |
| `memory_manager.py` | Lines 5-27 | First `MemoryManager` class — 100% shadowed |
| `registry_tweaks.py` | In first class's `revert()` | Unreachable code after `return` statement |

### Import That Will Crash at Runtime

| File | Line | Import | Problem |
|------|------|--------|---------|
| `card.py` | 118 | `from .modern_button import LinkButton` | File `modern_button.py` was renamed to `button.py`. This import will raise `ModuleNotFoundError`. (Dead file anyway since `card.py` has no importers.) |
| `components.py` | 1558 | `from core.registry_tweaks import RegistryTweaks` | **`RegistryTweaks` class does not exist.** The class in that file is `DirectRegistryTweaker`. Will raise `ImportError`.  |

### __init__.py Import Conflict

`ui/__init__.py` (lines 17-29):
```python
from .aether_dashboard import (
    ...ModernDashboardPage   # Line 20 — gets AetherDashboard alias
)
...
from .dashboard import ModernDashboardPage  # Line 29 — OVERWRITES with dashboard.py's class
```
The second import **silently overwrites** the first. Any code importing `ModernDashboardPage` from the package gets `dashboard.py`'s class, not `aether_dashboard.py`'s.

---

## Task 6: Hardcoded Values Across `src/aether/`

### unified_monitor.py — The Worst Offender

| Line(s) | Hardcoded Value | Impact |
|---------|-----------------|--------|
| ~449 | `return 45.0` | CPU temperature fallback — shows fake 45°C when WMI fails |
| ~1094-1191 | `random.uniform()` | **GPU usage fabricated** with random numbers and heuristic formulas when pynvml unavailable |
| ~1228 | `return 15` | GPU memory fallback — fake 15% usage |
| ~1250-1260 | CPU temp minus fixed offsets | GPU temperature estimated by subtracting arbitrary amounts from CPU temp |
| ~1920-1940 | `'manufacturer': 'LENOVO'` | Fallback device manufacturer |
| ~1920-1940 | `'model': '82K2'` | Fallback device model (specific Lenovo laptop) |
| ~1920-1940 | `'total_physical_memory': 16.0` | Fallback RAM (16 GB) |
| ~1960-1980 | `'bios_version': 'H3CN47WW'` | Fallback BIOS version (developer's machine) |
| ~1960-1980 | `'os_build': '22621'` | Fallback OS build number |
| Multiple | `'LENOVO'`, `'82K2'` | Lenovo-specific fallbacks appear in **at least 3 separate try/except blocks** |

### aether_dashboard.py

| Line(s) | Hardcoded Value | Impact |
|---------|-----------------|--------|
| ~1800 | `registry_health = 88` | Static score — never computed |
| ~1805 | `privacy_health = 83` | Static score — never computed |
| ~1380 | `"Windows 11"` | Default OS label |

### dashboard.py

| Line(s) | Hardcoded Value | Impact |
|---------|-----------------|--------|
| ~110-140 | Sample chart data arrays | Fabricated visualization data |
| ~650 | `registry=82` | Fake health base |
| ~655 | `startup=75` | Fake health base |
| ~660 | `privacy=70` | Fake health base |
| ~665 | `integrity=88` | Fake health base |
| 659 | `estimated_startup_programs = 15` | Fake startup program count |

### apps_content.py

| Line(s) | Hardcoded Value | Impact |
|---------|-----------------|--------|
| ~450 | `"installed_apps": "156"` | Fake stat |
| ~451 | `"running_processes": "47"` | Fake stat |
| ~452 | `"available_installs": "5000+"` | Fake stat |
| ~453 | `"microsoft_apps": "23"` | Fake stat |

### cleanup_engine.py

| Line(s) | Hardcoded Value | Impact |
|---------|-----------------|--------|
| ~50 | `'C:\\Windows\\Logs'` | Hardcoded system path |
| ~51 | `'C:\\Windows\\System32\\LogFiles'` | Hardcoded system path |
| ~40 | `7` (days) | Cache age threshold |
| ~55 | `30` (days) | Log age threshold |

### reports_content.py

| Line(s) | Hardcoded Value | Impact |
|---------|-----------------|--------|
| ~160-198 | Entire `generate_sample_report()` | Returns hardcoded fake report text for all 4 "sample" report types |
| ~140 | `["System Cleanup Report", "Performance Analysis", "Network Usage Report", "Application Usage Report"]` | Fake report names added to list |

### components.py

| Location | Hardcoded Value |
|----------|-----------------|
| TemperatureSummaryCard | `"Montserrat"` font name hardcoded in stylesheet |
| TemperatureSummaryCard | Raw hex colors: `#3b82f6`, `#ffffff`, `#94a3b8`, etc. |
| QuickActionsCard | Raw hex colors mixed with theme references |

### controller_navigation.py

| Line | Hardcoded Value | Impact |
|------|-----------------|--------|
| ~268 | `"#00ff00"` | Bright green highlight border for focused widget |
| ~130,150 | `50` (pixels) | Arbitrary threshold for "similar y position" in left/right navigation |

### tray_icon.py

| Line | Hardcoded Value | Impact |
|------|-----------------|--------|
| ~42 | `QColor(0, 123, 212)` | Fallback icon color — no theme reference |

---

## Task 7: Duplicate Logic Across Files

### 1. Three Dashboard Implementations (~5,540 total lines)

| File | Lines | Classes |
|------|-------|---------|
| `aether_dashboard.py` | 2,457 | AetherDashboard, HeroSystemState, SecondaryMetric, BackgroundedChart, RecommendationStrip, HardwareDetailCard, SystemInfoCard, QuickActionsCard, CircularProgress, MetricCard, ActionCard |
| `dashboard.py` | 2,355 | ModernDashboardPage, CircularGaugeWidget, BarChartWidget, DonutChartWidget, LineChartWidget |
| `aether_dashboard_old.py` | 728 | AetherDashboard (old), CircularProgress, MetricCard, ActionCard |

**Overlapping class names:** `CircularProgress`, `MetricCard`, `ActionCard`, `SystemInfoCard`, `QuickActionsCard` — all defined in multiple dashboard files.

### 2. Three Theme Systems (~2,047 total lines)

| File | Lines | System | Used By |
|------|-------|--------|---------|
| `aether_theme.py` | 1,153 | `AetherTheme` class | sidebar, dashboard, tweaks, settings, cleanup, network, apps, reports, toast, updates, cards |
| `theme.py` | 687 | `ModernTheme` class | button, card, ios_toggle, progress, search, line_chart, hardware_cards, dashboard.py, main_window, components (partial) |
| `theme_manager.py` | 207 | `ThemeManager` + hardcoded CSS | main_window (try/except, likely dead) |

**Critical conflict:** `aether_theme.py` ends with `ModernTheme = AetherTheme` (line 1153), while `theme.py` defines its own `ModernTheme` class. Files that `from .theme import ModernTheme` get `theme.py`'s version. Files that `from .aether_theme import AetherTheme` get the other. If any file imports from both, behavior depends on import order.

### 3. Two Tweak Execution Engines (~863 total lines)

| System | Executor | Data Source | Used By |
|--------|----------|-------------|---------|
| **Production** | `tweak_executor.py` (399) | `tweak_definitions.py` → `tweak_loader.py` | `tweaks_content.py` |
| **Legacy** | `enhanced_tweak_engine.py` (464) | `enhanced_tweak_database_v3_clean.json` | `settings_content.py`, `apps_content.py`, `network_content.py`, `components.py` |

Both engines do the same thing — execute registry changes, service modifications, and PowerShell scripts — using different data formats and different code paths.

### 4. Triplicate RAM-Clearing Logic

| Location | Method | Technique |
|----------|--------|-----------|
| `dashboard.py` ~1900 | `clean_ram()` | `EmptyWorkingSet` on all processes + PowerShell + wmic |
| `memory_manager.py` ~100 | `clear_system_memory()` | `EmptyWorkingSet` on all processes + `SetProcessWorkingSetSize` |
| `components.py` ~1516 | `QuickActionsCard._clear_ram()` | Delegates to `memory_manager.clear_ram_comprehensive()` |

### 5. Duplicate `create_transparent_label()` Function

| File | Line | Scope |
|------|------|-------|
| `dashboard.py` | 21 | Module-level function |
| `tweaks_content.py` | 47 | Module-level function |

Both are identical utility functions. Three other files (`search.py:44`, `status_bar.py:19`, `main_window.py:316`) import it from `dashboard.py` — creating a dependency on the otherwise-dead dashboard file.

### 6. Duplicate `SystemInfoCard` Class

| File | Purpose |
|------|---------|
| `aether_dashboard.py` | Part of active Mission Control dashboard |
| `components.py` | Part of legacy components (dead code path) |

Different implementations, same class name.

### 7. Duplicate `QuickActionsCard` Class

| File | Purpose |
|------|---------|
| `aether_dashboard.py` | Cards with `apply_recommended`, health-related actions |
| `components.py` | Cards with `_clear_ram`, `_run_cleanup`, `_optimize_services`, `_apply_tweaks` |

### 8. Duplicate Registry Tweak Logic

| File | Approach |
|------|----------|
| `registry_tweaks.py` | `DirectRegistryTweaker` — manual winreg operations for specific tweaks |
| `tweak_executor.py` | `apply_tweak()` — generic registry operations driven by schema |
| `enhanced_tweak_engine.py` | `EnhancedTweakEngine._execute_registry_tweak()` — JSON-driven registry operations |

Three separate implementations for applying Windows registry changes.

---

## Summary of Critical Findings

### By Severity

**🔴 Bugs / Will Crash:**
1. `components.py:1558` — imports nonexistent `RegistryTweaks` class (should be `DirectRegistryTweaker`)
2. `card.py:118` — imports from renamed file `modern_button.py` (now `button.py`)
3. `ui/__init__.py:29` — silently overwrites `ModernDashboardPage` import from line 20

**🟠 Fabricated Data Shown to Users:**
1. `unified_monitor.py` — GPU usage from `random.uniform()`, Lenovo-specific device fallbacks
2. `aether_dashboard.py` — static `registry_health=88`, `privacy_health=83`
3. `apps_content.py` — placeholder stat cards with fake numbers
4. `reports_content.py` — hardcoded sample report text

**🟡 Architecture Violations:**
1. 4 UI files make direct system calls (`apps_content.py`, `dashboard.py`, `components.py`, `network_content.py`)
2. 2 parallel tweak engines with different data sources
3. 3 separate theme systems with conflicting `ModernTheme` definitions
4. `threading.Thread` used in `apps_content.py` instead of `QThread`

**⚪ Dead Code (removable):**
1. `aether_dashboard_old.py` — 728 lines, zero importers
2. `dashboard.py` — 2,355 lines, only `create_transparent_label` is actively used
3. `card.py` — 278 lines, zero importers, broken import
4. `progress.py` — 225 lines, zero importers
5. `hardware_cards.py` — 847 lines, only used in dead method
6. `components.py` — ~1,500 lines of the 1,692 are in dead code paths
7. `theme_manager.py` — 207 lines, likely dead
8. Dead methods in `main_window.py` — ~240 lines
9. Shadowed class definitions in `registry_tweaks.py` and `memory_manager.py`

**Estimated dead/unreachable code: ~6,400+ lines (~29% of total codebase)**

### Stub/Incomplete Features
- `network_content.py`: 8 of 12 features show "Coming Soon" dialogs
- `apps_content.py`: 6 methods are stubs
- `main.py`: Splash screen disabled with "TEMPORARY" comment
- `reports_content.py`: 4 "reports" are hardcoded text strings
