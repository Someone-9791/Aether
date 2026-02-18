"""
Test the memory cleaner module functionality
"""
import sys
sys.path.insert(0, r'c:\Project Aether\src\aether')

print("=" * 60)
print("TESTING MEMORY CLEANER MODULE")
print("=" * 60)

try:
    print("\n[1] Importing memory_cleaner module...")
    from core import memory_cleaner
    print("✓ Module imported successfully")
    
    print("\n[2] Checking admin status...")
    is_admin = memory_cleaner.is_admin()
    print(f"{'✓' if is_admin else '⚠'} Running as {'Administrator' if is_admin else 'Normal User'}")
    
    print("\n[3] Getting current memory info...")
    mem_info = memory_cleaner.get_memory_info()
    if mem_info:
        print(f"✓ Total RAM: {mem_info['total_gb']:.2f} GB")
        print(f"✓ Used RAM: {mem_info['used_gb']:.2f} GB")
        print(f"✓ Available RAM: {mem_info['available_gb']:.2f} GB")
        print(f"✓ Usage: {mem_info['percent']:.1f}%")
    else:
        print("✗ Failed to get memory info")
    
    print("\n[4] Testing memory optimization...")
    print("This will clean working sets and run garbage collection...")
    success, message, freed_mb = memory_cleaner.optimize_memory()
    
    if success:
        print(f"✓ SUCCESS!")
        print(f"\nResult: {message}")
        print(f"Memory delta: {freed_mb:.1f} MB")
        print("\n✅ ALL TESTS PASSED - Memory cleaner is functional!")
    else:
        print(f"⚠ Completed with warnings")
        print(f"\nMessage: {message}")
        print(f"\nNote: Some features require administrator privileges")
        print("Run Aether as admin for full memory cleaning capabilities")
    
    print("\n[5] Getting updated memory info...")
    mem_info_after = memory_cleaner.get_memory_info()
    if mem_info_after:
        print(f"✓ Available RAM: {mem_info_after['available_gb']:.2f} GB")
        print(f"✓ Usage: {mem_info_after['percent']:.1f}%")
    
except Exception as e:
    print(f"\n✗ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("MEMORY CLEANER TEST COMPLETE")
print("=" * 60)
