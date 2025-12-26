#!/usr/bin/env python3
"""
Cross-Platform Tool Suite with IP Geolocation Tracker
Works on Windows, macOS, and Linux
"""

import os
import sys
import subprocess
import platform
import time
import shutil
import threading
import json
import urllib.request
import urllib.error
import re
import socket
from typing import List, Dict, Tuple, Optional

# ASCII Banner
BANNER = r"""
                     .__    .___                 __                .__   
  ___________  _____ |__| __| _/____    ______ _/  |_  ____   ____ |  |  
_/ __ \_  __ \/     \|  |/ __ |\__  \  /  ___/ \   __\/  _ \ /  _ \|  |  
\  ___/|  | \/  Y Y  \  / /_/ | / __ \_\___ \   |  | (  <_> |  <_> )  |__
 \___  >__|  |__|_|  /__\____ |(____  /____  >  |__|  \____/ \____/|____/
     \/            \/        \/     \/     \/                            
"""

# Credits Banner
CREDITS_BANNER = r"""
                     __  .__                .__                .__                  
  ____ ___  ________/  |_|__| ____     _____|  | _____    _____|  |__   ___________ 
_/ __ \\  \/  /  _ \   __\  |/ ___\   /  ___/  | \__  \  /  ___/  |  \_/ __ \_  __ \
\  ___/ >    <  <_> )  | |  \  \___   \___ \|  |__/ __ \_\___ \|   Y  \  ___/|  | \/
 \___  >__/\_ \____/|__| |__|\___  > /____  >____(____  /____  >___|  /\___  >__|   
     \/      \/                  \/       \/          \/     \/     \/     \/       
"""

class ProgressBar:
    """Animated progress bar for all platforms"""
    @staticmethod
    def show_progress(total_steps=20):
        """Display an animated progress bar"""
        for i in range(total_steps + 1):
            # Create the bar: "|------0---------|" style
            bar_length = 20
            filled = int((i / total_steps) * bar_length)
            
            # Position of the '0' marker
            marker_pos = int((i / total_steps) * bar_length)
            
            # Build the bar with marker
            bar = "|"
            for j in range(bar_length):
                if j == marker_pos and i < total_steps:
                    bar += "0"
                elif j < filled:
                    bar += "-"
                else:
                    bar += " "
            bar += "|"
            
            # Calculate percentage
            percent = int((i / total_steps) * 100)
            
            # Display
            sys.stdout.write(f"\r\033[1;33m{bar} {percent}%\033[0m")
            sys.stdout.flush()
            time.sleep(0.1)
        
        print()  # New line after completion

