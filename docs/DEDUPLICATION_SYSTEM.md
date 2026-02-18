# Tweak Deduplication System

## Overview

Aether now includes an advanced deduplication system that automatically detects and removes duplicate, overlapping, and conflicting tweaks. This ensures users see only unique, high-quality tweaks without confusing duplicates.

## Problem Solved

**Before:** Users saw multiple tweaks for the same functionality (e.g., 3 hibernation tweaks showing different states)  
**After:** Only the best, most comprehensive tweak is shown (e.g., 1 built-in hibernation tweak)

## How It Works

### 4-Phase Deduplication

#### Phase 1: Exact Duplicates
Detects tweaks with **identical registry operations** (same keys, same values).

**Resolution:** Keep the best quality tweak (built-in > good name > detailed description)

**Example:**
```
winutil_wpftweaksactivity (external, technical name)
disable_activity_history (built-in, clear name)
→ Kept: disable_activity_history
```

#### Phase 2: Overlapping Operations
Detects tweaks that modify **the same registry keys** even if they have different additional operations.

**Resolution:** Keep the most comprehensive tweak, preferring built-in over external.

**Example:**
```
disable_hibernation (modifies: SYSTEM\Control\Power\HibernateEnabled + HiberbootEnabled)
winutil_wpftweakshiber (modifies: Control\Session Manager\Power\HibernateEnabled)
→ Overlap detected: HibernateEnabled
→ Kept: disable_hibernation (built-in, more comprehensive)
```

#### Phase 3: Subset Relationships
Detects when one tweak is a **subset** of another (modifies fewer keys but same keys).

**Resolution:** Keep the superset (more comprehensive), unless subset is built-in.

**Example:**
```
Tweak A: Modifies keys [X, Y, Z]
Tweak B: Modifies keys [X, Y]
→ B is subset of A
→ Kept: A (more comprehensive)
```

#### Phase 4: Semantic Similarity
Detects tweaks that are **semantically similar** (similar names, purposes, keywords) AND have overlapping operations.

**Resolution:** Keep the highest quality tweak based on scoring.

**Example:**
```
"Disable Windows Telemetry"
"Configure Telemetry Services"
→ Both modify telemetry registry keys
→ Names/descriptions are 60% similar
→ Kept: Higher-scored tweak
```

## Scoring System

Tweaks are scored based on:

1. **Is Built-in** (highest priority) - Built-in tweaks are always preferred
2. **Number of Operations** - More comprehensive tweaks are preferred
3. **Name Quality** - Human-readable names > technical IDs
4. **Description Length** - Detailed descriptions > vague ones
5. **Number of Tags** - Better categorization

## When Deduplication Runs

### 1. At Load Time (Every App Start)
- **Location:** `core/tweak_loader.py` → `load_all_tweaks()`
- **Timing:** After loading all sources, before returning tweaks to UI
- **Result:** Users always see deduplicated tweaks

### 2. After Tweak Updates
- **Location:** `core/tweak_loader.py` (same function)
- **Timing:** When UI reloads tweaks after applying an update
- **Result:** New external tweaks are automatically deduplicated against built-ins

### 3. During Download/Staging
- **Location:** `core/tweak_downloader.py` → `stage_update()`
- **Timing:** Internal deduplication within a single source (prevents ID conflicts)
- **Result:** Each source file is clean before being saved

## Results

### Before Deduplication
- **61 tweaks** total
- 3 hibernation tweaks (all showing different states)
- Multiple sticky keys tweaks
- Multiple telemetry tweaks with overlapping settings

### After Deduplication
- **52 tweaks** total
- 1 clear hibernation tweak (disable_hibernation)
- 1 sticky keys tweak (disable_sticky_keys)
- Individual privacy tweaks (telemetry, activity history, etc.)
- **12 duplicates removed**

## Conflict Examples

### Example 1: Hibernation (Solved!)
```
Before:
✗ disable_hibernation (built-in)      - State: OFF
✗ winutil_wpftweakshiber (external)   - State: ON
✗ winutil_wpftweakslaptophibernation  - State: OFF

After:
✓ disable_hibernation (built-in)      - State: consistent
✓ Set Hibernation as Default (laptop) - Different purpose, kept
```

### Example 2: Telemetry
```
Before:
✗ winutil_wpftweakstelemetry (modifies 5 different keys)
✗ disable_telemetry (built-in)
✗ disable_activity_history (built-in)
✗ disable_advertising_id (built-in)

After:
✓ disable_telemetry (built-in)
✓ disable_activity_history (built-in)
✓ disable_advertising_id (built-in)
  (Each tweak now clearly shows what it modifies)
```

## Technical Details

### Registry Key Matching

The system normalizes registry paths for comparison:
```python
SYSTEM\\CurrentControlSet\\Control\\Power
System\\CurrentControlSet\\Control\\Power
→ Considered identical (case-insensitive, normalized separators)
```

### Similarity Detection

Similar paths are detected even if not identical:
```python
SYSTEM\\Control\\Power\\HibernateEnabled
SYSTEM\\Control\\Session Manager\\Power\\HibernateEnabled
→ Considered related (both under Control, same value name)
```

### Conflict Resolution Priority

1. **Built-in always wins** over external
2. **More operations wins** (more comprehensive)
3. **Better name wins** (human-readable vs technical)
4. **Longer description wins** (more detailed)

## Maintenance

### Adding New Built-in Tweaks

When adding a new built-in tweak to `core/tweak_definitions.py`:
1. The tweak will automatically override any external duplicates
2. Deduplication will prefer the built-in version
3. No additional configuration needed

### Updating External Sources

When external tweak sources are updated:
1. Downloader humanizes names/descriptions
2. Loader runs deduplication
3. Conflicting external tweaks are automatically removed
4. Built-in tweaks are never removed by external sources

## Configuration

No configuration needed! Deduplication runs automatically at:
- App startup
- After tweak updates
- When loading tweak sources

## Logging

To see deduplication details in logs:
```python
import logging
logging.getLogger("aether.tweak_deduplicator").setLevel(logging.DEBUG)
```

Sample output:
```
DEBUG: Exact duplicate: kept 'disable_hibernation', removed 1 others
DEBUG: Overlap conflict: kept 'disable_hibernation', removed 'winutil_wpftweakshiber' (1 overlapping keys)
INFO: Deduplication resolved 15 conflicts, removed 12 tweaks
```

## Files Involved

### Core Deduplication
- `core/tweak_deduplicator.py` - Advanced deduplication logic (NEW)
- `core/tweak_loader.py` - Loads and deduplicates all tweaks
- `core/tweak_downloader.py` - Internal deduplication during download

### Supporting Modules
- `core/tweak_humanizer.py` - Improves names/descriptions before deduplication
- `core/tweak_schema.py` - Tweak definitions and validation

## Benefits

1. ✅ **No More Confusing Duplicates** - Users see only unique tweaks
2. ✅ **Consistent States** - No more conflicting states for the same functionality
3. ✅ **Built-in Priority** - Curated tweaks always win over external ones
4. ✅ **Automatic** - Runs every load, no manual intervention needed
5. ✅ **Update-Safe** - New external tweaks are automatically deduplicated
6. ✅ **Conflict Resolution** - Clear rules for which tweak to keep

## Future Enhancements

Possible improvements:
- User-visible conflict reports in UI
- Manual conflict resolution interface
- Merge operations from multiple sources
- Custom deduplication rules per source
