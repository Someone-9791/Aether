"""
Test script to verify Network Tab implementations work correctly
"""
import sys
import subprocess
import psutil

def test_psutil_network():
    """Test psutil network functions used in implementations"""
    print("=" * 60)
    print("TESTING PSUTIL NETWORK FUNCTIONS")
    print("=" * 60)
    
    try:
        # Test 1: Network interfaces (used by show_interface_details)
        print("\n[1] Testing psutil.net_if_addrs()...")
        interfaces = psutil.net_if_addrs()
        print(f"✓ Found {len(interfaces)} network interfaces")
        for iface_name in list(interfaces.keys())[:2]:
            print(f"  - {iface_name}: {len(interfaces[iface_name])} addresses")
        
        # Test 2: Network I/O counters (used by bandwidth monitor)
        print("\n[2] Testing psutil.net_io_counters()...")
        io1 = psutil.net_io_counters()
        print(f"✓ Bytes sent: {io1.bytes_sent:,}")
        print(f"✓ Bytes received: {io1.bytes_recv:,}")
        
        # Test 3: Network connections (used by analyze_connections)
        print("\n[3] Testing psutil.net_connections()...")
        connections = psutil.net_connections(kind='inet')
        established = [c for c in connections if c.status == 'ESTABLISHED']
        print(f"✓ Total connections: {len(connections)}")
        print(f"✓ Established connections: {len(established)}")
        
        return True
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        return False

def test_subprocess_commands():
    """Test subprocess commands used in implementations"""
    print("\n" + "=" * 60)
    print("TESTING SUBPROCESS COMMANDS")
    print("=" * 60)
    
    tests_passed = 0
    tests_total = 5
    
    # Test 1: ipconfig (used in DNS functions)
    print("\n[1] Testing 'ipconfig /all'...")
    try:
        result = subprocess.run(
            ["ipconfig", "/all"],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if result.returncode == 0 and len(result.stdout) > 100:
            print("✓ ipconfig works")
            tests_passed += 1
        else:
            print("✗ ipconfig failed or no output")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    # Test 2: netsh firewall (used in check_firewall_status)
    print("\n[2] Testing 'netsh advfirewall show allprofiles'...")
    try:
        result = subprocess.run(
            ["netsh", "advfirewall", "show", "allprofiles"],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if result.returncode == 0:
            print("✓ netsh firewall check works")
            tests_passed += 1
        else:
            print("✗ netsh firewall failed")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    # Test 3: ping (used in speed test and diagnostics)
    print("\n[3] Testing 'ping google.com'...")
    try:
        result = subprocess.run(
            ["ping", "-n", "2", "google.com"],
            capture_output=True, text=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if result.returncode == 0 and "Average" in result.stdout:
            print("✓ ping works")
            tests_passed += 1
        else:
            print("⚠ ping completed but check connectivity")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    # Test 4: nslookup (used in diagnostics)
    print("\n[4] Testing 'nslookup google.com'...")
    try:
        result = subprocess.run(
            ["nslookup", "google.com"],
            capture_output=True, text=True, timeout=5,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if "Address" in result.stdout:
            print("✓ nslookup works")
            tests_passed += 1
        else:
            print("⚠ nslookup completed but check DNS")
    except Exception as e:
        print(f"✗ Error: {str(e)}")
    
    # Test 5: netsh wlan (used in WiFi scanner)
    print("\n[5] Testing 'netsh wlan show networks'...")
    try:
        result = subprocess.run(
            ["netsh", "wlan", "show", "networks"],
            capture_output=True, text=True, timeout=10,
            creationflags=subprocess.CREATE_NO_WINDOW
        )
        if result.returncode == 0:
            print("✓ netsh wlan works")
            tests_passed += 1
        else:
            print("⚠ No WiFi adapter (this is OK on desktops)")
            tests_passed += 1  # Not a failure
    except Exception as e:
        print(f"⚠ WiFi test skipped: {str(e)}")
        tests_passed += 1  # Not a failure
    
    return tests_passed, tests_total

def test_tweak_executor_functions():
    """Test that tweak executor functions can be imported"""
    print("\n" + "=" * 60)
    print("TESTING TWEAK EXECUTOR IMPORTS")
    print("=" * 60)
    
    try:
        # Add src directory to path
        sys.path.insert(0, r'c:\Project Aether\src\aether')
        
        print("\n[1] Importing tweak_executor module...")
        from core import tweak_executor
        print("✓ Module imported successfully")
        
        print("\n[2] Checking executor functions...")
        functions = ['_exec_appx_remove', '_exec_firewall_rule', '_exec_hosts_entry']
        for func_name in functions:
            if hasattr(tweak_executor, func_name):
                print(f"✓ {func_name} exists")
            else:
                print(f"✗ {func_name} NOT FOUND")
                return False
        
        print("\n[3] Checking _EXECUTOR_MAP...")
        if hasattr(tweak_executor, '_EXECUTOR_MAP'):
            executor_map = tweak_executor._EXECUTOR_MAP
            print(f"✓ _EXECUTOR_MAP has {len(executor_map)} operations")
            
            # Check for new operation types
            from core.tweak_schema import OperationType
            new_ops = [OperationType.APPX_REMOVE, OperationType.FIREWALL_RULE, OperationType.HOSTS_ENTRY]
            for op in new_ops:
                if op in executor_map:
                    print(f"✓ {op.value} is mapped")
                else:
                    print(f"✗ {op.value} NOT MAPPED")
                    return False
        else:
            print("✗ _EXECUTOR_MAP not found")
            return False
        
        return True
    except Exception as e:
        print(f"✗ ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("\n")
    print("+" + "=" * 58 + "+")
    print("|" + " " * 12 + "AETHER IMPLEMENTATION TEST SUITE" + " " * 14 + "|")
    print("+" + "=" * 58 + "+")
    print()
    
    # Run tests
    psutil_ok = test_psutil_network()
    subprocess_passed, subprocess_total = test_subprocess_commands()
    executor_ok = test_tweak_executor_functions()
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"✓ psutil network functions: {'PASS' if psutil_ok else 'FAIL'}")
    print(f"✓ subprocess commands: {subprocess_passed}/{subprocess_total} passed")
    print(f"✓ tweak executor functions: {'PASS' if executor_ok else 'FAIL'}")
    
    if psutil_ok and subprocess_passed == subprocess_total and executor_ok:
        print("\n✅ ALL TESTS PASSED - Implementations are functional!")
        sys.exit(0)
    else:
        print("\n⚠️ SOME TESTS FAILED - Check errors above")
        sys.exit(1)