class SystemInfo:
    """Cross-platform system information"""
    
    @staticmethod
    def get_info() -> Dict:
        """Get system information for all platforms"""
        system = platform.system()
        info = {
            'system': system,
            'release': platform.release(),
            'version': platform.version(),
            'machine': platform.machine(),
            'processor': platform.processor(),
            'python_version': platform.python_version(),
            'platform': platform.platform(),
        }
        
        # Platform-specific info
        if system == "Windows":
            info.update(SystemInfo._get_windows_info())
        elif system == "Darwin":  # macOS
            info.update(SystemInfo._get_macos_info())
        elif system == "Linux":
            info.update(SystemInfo._get_linux_info())
        else:
            info['distro'] = 'unknown'
            info['distro_name'] = system
        
        return info
    
    @staticmethod
    def _get_windows_info() -> Dict:
        """Get Windows-specific information"""
        info = {}
        try:
            # Try to get Windows edition
            import winreg
            key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion")
            info['distro_name'] = winreg.QueryValueEx(key, "ProductName")[0]
            winreg.CloseKey(key)
        except:
            info['distro_name'] = f"Windows {platform.release()}"
        
        info['distro'] = 'windows'
        info['package_managers'] = SystemInfo._detect_windows_package_managers()
        return info
    
    @staticmethod
    def _get_macos_info() -> Dict:
        """Get macOS-specific information"""
        info = {}
        try:
            # Get macOS version
            result = subprocess.run(['sw_vers', '-productName'], capture_output=True, text=True)
            if result.returncode == 0:
                product_name = result.stdout.strip()
                result = subprocess.run(['sw_vers', '-productVersion'], capture_output=True, text=True)
                product_version = result.stdout.strip() if result.returncode == 0 else platform.release()
                info['distro_name'] = f"{product_name} {product_version}"
            else:
                info['distro_name'] = f"macOS {platform.release()}"
        except:
            info['distro_name'] = f"macOS {platform.release()}"
        
        info['distro'] = 'macos'
        info['package_managers'] = SystemInfo._detect_macos_package_managers()
        return info
    
    @staticmethod
    def _get_linux_info() -> Dict:
        """Get Linux-specific information"""
        info = {}
        distro_id = "unknown"
        distro_name = "Unknown Linux"
        
        try:
            if os.path.exists('/etc/os-release'):
                with open('/etc/os-release', 'r') as f:
                    for line in f:
                        if line.startswith('ID='):
                            distro_id = line.split('=')[1].strip().strip('"').lower()
                        elif line.startswith('PRETTY_NAME='):
                            distro_name = line.split('=')[1].strip().strip('"')
                        elif line.startswith('NAME=') and distro_name == "Unknown Linux":
                            distro_name = line.split('=')[1].strip().strip('"')
        except:
            pass
        
        info['distro'] = distro_id
        info['distro_name'] = distro_name
        info['package_managers'] = SystemInfo._detect_linux_package_managers()
        return info
    
    @staticmethod
    def _detect_windows_package_managers() -> List[str]:
        """Detect package managers on Windows"""
        managers = []
        
        # Check for winget
        if shutil.which('winget'):
            managers.append('winget')
        
        # Check for chocolatey
        choco_path = os.path.join(os.environ.get('ProgramData', ''), 'chocolatey', 'bin', 'choco.exe')
        if os.path.exists(choco_path):
            managers.append('choco')
        
        # Check for scoop
        scoop_path = os.path.join(os.environ.get('USERPROFILE', ''), 'scoop', 'shims', 'scoop.ps1')
        if os.path.exists(scoep_path) or shutil.which('scoop'):
            managers.append('scoop')
        
        # Check for npm
        if shutil.which('npm'):
            managers.append('npm')
        
        # Check for pip
        if shutil.which('pip'):
            managers.append('pip')
        if shutil.which('pip3'):
            managers.append('pip3')
        
        return managers
    
    @staticmethod
    def _detect_macos_package_managers() -> List[str]:
        """Detect package managers on macOS"""
        managers = []
        
        # Check for Homebrew
        if shutil.which('brew'):
            managers.append('brew')
        
        # Check for MacPorts
        if shutil.which('port'):
            managers.append('port')
        
        # Check for pip
        if shutil.which('pip'):
            managers.append('pip')
        if shutil.which('pip3'):
            managers.append('pip3')
        
        # Check for npm
        if shutil.which('npm'):
            managers.append('npm')
        
        return managers
    
    @staticmethod
    def _detect_linux_package_managers() -> List[str]:
        """Detect package managers on Linux"""
        managers = []
        
        package_managers = [
            ('apt', '/usr/bin/apt'),
            ('apt-get', '/usr/bin/apt-get'),
            ('yum', '/usr/bin/yum'),
            ('dnf', '/usr/bin/dnf'),
            ('pacman', '/usr/bin/pacman'),
            ('zypper', '/usr/bin/zypper'),
            ('snap', '/usr/bin/snap'),
            ('flatpak', '/usr/bin/flatpak'),
            ('pip', '/usr/bin/pip'),
            ('pip3', '/usr/bin/pip3'),
            ('npm', '/usr/bin/npm'),
        ]
        
        for name, path in package_managers:
            if os.path.exists(path) or shutil.which(name):
                managers.append(name)
        
        return managers

class IPGeolocator:
    """IP Address Geolocation Tracker for all platforms"""
    
    @staticmethod
    def get_ip_info(ip_address: str = "") -> Dict:
        """Get geolocation information for an IP address"""
        if not ip_address:
            # Get public IP
            try:
                response = urllib.request.urlopen('https://api.ipify.org?format=json', timeout=5)
                data = json.loads(response.read())
                ip_address = data['ip']
            except:
                return {"error": "Could not determine public IP"}
        
        # Use ip-api.com for geolocation
        try:
            url = f"http://ip-api.com/json/{ip_address}"
            response = urllib.request.urlopen(url, timeout=10)
            data = json.loads(response.read())
            
            if data.get('status') == 'success':
                return {
                    'ip': data.get('query', ip_address),
                    'country': data.get('country', 'Unknown'),
                    'country_code': data.get('countryCode', 'N/A'),
                    'region': data.get('regionName', 'Unknown'),
                    'city': data.get('city', 'Unknown'),
                    'zip': data.get('zip', 'N/A'),
                    'lat': data.get('lat', 0),
                    'lon': data.get('lon', 0),
                    'timezone': data.get('timezone', 'Unknown'),
                    'isp': data.get('isp', 'Unknown'),
                    'org': data.get('org', 'Unknown'),
                    'as': data.get('as', 'N/A')
                }
            else:
                return {"error": data.get('message', 'Unknown error')}
                
        except urllib.error.URLError as e:
            return {"error": f"Network error: {e}"}
        except json.JSONDecodeError:
            return {"error": "Invalid response from server"}
        except Exception as e:
            return {"error": f"Unexpected error: {e}"}
    
    @staticmethod
    def display_ip_info(info: Dict):
        """Display IP information in formatted output"""
        if 'error' in info:
            print(f"\n\033[1;31mError: {info['error']}\033[0m")
            return
        
        print("\n" + "=" * 70)
        print("\033[1;32mIP GEOLOCATION INFORMATION\033[0m")
        print("=" * 70)
        
        print(f"\033[1;36mIP Address:\033[0m      {info.get('ip', 'Unknown')}")
        print(f"\033[1;36mCountry:\033[0m         {info.get('country', 'Unknown')} ({info.get('country_code', 'N/A')})")
        print(f"\033[1;36mRegion/State:\033[0m    {info.get('region', 'Unknown')}")
        print(f"\033[1;36mCity:\033[0m            {info.get('city', 'Unknown')}")
        print(f"\033[1;36mZIP Code:\033[0m        {info.get('zip', 'N/A')}")
        print(f"\033[1;36mLocation:\033[0m        {info.get('lat', 0)}, {info.get('lon', 0)}")
        print(f"\033[1;36mTimezone:\033[0m        {info.get('timezone', 'Unknown')}")
        print(f"\033[1;36mISP:\033[0m             {info.get('isp', 'Unknown')}")
        print(f"\033[1;36mOrganization:\033[0m    {info.get('org', 'Unknown')}")
        print(f"\033[1;36mAS Number:\033[0m       {info.get('as', 'N/A')}")
        
        # Show approximate location on map
        lat = info.get('lat', 0)
        lon = info.get('lon', 0)
        if lat != 0 and lon != 0:
            print(f"\n\033[1;36mGoogle Maps:\033[0m     https://maps.google.com/?q={lat},{lon}")
            print(f"\033[1;36mOpenStreetMap:\033[0m   https://www.openstreetmap.org/?mlat={lat}&mlon={lon}")
        
        print("=" * 70)

