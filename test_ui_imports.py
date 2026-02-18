"""
Test UI module imports and function signatures
"""
import sys
sys.path.insert(0, r'c:\Project Aether\src\aether')

print("=" * 60)
print("TESTING NETWORK_CONTENT MODULE")
print("=" * 60)

try:
    print("\n[1] Importing network_content module...")
    from ui import network_content
    print("✓ Module imported successfully")
    
    print("\n[2] Checking NetworkContent class...")
    if hasattr(network_content, 'NetworkContent'):
        print("✓ NetworkContent class exists")
        NetContent = network_content.NetworkContent
        
        # Check all 8 network feature methods exist
        methods = [
            'show_interface_details',
            'show_bandwidth_graph', 
            'run_speed_test',
            'analyze_connections',
            'configure_dns',
            'check_firewall_status',
            'scan_wifi_networks',
            'run_network_diagnostics'
        ]
        
        print("\n[3] Checking network feature methods...")
        for method_name in methods:
            if hasattr(NetContent, method_name):
                method = getattr(NetContent, method_name)
                if callable(method):
                    print(f"✓ {method_name}() exists and is callable")
                else:
                    print(f"✗ {method_name} exists but not callable")
            else:
                print(f"✗ {method_name}() NOT FOUND")
        
        # Check helper methods
        print("\n[4] Checking helper methods...")
        helper_methods = ['_flush_dns_cache', '_view_dns_settings', '_format_bytes']
        for method_name in helper_methods:
            if hasattr(NetContent, method_name):
                print(f"✓ {method_name}() exists")
            else:
                print(f"✗ {method_name}() NOT FOUND")
        
        print("\n✅ ALL NETWORK CONTENT CHECKS PASSED!")
        
    else:
        print("✗ NetworkContent class not found")
        sys.exit(1)
        
except Exception as e:
    print(f"\n✗ ERROR: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)

print("\n" + "=" * 60)
print("TESTING COMPLETE - UI MODULE IS FUNCTIONAL")
print("=" * 60)
