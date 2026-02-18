"""
Demonstrate how tweak verification works in Aether.

This shows HOW the app verifies that tweaks are actually applied.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src" / "aether"))

from core.tweak_loader import load_all_tweaks
from core.tweak_state_detector import detect_single_state

print("=" * 80)
print("TWEAK VERIFICATION SYSTEM DEMONSTRATION")
print("=" * 80)

tweaks = load_all_tweaks()

print(f"\n✓ Loaded {len(tweaks)} tweaks")

# Show a few examples of tweaks with their check operations
print("\n" + "=" * 80)
print("EXAMPLE: How tweaks are verified")
print("=" * 80)

examples = [t for t in tweaks if t.id in ['disable_telemetry', 'disable_hibernation', 'show_file_extensions']]

for i, tweak in enumerate(examples[:3], 1):
    print(f"\n{i}. {tweak.name} (ID: {tweak.id})")
    print(f"   Description: {tweak.description[:60]}...")
    
    if tweak.check_state:
        print(f"   Verification method: {len(tweak.check_state)} check(s)")
        for j, check in enumerate(tweak.check_state[:2], 1):  # Show first 2 checks
            print(f"      Check {j}: {check.type.value}")
            if check.type.value == 'registry_value':
                params = check.params
                hive = params.get('hive', '')
                path = params.get('path', '')
                name = params.get('name', '')
                expected = params.get('expected', '')
                print(f"         → Read: {hive}\\{path}\\{name}")
                print(f"         → Expected value: {expected}")
            elif check.type.value == 'service_status':
                params = check.params
                service = params.get('name', '')
                expected = params.get('expected_startup', '')
                print(f"         → Check service: {service}")
                print(f"         → Expected startup: {expected}")
    
    # Actually detect current state
    current_state = detect_single_state(tweak)
    print(f"   Current state: {'✓ APPLIED' if current_state else '✗ Not applied'}")

print("\n" + "=" * 80)
print("HOW VERIFICATION WORKS")
print("=" * 80)
print("""
When you toggle a tweak ON/OFF:

1. USER ACTION: You flip the toggle in the UI
2. APPLY: The app modifies Windows registry/services
3. VERIFY: After 1 second, the app RE-READS the registry
4. CONFIRM: If the registry matches expected value → toggle stays ON
5. ROLLBACK: If verification fails → toggle reverts to OFF

This means:
✓ You can TRUST the toggle state - it reflects reality
✓ If a tweak fails silently, you'll see it revert
✓ Click "Re-detect States" button to manually verify all tweaks

The app checks the ACTUAL Windows registry, not just internal state!
""")

# Show current snapshot
applied_tweaks = [t for t in tweaks if detect_single_state(t)]
print("\n" + "=" * 80)
print(f"CURRENT SYSTEM STATE SNAPSHOT")
print("=" * 80)
print(f"\nTweaks currently applied on your system: {len(applied_tweaks)}/{len(tweaks)}\n")

if applied_tweaks:
    print("Applied tweaks:")
    for t in applied_tweaks[:10]:  # Show first 10
        print(f"  ✓ {t.name}")
    if len(applied_tweaks) > 10:
        print(f"  ... and {len(applied_tweaks) - 10} more")
else:
    print("  (No tweaks currently applied - system is in default state)")

print("\n" + "=" * 80)