class NetworkTools:
    """Cross-platform network tools"""
    
    @staticmethod
    def is_nmap_installed() -> bool:
        """Check if nmap is installed on any platform"""
        return shutil.which('nmap') is not None
    
    @staticmethod
    def is_gpsd_installed() -> bool:
        """Check if gpsd is installed on any platform"""
        return shutil.which('gpsd') is not None
    
    @staticmethod
    def install_nmap_windows():
        """Install nmap on Windows"""
        print("\n\033[1;33mNMAP Installation for Windows:\033[0m")
        print("=" * 70)
        print("Option 1: Download from https://nmap.org/download.html")
        print("Option 2: Install using package manager:")
        print("  - winget: winget install nmap.nmap")
        print("  - choco: choco install nmap")
        print("  - scoop: scoop install nmap")
        print("=" * 70)
    
    @staticmethod
    def install_nmap_macos():
        """Install nmap on macOS"""
        print("\n\033[1;33mNMAP Installation for macOS:\033[0m")
        print("=" * 70)
        print("Option 1: Install via Homebrew:")
        print("  brew install nmap")
        print("\nOption 2: Install via MacPorts:")
        print("  sudo port install nmap")
        print("\nOption 3: Download from https://nmap.org/download.html")
        print("=" * 70)
    
    @staticmethod
    def install_nmap_linux():
        """Install nmap on Linux"""
        print("\n\033[1;33mNMAP Installation for Linux:\033[0m")
        print("=" * 70)
        print("Use your system's package manager:")
        print("  Debian/Ubuntu: sudo apt install nmap")
        print("  Fedora/RHEL: sudo dnf install nmap")
        print("  Arch: sudo pacman -S nmap")
        print("  openSUSE: sudo zypper install nmap")
        print("=" * 70)
    
    @staticmethod
    def install_gpsd_windows():
        """Install GPSD on Windows"""
        print("\n\033[1;33mGPSD Installation for Windows:\033[0m")
        print("=" * 70)
        print("GPSD is primarily a Unix/Linux tool.")
        print("For Windows alternatives:")
        print("1. GPSGate: https://www.gpsgate.com/")
        print("2. Franson GPS: https://www.franson.com/gpsgate/")
        print("3. Use WSL (Windows Subsystem for Linux)")
        print("=" * 70)
    
    @staticmethod
    def install_gpsd_macos():
        """Install GPSD on macOS"""
        print("\n\033[1;33mGPSD Installation for macOS:\033[0m")
        print("=" * 70)
        print("Option 1: Install via Homebrew:")
        print("  brew install gpsd")
        print("\nOption 2: Install via MacPorts:")
        print("  sudo port install gpsd")
        print("\nNote: May require external GPS device")
        print("=" * 70)
    
    @staticmethod
    def install_gpsd_linux():
        """Install GPSD on Linux"""
        print("\n\033[1;33mGPSD Installation for Linux:\033[0m")
        print("=" * 70)
        print("Use your system's package manager:")
        print("  Debian/Ubuntu: sudo apt install gpsd gpsd-clients")
        print("  Fedora/RHEL: sudo dnf install gpsd gpsd-clients")
        print("  Arch: sudo pacman -S gpsd")
        print("  openSUSE: sudo zypper install gpsd")
        print("\nNote: May require external GPS device")
        print("=" * 70)

