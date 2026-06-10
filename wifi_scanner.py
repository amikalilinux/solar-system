#!/usr/bin/env python3
"""
WiFi Network Scanner - Shows devices connected to your WiFi network
Works on Linux, macOS, and Windows
"""

import platform
import subprocess
import socket
import re
from concurrent.futures import ThreadPoolExecutor
from collections import OrderedDict


def get_default_gateway():
    """Get the default gateway IP address based on OS."""
    try:
        if platform.system() == 'Windows':
            # Windows
            result = subprocess.run(['ipconfig'], capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'Default Gateway' in line:
                    match = re.search(r'\d+\.\d+\.\d+\.\d+', line)
                    if match:
                        return match.group()
        else:
            # Linux/macOS
            result = subprocess.run(['ip', 'route'], capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if 'default via' in line or 'default dev' in line:
                    match = re.search(r'\d+\.\d+\.\d+\.\d+', line)
                    if match:
                        return match.group()
    except Exception:
        pass
    return None


def get_network_range():
    """Get the local network range (e.g., 192.168.1.0/24)."""
    try:
        # Get hostname to find local IP
        hostname = socket.gethostname()
        local_ip = socket.gethostbyname(hostname)
        
        # Extract first three octets to create /24 network
        parts = local_ip.split('.')
        if len(parts) == 4:
            network_prefix = '.'.join(parts[:3])
            return network_prefix
    except Exception:
        pass
    return None


def check_host(ip):
    """Check if a host is up and get its MAC address."""
    try:
        # Ping the host
        if platform.system() == 'Windows':
            result = subprocess.run(
                ['ping', '-n', '1', '-w', '500', ip],
                capture_output=True,
                timeout=1
            )
        else:
            result = subprocess.run(
                ['ping', '-c', '1', '-W', '1', ip],
                capture_output=True,
                timeout=1
            )
        
        if result.returncode == 0:
            # Host is up, try to get MAC address from ARP cache
            mac = get_mac_address(ip)
            return {'ip': ip, 'mac': mac, 'status': 'online'}
    except Exception:
        pass
    return None


def get_mac_address(ip):
    """Get MAC address from ARP cache."""
    try:
        if platform.system() == 'Windows':
            # Windows
            result = subprocess.run(['arp', '-a', ip], capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if ip in line:
                    # Look for MAC address pattern
                    match = re.search(r'([0-9A-Fa-f]{2}[-:]){5}[0-9A-Fa-f]{2}', line)
                    if match:
                        return match.group().upper().replace('-', ':')
        else:
            # Linux/macOS
            result = subprocess.run(['arp', '-n', ip], capture_output=True, text=True)
            for line in result.stdout.split('\n'):
                if ip in line:
                    parts = line.split()
                    for part in parts:
                        if re.match(r'([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}', part):
                            return part.upper()
    except Exception:
        pass
    return "Unknown"


def get_vendor_from_mac(mac):
    """Get vendor name from MAC address OUI (first 3 octets)."""
    if not mac or mac == "Unknown":
        return "Unknown"
    
    # Common vendor OUI database (simplified)
    oui_database = {
        '00:00:5E': 'IANA',
        '00:0C:29': 'VMware',
        '00:15:5D': 'Microsoft Hyper-V',
        '00:1A:2B': 'Apple',
        '00:1E:C2': 'Apple',
        '00:21:E9': 'Apple',
        '00:22:41': 'Apple',
        '00:23:12': 'Apple',
        '00:25:00': 'Apple',
        '00:26:08': 'Apple',
        '00:26:B0': 'Apple',
        '00:26:F0': 'Dell',
        '00:50:56': 'VMware',
        '00:50:B9': 'Cisco',
        '00:50:C2': 'IEEE 802',
        '08:00:27': 'VirtualBox',
        '0C:91:60': 'Apple',
        '10:00:25': 'Apple',
        '18:65:90': 'Apple',
        '1C:AB:A7': 'Apple',
        '20:EE:C6': 'Apple',
        '28:CF:DA': 'Apple',
        '2C:54:CF': 'Apple',
        '30:65:EC': 'Apple',
        '34:23:BA': 'Amazon',
        '38:94:ED': 'Samsung',
        '3C:22:FB': 'Apple',
        '40:6C:8F': 'Apple',
        '44:D8:84': 'Apple',
        '48:60:00': 'Apple',
        '50:DC:E7': 'Apple',
        '54:26:65': 'Apple',
        '58:B0:35': 'Apple',
        '5C:59:48': 'Apple',
        '60:03:08': 'Apple',
        '68:A8:6D': 'Apple',
        '6C:40:08': 'Apple',
        '70:56:81': 'Apple',
        '78:CA:39': 'Apple',
        '7C:72:EA': 'Apple',
        '80:E6:50': 'Apple',
        '84:38:35': 'Apple',
        '88:66:A5': 'Apple',
        '8C:85:90': 'Apple',
        '90:84:0D': 'Apple',
        '98:01:A7': 'Apple',
        '98:D6:BB': 'Apple',
        '9C:B6:54': 'Apple',
        'A0:99:9B': 'Apple',
        'A4:5E:60': 'Apple',
        'A8:66:7F': 'Apple',
        'AC:87:A3': 'Apple',
        'B0:BE:83': 'Apple',
        'B8:17:C2': 'Apple',
        'BC:52:B7': 'Apple',
        'C0:11:73': 'Apple',
        'C0:6C:6D': 'Apple',
        'C8:2A:14': 'Apple',
        'CC:08:E0': 'Apple',
        'D0:25:98': 'Apple',
        'D4:9A:20': 'Apple',
        'D8:30:62': 'Apple',
        'DC:A9:04': 'Apple',
        'E0:5F:45': 'Apple',
        'E4:25:E7': 'Apple',
        'E8:8D:28': 'Apple',
        'EC:85:2F': 'Apple',
        'F0:B4:79': 'Apple',
        'F4:5C:89': 'Apple',
        'F8:1E:DF': 'Apple',
        'FC:0F:E6': 'Apple',
        'B8:27:EB': 'Raspberry Pi',
        'B4:2E:99': 'Google',
        'F4:7F:35': 'Google',
        '5C:16:C7': 'Intel',
        '00:1B:21': 'Samsung',
        '00:1E:7D': 'Samsung',
        '00:21:4C': 'Samsung',
        '00:23:39': 'Samsung',
        '00:25:66': 'Samsung',
        '08:08:C2': 'Samsung',
        '14:49:E0': 'Samsung',
        '18:22:7E': 'Samsung',
        '1C:D2:FC': 'Samsung',
        '20:21:A5': 'Samsung',
        '24:4B:81': 'Samsung',
        '28:6C:07': 'Samsung',
        '30:C7:50': 'Samsung',
        '34:23:BA': 'Amazon Devices',
        '44:65:0D': 'Amazon Devices',
        '50:DC:E7': 'Amazon Devices',
        '74:C2:46': 'Amazon Devices',
        '84:D6:D0': 'Amazon Devices',
        '98:BD:7F': 'Amazon Devices',
        'A0:02:DC': 'Amazon Devices',
        'B4:7C:9C': 'Amazon Devices',
        'C8:3A:6B': 'Amazon Devices',
        'CC:46:D6': 'Amazon Devices',
        'E4:5F:01': 'Amazon Devices',
        'F0:27:2D': 'Amazon Devices',
    }
    
    oui = mac[:8].upper()
    return oui_database.get(oui, "Unknown")


def scan_network():
    """Scan the network for connected devices."""
    print("🔍 Scanning network for connected devices...\n")
    
    # Get network range
    network_prefix = get_network_range()
    if not network_prefix:
        print("❌ Could not determine network range.")
        print("Please ensure you are connected to a WiFi network.")
        return []
    
    print(f"📡 Network prefix: {network_prefix}.0/24")
    print("⏳ This may take a minute...\n")
    
    # Create list of IPs to scan
    ips_to_scan = [f"{network_prefix}.{i}" for i in range(1, 255)]
    
    # Scan hosts concurrently
    devices = []
    with ThreadPoolExecutor(max_workers=50) as executor:
        results = executor.map(check_host, ips_to_scan)
        for result in results:
            if result:
                devices.append(result)
    
    # Sort by IP address
    devices.sort(key=lambda x: [int(p) for p in x['ip'].split('.')])
    
    return devices


def display_results(devices):
    """Display the scan results in a formatted table."""
    if not devices:
        print("\n❌ No devices found on the network.")
        return
    
    print("\n" + "=" * 70)
    print("📱 DEVICES CONNECTED TO YOUR WIFI NETWORK")
    print("=" * 70)
    print(f"{'IP Address':<18} {'MAC Address':<20} {'Vendor':<25} {'Status':<8}")
    print("-" * 70)
    
    for device in devices:
        vendor = get_vendor_from_mac(device['mac'])
        print(f"{device['ip']:<18} {device['mac']:<20} {vendor:<25} {device['status']:<8}")
    
    print("-" * 70)
    print(f"\n✅ Total devices found: {len(devices)}")
    print("=" * 70)


def main():
    """Main function to run the WiFi scanner."""
    print("\n" + "=" * 70)
    print("📶 WIFI NETWORK SCANNER")
    print("=" * 70)
    print("\nThis tool will scan your local network and show all connected devices.")
    print("Note: You need to be connected to a WiFi network to use this tool.\n")
    
    try:
        devices = scan_network()
        display_results(devices)
    except KeyboardInterrupt:
        print("\n\n⚠️  Scan interrupted by user.")
    except Exception as e:
        print(f"\n❌ An error occurred: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure you're connected to a WiFi network")
        print("2. Try running with administrator/root privileges")
        print("3. Check if ping and arp commands are available on your system")


if __name__ == "__main__":
    main()