class CrossPlatformInstaller:
    def __init__(self):
        self.prefix = "ermidas"
        self.installed_tools = self.detect_installed_tools()
        self.print_banner()
        self.system_info = SystemInfo.get_info()
        self.ip_tracker = IPGeolocator()
        self.main_menu()
    
    def print_banner(self):
        """Print the ASCII banner in red"""
        print("\033[1;31m")  # Bright red color
        print(BANNER)
        print("\033[0m")  # Reset color
        print("=" * 70)
        print("\033[1;32mERMIDAS Cross-Platform Tool Suite\033[0m")
        print("=" * 70)
        print()
    
    def print_credits(self):
        """Print the credits banner in red"""
        self.clear_screen()
        print("\033[1;31m")  # Bright red color
        print(CREDITS_BANNER)
        print("\033[0m")  # Reset color
        print("=" * 70)
        print("\033[1;33mCREDITS\033[0m")
        print("=" * 70)
        print("\033[1;36mDeveloper:\033[0m ERMIDAS Tool Suite")
        print("\033[1;36mVersion:\033[0m 3.0.0")
        print("\033[1;36mPlatform:\033[0m Cross-Platform (Windows, macOS, Linux)")
        print("\033[1;36mDescription:\033[0m Professional Tool Suite with IP Geolocation")
        print()
        print("\033[1;32mFeatures:\033[0m")
        print("  • Network Tools (NMAP)")
        print("  • GPS Tools (GPSD)")
        print("  • IP Geolocation Tracker")
        print("  • System Information")
        print("=" * 70)
        input("\nPress Enter to return to main menu...")
    
    def clear_screen(self):
        """Clear screen for all platforms"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def detect_installed_tools(self) -> Dict:
        """Detect which tools are installed on the system"""
        tools = {
            'nmap': NetworkTools.is_nmap_installed(),
            'gpsd': NetworkTools.is_gpsd_installed(),
        }
        return tools
    
    def run_command(self, command: str):
        """Execute a command and show output"""
        self.clear_screen()
        print(f"\033[1;31m{self.prefix}\033[0m \033[1;33mExecuting command...\033[0m")
        print("=" * 70)
        print(f"\033[1;36mCommand: {command}\033[0m")
        print("-" * 70)
        
        # Run the command
        os.system(command)
        
        print("=" * 70)
        input("\nPress Enter to continue...")
    
    def ip_tracker_interface(self):
        """IP Geolocation Tracker Interface"""
        while True:
            self.clear_screen()
            print("\033[1;31m")  # Red color
            print("=" * 70)
            print(f"{' ' * 20}IP GEOLOCATION TRACKER")
            print("=" * 70)
            print("\033[0m")  # Reset color
            
            print("\033[1;36mDescription:\033[0m Track IP addresses and get geolocation information")
            print("\033[1;36mPlatform:\033[0m Works on all operating systems")
            print("\033[1;36mAPI:\033[0m Using ip-api.com (free tier)")
            
            print("-" * 70)
            print("\033[1;33mOptions:\033[0m")
            print("\033[1;32m[1] Track your own IP address")
            print("[2] Track specific IP address")
            print("[3] Track domain name")
            print("[4] Show my network info")
            print("[5] About IP tracking")
            print("[0] Back to main menu\033[0m")
            print("=" * 70)
            
            choice = input(f"\n\033[1;31m{self.prefix}/ip-tracker\033[0m > ").strip()
            
            if choice == '0':
                return
            elif choice == '1':
                # Track own IP
                print("\n\033[1;33mGetting your public IP address...\033[0m")
                info = self.ip_tracker.get_ip_info("")
                self.ip_tracker.display_ip_info(info)
                input("\nPress Enter to continue...")
                
            elif choice == '2':
                # Track specific IP
                print("\n\033[1;33mEnter IP address to track:\033[0m")
                ip_address = input("IP: ").strip()
                
                if ip_address:
                    # Validate IP format
                    ip_pattern = r'^\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}$'
                    
                    if re.match(ip_pattern, ip_address):
                        print(f"\n\033[1;33mTracking IP: {ip_address}\033[0m")
                        print("Fetching geolocation data...")
                        info = self.ip_tracker.get_ip_info(ip_address)
                        self.ip_tracker.display_ip_info(info)
                    else:
                        print(f"\n\033[1;31mInvalid IP address format: {ip_address}\033[0m")
                        print("Please use format: 192.168.1.1")
                else:
                    print("\n\033[1;31mNo IP address entered!\033[0m")
                
                input("\nPress Enter to continue...")
                
            elif choice == '3':
                # Track domain
                print("\n\033[1;33mEnter domain name to track:\033[0m")
                domain = input("Domain (e.g., google.com): ").strip()
                
                if domain:
                    print(f"\n\033[1;33mResolving domain: {domain}\033[0m")
                    
                    # Try to resolve domain to IP
                    try:
                        ip_address = socket.gethostbyname(domain)
                        print(f"Resolved to IP: {ip_address}")
                        
                        print("\nFetching geolocation data...")
                        info = self.ip_tracker.get_ip_info(ip_address)
                        self.ip_tracker.display_ip_info(info)
                    except socket.gaierror:
                        print(f"\n\033[1;31mCould not resolve domain: {domain}\033[0m")
                    except Exception as e:
                        print(f"\n\033[1;31mError: {e}\033[0m")
                else:
                    print("\n\033[1;31mNo domain entered!\033[0m")
                
                input("\nPress Enter to continue...")
                
            elif choice == '4':
                # Show network info
                self.show_network_info()
                
            elif choice == '5':
                # About IP tracking
                self.show_ip_tracking_info()
                
            else:
                print("\n\033[1;31mInvalid choice!\033[0m")
                time.sleep(1)
    
    def show_network_info(self):
        """Show network information for current system"""
        self.clear_screen()
        print("\033[1;31m")  # Red color
        print("=" * 70)
        print(f"{' ' * 20}NETWORK INFORMATION")
        print("=" * 70)
        print("\033[0m")  # Reset color
        
        print("\033[1;36mSystem Network Details:\033[0m")
        print("-" * 70)
        
        try:
            # Get hostname
            hostname = socket.gethostname()
            print(f"Hostname: {hostname}")
            
            # Try to get IP info
            print("\n\033[1;33mGetting public IP information...\033[0m")
            info = self.ip_tracker.get_ip_info("")
            
            if 'error' not in info:
                print(f"Public IP: {info.get('ip', 'Unknown')}")
                print(f"Location: {info.get('city', 'Unknown')}, {info.get('country', 'Unknown')}")
                print(f"ISP: {info.get('isp', 'Unknown')}")
            else:
                print(f"Could not get public IP: {info['error']}")
            
            # Platform-specific network info
            system = self.system_info['system']
            if system == "Windows":
                print("\n\033[1;33mWindows Network Commands:\033[0m")
                print("  ipconfig /all - Show all network info")
                print("  netstat -an  - Show active connections")
                print("  ping google.com - Test connectivity")
                
            elif system == "Darwin":  # macOS
                print("\n\033[1;33mmacOS Network Commands:\033[0m")
                print("  ifconfig - Show network interfaces")
                print("  networksetup - Network configuration")
                print("  ping google.com - Test connectivity")
                
            elif system == "Linux":
                print("\n\033[1;33mLinux Network Commands:\033[0m")
                print("  ifconfig or ip addr - Show network interfaces")
                print("  netstat -tulpn  - Show active connections")
                print("  ping google.com - Test connectivity")
                
        except Exception as e:
            print(f"\n\033[1;31mError getting network info: {e}\033[0m")
        
        print("-" * 70)
        print("\033[1;33mQuick Network Test:\033[0m")
        test_cmd = "ping -c 2 google.com" if system != "Windows" else "ping -n 2 google.com"
        print(f"  {test_cmd}")
        
        print("=" * 70)
        input("\nPress Enter to continue...")
    
    def show_ip_tracking_info(self):
        """Show about IP tracking"""
        self.clear_screen()
        print(f"\033[1;31m{self.prefix}\033[0m \033[1;33mAbout IP Geolocation Tracking:\033[0m")
        print("=" * 70)
        
        about_text = """
IP Geolocation Tracking - Cross-Platform
=========================================

How It Works:
• The tool queries public geolocation databases
• IP addresses are mapped to geographic locations
• Data comes from various sources (ISPs, registries)
• Uses free API from ip-api.com

Works On All Platforms:
• Windows 7/8/10/11
• macOS 10.9+
• Linux (all distributions)
• Any system with Python 3.6+

Data Provided:
• Country, region, and city
• Geographic coordinates (latitude/longitude)
• Timezone information
• ISP and organization details
• AS (Autonomous System) number

Privacy & Legal:
• Only public IP addresses can be tracked
• Personal information is NOT revealed
• Respect others' privacy
• Use for educational/legitimate purposes only
"""
        
        print(about_text)
        print("=" * 70)
        input("\nPress Enter to return...")
    
    def nmap_interface(self):
        """NMAP tool interface for all platforms"""
        while True:
            self.clear_screen()
            print("\033[1;31m")  # Red color
            print("=" * 70)
            print(f"{' ' * 28}NMAP INTERFACE")
            print("=" * 70)
            print("\033[0m")  # Reset color
            
            # Check if nmap is installed
            nmap_installed = self.installed_tools.get('nmap', False)
            
            print("\033[1;36mDescription:\033[0m Network exploration and security auditing tool")
            print("\033[1;36mStatus:\033[0m ", end="")
            if nmap_installed:
                print("\033[1;32mINSTALLED\033[0m")
                print("\033[1;36mVersion:\033[0m ", end="")
                os.system("nmap --version 2>/dev/null | head -1 || echo 'Version info not available'")
            else:
                print("\033[1;31mNOT INSTALLED\033[0m")
                print("\033[1;33mTo install NMAP on your system:\033[0m")
                system = self.system_info['system']
                if system == "Windows":
                    print("  Run: winget install nmap.nmap")
                    print("  Or download from: https://nmap.org/download.html")
                elif system == "Darwin":
                    print("  Run: brew install nmap")
                elif system == "Linux":
                    print("  Run: sudo apt install nmap   (Debian/Ubuntu)")
                    print("        sudo dnf install nmap   (Fedora/RHEL)")
            
            print("-" * 70)
            print("\033[1;33mOptions:\033[0m")
            if nmap_installed:
                print("\033[1;32m[1] Basic scan (localhost)")
                print("[2] Ping scan (network discovery)")
                print("[3] Port scan (common ports)")
                print("[4] Service version detection")
                print("[5] OS detection")
                print("[6] Aggressive scan")
                print("[7] Custom scan")
            print("[8] Installation instructions")
            print("[9] Show help")
            print("[0] Back to main menu\033[0m")
            print("=" * 70)
            
            choice = input(f"\n\033[1;31m{self.prefix}/nmap\033[0m > ").strip()
            
            if choice == '0':
                return
            elif choice == '8':
                self.show_nmap_installation()
            elif choice == '9':
                self.show_nmap_help()
            elif nmap_installed:
                if choice == '1':
                    target = input("Enter target (default: localhost): ").strip() or "localhost"
                    self.run_command(f"nmap {target}")
                elif choice == '2':
                    network = input("Enter network (e.g., 192.168.1.0/24): ").strip() or "192.168.1.0/24"
                    self.run_command(f"nmap -sn {network}")
                elif choice == '3':
                    target = input("Enter target: ").strip() or "localhost"
                    self.run_command(f"nmap -p 1-1000 {target}")
                elif choice == '4':
                    target = input("Enter target: ").strip() or "localhost"
                    self.run_command(f"nmap -sV {target}")
                elif choice == '5':
                    target = input("Enter target: ").strip() or "localhost"
                    self.run_command(f"nmap -O {target}")
                elif choice == '6':
                    target = input("Enter target: ").strip() or "localhost"
                    self.run_command(f"nmap -A {target}")
                elif choice == '7':
                    print("\n\033[1;33mCustom NMAP command:\033[0m")
                    custom_cmd = input("Enter nmap command (without 'nmap' prefix): ").strip()
                    if custom_cmd:
                        self.run_command(f"nmap {custom_cmd}")
                    else:
                        print("\033[1;31mNo command entered!\033[0m")
                        time.sleep(1)
                else:
                    print("\n\033[1;31mInvalid choice!\033[0m")
                    time.sleep(1)
            else:
                print("\n\033[1;31mNMAP is not installed!\033[0m")
                print("Please install NMAP first using option [8].")
                time.sleep(2)
    
    def show_nmap_installation(self):
        """Show NMAP installation instructions for current platform"""
        self.clear_screen()
        print("\033[1;31m")  # Red color
        print("=" * 70)
        print(f"{' ' * 20}NMAP INSTALLATION GUIDE")
        print("=" * 70)
        print("\033[0m")  # Reset color
        
        system = self.system_info['system']
        
        if system == "Windows":
            NetworkTools.install_nmap_windows()
        elif system == "Darwin":
            NetworkTools.install_nmap_macos()
        elif system == "Linux":
            NetworkTools.install_nmap_linux()
        else:
            print("\n\033[1;33mNMAP Installation:\033[0m")
            print("=" * 70)
            print("Download NMAP from: https://nmap.org/download.html")
            print("Follow platform-specific instructions on the website.")
            print("=" * 70)
        
        input("\nPress Enter to continue...")
    
    def show_nmap_help(self):
        """Show NMAP help information"""
        self.clear_screen()
        print(f"\033[1;31m{self.prefix}\033[0m \033[1;33mNMAP Help:\033[0m")
        print("=" * 70)
        
        help_text = """
NMAP - Network Mapper
=====================

Nmap is a network exploration and security auditing tool.

COMMON SCANS:
  Basic scan: nmap [target]
  Ping scan: nmap -sn [network]
  Port scan: nmap -p [ports] [target]
  Service detection: nmap -sV [target]
  OS detection: nmap -O [target]

EXAMPLES:
  nmap 192.168.1.1
  nmap -A 192.168.1.1
  nmap -p 22,80,443 google.com
  nmap -sV -sC 192.168.1.0/24

PLATFORM SUPPORT:
• Windows: Install via winget/choco/scoop or download installer
• macOS: Install via Homebrew or MacPorts
• Linux: Use system package manager (apt, dnf, pacman, etc.)

WEBSITE: https://nmap.org
DOCUMENTATION: https://nmap.org/docs.html
"""
        
        print(help_text)
        print("=" * 70)
        input("\nPress Enter to return...")
    
    def gpsd_interface(self):
        """GPSD tool interface for all platforms"""
        while True:
            self.clear_screen()
            print("\033[1;31m")  # Red color
            print("=" * 70)
            print(f"{' ' * 28}GPSD INTERFACE")
            print("=" * 70)
            print("\033[0m")  # Reset color
            
            # Check if gpsd is installed
            gpsd_installed = self.installed_tools.get('gpsd', False)
            
            print("\033[1;36mDescription:\033[0m GPS service daemon and tools")
            print("\033[1;36mStatus:\033[0m ", end="")
            if gpsd_installed:
                print("\033[1;32mINSTALLED\033[0m")
                print("\033[1;36mNote:\033[0m Requires GPS hardware device")
            else:
                print("\033[1;31mNOT INSTALLED\033[0m")
                print("\033[1;33mGPSD is primarily for Unix/Linux systems\033[0m")
                print("\033[1;33mWindows users may need alternatives\033[0m")
            
            print("-" * 70)
            print("\033[1;33mOptions:\033[0m")
            if gpsd_installed:
                print("\033[1;32m[1] Check GPSD status")
                print("[2] Start GPSD service")
                print("[3] Run cgps (console GPS viewer)")
                print("[4] Run gpsmon (monitor)")
                print("[5] List GPS devices")
            print("[6] Installation instructions")
            print("[7] Show help")
            print("[0] Back to main menu\033[0m")
            print("=" * 70)
            
            choice = input(f"\n\033[1;31m{self.prefix}/gpsd\033[0m > ").strip()
            
            if choice == '0':
                return
            elif choice == '6':
                self.show_gpsd_installation()
            elif choice == '7':
                self.show_gpsd_help()
            elif gpsd_installed:
                if choice == '1':
                    system = self.system_info['system']
                    if system == "Linux":
                        self.run_command("systemctl status gpsd")
                    else:
                        self.run_command("gpsd --version")
                elif choice == '2':
                    print("\n\033[1;33mNote: GPSD requires GPS hardware\033[0m")
                    device = input("Enter GPS device (e.g., /dev/ttyUSB0) or press Enter to skip: ").strip()
                    if device:
                        self.run_command(f"sudo gpsd {device}")
                    else:
                        print("\033[1;31mNo device specified.\033[0m")
                        time.sleep(1)
                elif choice == '3':
                    self.run_command("cgps -s")
                elif choice == '4':
                    self.run_command("gpsmon")
                elif choice == '5':
                    if self.system_info['system'] == "Linux":
                        self.run_command("ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null || echo 'No GPS devices found'")
                    else:
                        print("\n\033[1;33mGPS device detection:\033[0m")
                        print("Windows: Check Device Manager for COM ports")
                        print("macOS: Check /dev/ for tty.* devices")
                        print("Linux: Check /dev/ttyUSB* or /dev/ttyACM*")
                        input("\nPress Enter to continue...")
                else:
                    print("\n\033[1;31mInvalid choice!\033[0m")
                    time.sleep(1)
            else:
                print("\n\033[1;31mGPSD is not installed!\033[0m")
                print("Please check installation instructions using option [6].")
                time.sleep(2)
    
    def show_gpsd_installation(self):
        """Show GPSD installation instructions for current platform"""
        self.clear_screen()
        print("\033[1;31m")  # Red color
        print("=" * 70)
        print(f"{' ' * 20}GPSD INSTALLATION GUIDE")
        print("=" * 70)
        print("\033[0m")  # Reset color
        
        system = self.system_info['system']
        
        if system == "Windows":
            NetworkTools.install_gpsd_windows()
        elif system == "Darwin":
            NetworkTools.install_gpsd_macos()
        elif system == "Linux":
            NetworkTools.install_gpsd_linux()
        else:
            print("\n\033[1;33mGPSD Installation:\033[0m")
            print("=" * 70)
            print("GPSD is primarily for Unix/Linux systems.")
            print("For other platforms, consider GPS alternatives.")
            print("Website: http://www.catb.org/gpsd/")
            print("=" * 70)
        
        input("\nPress Enter to continue...")
    
    def show_gpsd_help(self):
        """Show GPSD help information"""
        self.clear_screen()
        print(f"\033[1;31m{self.prefix}\033[0m \033[1;33mGPSD Help:\033[0m")
        print("=" * 70)
        
        help_text = """
GPSD - GPS Service Daemon
=========================

GPSD is a service daemon that monitors GPS receivers.

PLATFORM SUPPORT:
• Linux: Native support (apt/dnf/pacman install)
• macOS: Available via Homebrew/MacPorts
• Windows: Limited support (use WSL or alternatives)

REQUIREMENTS:
• GPS hardware device (USB, serial, Bluetooth)
• Appropriate device drivers

COMMON COMMANDS:
  gpsd [device]        - Start daemon with GPS device
  cgps                 - Console GPS data viewer
  gpsmon               - Real-time GPS monitor
  gpsctl               - GPS device control

SERVICE MANAGEMENT (Linux):
  sudo systemctl start gpsd
  sudo systemctl stop gpsd
  sudo systemctl status gpsd

WEBSITE: http://www.catb.org/gpsd/
"""
        
        print(help_text)
        print("=" * 70)
        input("\nPress Enter to return...")
    
    def show_system_info(self):
        """Show detailed system information"""
        self.clear_screen()
        print("\033[1;31m")  # Red color
        print("=" * 70)
        print(f"{' ' * 20}SYSTEM INFORMATION")
        print("=" * 70)
        print("\033[0m")  # Reset color
        
        info = self.system_info
        
        print("\033[1;36mBasic Information:\033[0m")
        print(f"  Operating System: {info.get('distro_name', info['system'])}")
        print(f"  System: {info['system']} {info['release']}")
        print(f"  Version: {info['version']}")
        print(f"  Machine: {info['machine']}")
        print(f"  Processor: {info['processor']}")
        print(f"  Platform: {info['platform']}")
        print(f"  Python: {info['python_version']}")
        
        print("\n\033[1;36mPackage Managers Available:\033[0m")
        managers = info.get('package_managers', [])
        if managers:
            print(f"  {', '.join(managers)}")
        else:
            print("  None detected")
        
        print("\n\033[1;36mInstalled Tools:\033[0m")
        print(f"  NMAP: {'✓ Installed' if self.installed_tools.get('nmap') else '✗ Not installed'}")
        print(f"  GPSD: {'✓ Installed' if self.installed_tools.get('gpsd') else '✗ Not installed'}")
        
        print("\n\033[1;36mQuick System Commands:\033[0m")
        system = info['system']
        if system == "Windows":
            print("  systeminfo - Detailed system information")
            print("  wmic os get caption - OS version")
            print("  wmic cpu get name - CPU information")
        elif system == "Darwin":
            print("  system_profiler SPSoftwareDataType - OS info")
            print("  sysctl -n machdep.cpu.brand_string - CPU info")
        elif system == "Linux":
            print("  uname -a - Kernel info")
            print("  lsb_release -a - Distribution info")
            print("  lscpu - CPU information")
        
        print("\n" + "=" * 70)
        input("\nPress Enter to continue...")
    
    def main_menu(self):
        """Display the main menu"""
        while True:
            self.clear_screen()
            print("\033[1;31m")  # Red color
            print(BANNER)
            print("\033[0m")  # Reset color
            print("=" * 70)
            print("\033[1;32mERMIDAS Cross-Platform Tool Suite\033[0m")
            print("=" * 70)
            
            # Display system info
            print(f"\033[1;36mPlatform:\033[0m {self.system_info.get('distro_name', self.system_info['system'])}")
            print(f"\033[1;36mTools:\033[0m NMAP: {'✓' if self.installed_tools.get('nmap') else '✗'}, "
                  f"GPSD: {'✓' if self.installed_tools.get('gpsd') else '✗'}")
            print()
            
            # Display menu options
            print("\033[1;33mMAIN MENU\033[0m")
            print("=" * 70)
            print("\033[1;32m[1] IP Geolocation Tracker")
            print("   Track IP addresses and locations")
            print()
            print("\033[1;32m[2] NMAP Interface")
            print("   Network scanning and security tools")
            print()
            print("\033[1;32m[3] GPSD Interface")
            print("   GPS device management and tools")
            print()
            print("\033[1;32m[4] System Information")
            print("   Show detailed system info")
            print()
            print("\033[1;32m[5] Credits")
            print("   Show developer credits and information")
            print()
            print("\033[1;32m[6] Exit")
            print("   Close the application")
            print("=" * 70)
            
            choice = input("\nEnter your choice (1-6): ").strip()
            
            if choice == '1':
                self.ip_tracker_interface()
            elif choice == '2':
                self.nmap_interface()
            elif choice == '3':
                self.gpsd_interface()
            elif choice == '4':
                self.show_system_info()
            elif choice == '5':
                self.print_credits()
            elif choice == '6':
                print("\n\033[1;36mThank you for using ERMIDAS. Goodbye!\033[0m")
                time.sleep(1)
                sys.exit(0)
            else:
                print("\n\033[1;31mInvalid choice! Please enter 1-6.\033[0m")
                time.sleep(2)

def main():
    """Main function"""
    # Check Python version
    if sys.version_info < (3, 6):
        print("\033[1;31mError: Python 3.6 or higher is required!\033[0m")
        sys.exit(1)
    
    # Check for internet connection (for IP tracker)
    try:
        urllib.request.urlopen('https://api.ipify.org', timeout=3)
    except:
        print("\033[1;33mWarning: No internet connection detected. IP tracking may not work.\033[0m")
        time.sleep(1)
    
    # Run the application
    try:
        app = CrossPlatformInstaller()
    except KeyboardInterrupt:
        print("\n\n\033[1;33mApplication cancelled by user.\033[0m")
        sys.exit(0)
    except Exception as e:
        print(f"\n\033[1;31mError: {e}\033[0m")
        sys.exit(1)

if __name__ == "__main__":
    main()
