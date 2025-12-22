# === Nerd Engine WSL Presetup (Windows Only) ===
# For: Windows users preparing WSL2/Ubuntu before running setup.py.

import os
import sys
import subprocess
import platform
import datetime
import re
from pathlib import Path

# ------------------------------------------------------------------------------------
# Windows WSL2 Setup Script
# 
# This script is specifically for Windows users to set up WSL2 and Ubuntu
# BEFORE running setup.py. This ensures that setup.py can assume WSL2 is
# already configured and ready to use.
#
# Run this script FIRST on Windows, then proceed with setup.py
# ------------------------------------------------------------------------------------

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    RESET = '\033[0m'
    BOLD = '\033[1m'

def strip_ansi(text):
    ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
    return ansi_escape.sub('', text)

class Logger:
    def __init__(self, log_file_path):
        self.log_file = open(log_file_path, "w", encoding='utf-8')
        self.log_file.write(f"WSL Setup Log - Started at {datetime.datetime.now()}\n")
        self.log_file.write("="*50 + "\n")
        
    def log(self, text, color=None, end='\n'):
        # Print to console
        if color and platform.system() != "Windows":
             print(f"{color}{text}{Colors.RESET}", end=end)
        else:
             print(text, end=end)

        # Write to file
        clean_text = strip_ansi(text)
        if end == '\n':
             timestamp = datetime.datetime.now().strftime("[%H:%M:%S] ")
             self.log_file.write(f"{timestamp}{clean_text}\n")
        else:
             self.log_file.write(clean_text)
        self.log_file.flush()
    
    def raw_log(self, text):
        clean_text = strip_ansi(text)
        self.log_file.write(clean_text)
        self.log_file.flush()

    def close(self):
        self.log_file.write("\n" + "="*50 + "\n")
        self.log_file.write(f"WSL Setup Log - Finished at {datetime.datetime.now()}\n")
        self.log_file.close()

def check_wsl_catastrophic_failure(logger, distro="Ubuntu"):
    """Check if WSL is experiencing catastrophic failure errors."""
    try:
        result = subprocess.run(
            ["wsl", "-d", distro, "echo", "test"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        # Check for catastrophic failure error messages
        error_output = result.stderr.lower() if result.stderr else ""
        stdout_output = result.stdout.lower() if result.stdout else ""
        combined_output = error_output + stdout_output
        
        if ("catastrophic failure" in combined_output or 
            "e_unexpected" in combined_output or
            "wsl/service" in combined_output):
            return True
        
        # Also check return code - catastrophic failures often return non-zero
        if result.returncode != 0 and ("catastrophic" in combined_output or "unexpected" in combined_output):
            return True
            
        return False
    except Exception:
        # If we can't even run the command, it might be a catastrophic failure
        return True

def check_ubuntu_setup_complete(logger, distro="Ubuntu"):
    """Check if Ubuntu WSL has completed initial user setup."""
    try:
        # First check for catastrophic failure
        if check_wsl_catastrophic_failure(logger, distro):
            logger.log("❌ WSL is experiencing a catastrophic failure error.", Colors.RED)
            logger.log("", Colors.RESET)
            logger.log("📋 This usually means Ubuntu needs to be unregistered and reinstalled:", Colors.CYAN)
            logger.log("", Colors.RESET)
            logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
            logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
            logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
            logger.log("   4. Run this script again", Colors.YELLOW)
            logger.log("", Colors.RESET)
            return False
        
        result = subprocess.run(
            ["wsl", "-d", distro, "whoami"],
            capture_output=True,
            text=True,
            timeout=10
        )
        
        # Check stderr for catastrophic failure messages
        error_output = result.stderr.lower() if result.stderr else ""
        if "catastrophic failure" in error_output or "e_unexpected" in error_output:
            logger.log("❌ WSL is experiencing a catastrophic failure error.", Colors.RED)
            logger.log("", Colors.RESET)
            logger.log("📋 This usually means Ubuntu needs to be unregistered and reinstalled:", Colors.CYAN)
            logger.log("", Colors.RESET)
            logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
            logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
            logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
            logger.log("   4. Run this script again", Colors.YELLOW)
            logger.log("", Colors.RESET)
            return False
        
        if result.returncode == 0 and result.stdout.strip():
            username = result.stdout.strip()
            logger.log(f"✅ Ubuntu setup complete (user: {username})", Colors.GREEN)
            return True
        else:
            logger.log("⚠️ Ubuntu appears to be installed but user setup may be incomplete", Colors.YELLOW)
            return False
    except subprocess.TimeoutExpired:
        logger.log("⏱️ Ubuntu is responding slowly. It may be waiting for initial setup.", Colors.YELLOW)
        return False
    except Exception as e:
        error_str = str(e).lower()
        # Check if the exception message contains catastrophic failure indicators
        if "catastrophic" in error_str or "e_unexpected" in error_str:
            logger.log("❌ WSL is experiencing a catastrophic failure error.", Colors.RED)
            logger.log("", Colors.RESET)
            logger.log("📋 This usually means Ubuntu needs to be unregistered and reinstalled:", Colors.CYAN)
            logger.log("", Colors.RESET)
            logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
            logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
            logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
            logger.log("   4. Run this script again", Colors.YELLOW)
            logger.log("", Colors.RESET)
            return False
        logger.log(f"⚠️ Could not verify Ubuntu setup: {e}", Colors.YELLOW)
        return False

def check_wsl_installed(logger):
    """Check if WSL2 is installed and available."""
    try:
        result = subprocess.run(
            ["wsl", "--status"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            logger.log("✅ WSL is installed", Colors.GREEN)
            
            # Check for Ubuntu distribution
            list_result = subprocess.run(
                ["wsl", "--list", "--verbose"],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # Check WSL version
            if "2" in list_result.stdout or "VERSION" in list_result.stdout:
                logger.log("✅ WSL2 is configured", Colors.GREEN)
            else:
                logger.log("⚠️ WSL1 detected. Upgrading to WSL2...", Colors.YELLOW)
                try:
                    subprocess.run(
                        ["wsl", "--set-default-version", "2"],
                        capture_output=True,
                        timeout=10
                    )
                    logger.log("✅ Set WSL2 as default version", Colors.GREEN)
                except Exception as e:
                    logger.log(f"⚠️ Could not set WSL2 as default: {e}", Colors.YELLOW)
            
            if "Ubuntu" in list_result.stdout or "ubuntu" in list_result.stdout.lower():
                logger.log("✅ Ubuntu distribution found", Colors.GREEN)
                
                # Check if Ubuntu setup is complete
                if check_ubuntu_setup_complete(logger):
                    return True, "Ubuntu", True  # (wsl_installed, distro, ready)
                else:
                    return True, "Ubuntu", False  # Installed but not ready
            else:
                logger.log("⚠️ Ubuntu distribution not found", Colors.YELLOW)
                return True, None, False  # WSL installed but no Ubuntu
        return False, None, False
    except FileNotFoundError:
        logger.log("❌ WSL is not installed", Colors.RED)
        return False, None, False
    except Exception as e:
        logger.log(f"⚠️ Error checking WSL: {e}", Colors.YELLOW)
        return False, None, False

def install_wsl2(logger):
    """Install WSL2 and Ubuntu on Windows."""
    logger.log("", Colors.RESET)
    logger.log("=" * 60, Colors.BLUE)
    logger.log("🔧 Installing WSL2 and Ubuntu", Colors.BLUE)
    logger.log("=" * 60, Colors.BLUE)
    logger.log("", Colors.RESET)
    
    logger.log("📥 This will install WSL2 and Ubuntu. This may take 5-10 minutes.", Colors.YELLOW)
    logger.log("   You may be prompted for administrator privileges.", Colors.CYAN)
    logger.log("", Colors.RESET)
    
    try:
        # Step 1: Enable WSL feature
        logger.log("Step 1/4: Enabling WSL feature...", Colors.BLUE)
        try:
            result = subprocess.run(
                ["dism.exe", "/online", "/enable-feature", "/featurename:Microsoft-Windows-Subsystem-Linux", "/all", "/norestart"],
                capture_output=True,
                text=True,
                timeout=60
            )
            if result.returncode == 0:
                logger.log("✅ WSL feature enabled", Colors.GREEN)
            else:
                logger.log("⚠️ WSL feature may already be enabled or requires admin", Colors.YELLOW)
        except Exception as e:
            logger.log(f"⚠️ Could not enable WSL feature: {e}", Colors.YELLOW)
            logger.log("   You may need to run this script as Administrator", Colors.CYAN)
        
        # Step 2: Enable Virtual Machine Platform
        logger.log("", Colors.RESET)
        logger.log("Step 2/4: Enabling Virtual Machine Platform...", Colors.BLUE)
        try:
            result = subprocess.run(
                ["dism.exe", "/online", "/enable-feature", "/featurename:VirtualMachinePlatform", "/all", "/norestart"],
                capture_output=True,
                text=True,
                timeout=60
            )
            if result.returncode == 0:
                logger.log("✅ Virtual Machine Platform enabled", Colors.GREEN)
            else:
                logger.log("⚠️ Virtual Machine Platform may already be enabled", Colors.YELLOW)
        except Exception as e:
            logger.log(f"⚠️ Could not enable Virtual Machine Platform: {e}", Colors.YELLOW)
        
        # Step 3: Set WSL2 as default
        logger.log("", Colors.RESET)
        logger.log("Step 3/4: Setting WSL2 as default version...", Colors.BLUE)
        try:
            result = subprocess.run(
                ["wsl", "--set-default-version", "2"],
                capture_output=True,
                text=True,
                timeout=30
            )
            if result.returncode == 0:
                logger.log("✅ WSL2 set as default version", Colors.GREEN)
            else:
                logger.log("⚠️ Could not set WSL2 as default (may need restart)", Colors.YELLOW)
        except Exception as e:
            logger.log(f"⚠️ Could not set WSL2 as default: {e}", Colors.YELLOW)
        
        # Step 4: Install WSL2 and Ubuntu
        logger.log("", Colors.RESET)
        logger.log("Step 4/4: Installing WSL2 and Ubuntu...", Colors.BLUE)
        logger.log("   This will download Ubuntu (~200MB) and may take several minutes.", Colors.CYAN)
        
        try:
            result = subprocess.run(
                ["wsl", "--install", "-d", "Ubuntu"],
                capture_output=True,
                text=True,
                timeout=600  # 10 minutes timeout
            )
            
            if result.returncode == 0:
                logger.log("✅ WSL2 and Ubuntu installed successfully!", Colors.GREEN)
                logger.log("", Colors.RESET)
                logger.log("⚠️ IMPORTANT: A restart may be required.", Colors.YELLOW)
                logger.log("   After restart, Ubuntu will be available.", Colors.CYAN)
                logger.log("   Then run this script again to complete setup.", Colors.CYAN)
                return True
            else:
                logger.log("⚠️ Installation command completed with warnings", Colors.YELLOW)
                logger.log("   Check the output above for details.", Colors.CYAN)
                if "restart" in result.stdout.lower() or "restart" in result.stderr.lower():
                    logger.log("", Colors.RESET)
                    logger.log("🔄 RESTART REQUIRED", Colors.BOLD + Colors.YELLOW)
                    logger.log("   Please restart your computer and run this script again.", Colors.CYAN)
                return False
        except subprocess.TimeoutExpired:
            logger.log("⏱️ Installation is taking longer than expected.", Colors.YELLOW)
            logger.log("   This is normal. Please wait for it to complete.", Colors.CYAN)
            return False
        except Exception as e:
            logger.log(f"❌ Error during installation: {e}", Colors.RED)
            logger.log("", Colors.RESET)
            logger.log("💡 Manual Installation Steps:", Colors.CYAN)
            logger.log("   1. Open PowerShell as Administrator", Colors.YELLOW)
            logger.log("   2. Run: wsl --install", Colors.YELLOW)
            logger.log("   3. Restart your computer", Colors.YELLOW)
            logger.log("   4. After restart, Ubuntu will launch automatically", Colors.YELLOW)
            logger.log("   5. Set up your Ubuntu username and password", Colors.YELLOW)
            logger.log("   6. Run this script again", Colors.YELLOW)
            return False
            
    except Exception as e:
        logger.log(f"❌ Failed to install WSL2: {e}", Colors.RED)
        return False

def prompt_ubuntu_setup(logger):
    """Prompt user to complete Ubuntu initial setup."""
    logger.log("", Colors.RESET)
    logger.log("=" * 60, Colors.BLUE)
    logger.log("📋 Ubuntu Initial Setup Required", Colors.BLUE)
    logger.log("=" * 60, Colors.BLUE)
    logger.log("", Colors.RESET)
    logger.log("Ubuntu is installed but needs initial user configuration.", Colors.YELLOW)
    logger.log("", Colors.RESET)
    logger.log("Please follow these steps:", Colors.CYAN)
    logger.log("", Colors.RESET)
    logger.log("1️⃣  Launch Ubuntu:", Colors.BLUE)
    logger.log("   • From Start Menu: Search for 'Ubuntu' and click it", Colors.YELLOW)
    logger.log("   • Or run in PowerShell: wsl -d Ubuntu", Colors.YELLOW)
    logger.log("", Colors.RESET)
    logger.log("2️⃣  Create your Ubuntu user account:", Colors.BLUE)
    logger.log("   • Enter your desired username (lowercase, no spaces)", Colors.YELLOW)
    logger.log("   • Enter and confirm your password", Colors.YELLOW)
    logger.log("   • Wait for Ubuntu to finish initializing", Colors.YELLOW)
    logger.log("", Colors.RESET)
    logger.log("3️⃣  Verify setup:", Colors.BLUE)
    logger.log("   • You should see a command prompt like: username@computername:~$", Colors.YELLOW)
    logger.log("   • Type 'exit' to close Ubuntu", Colors.YELLOW)
    logger.log("", Colors.RESET)
    logger.log("4️⃣  Run this script again:", Colors.BLUE)
    logger.log("   python presetup.py", Colors.YELLOW)
    logger.log("", Colors.RESET)
    logger.log("=" * 60, Colors.BLUE)
    logger.log("", Colors.RESET)
    
    response = input("Have you completed the Ubuntu setup? (y/n): ").strip().lower()
    if response == 'y' or response == 'yes':
        # Check again
        if check_ubuntu_setup_complete(logger):
            return True
        else:
            logger.log("⚠️ Ubuntu setup still not complete. Please follow the steps above.", Colors.YELLOW)
            return False
    else:
        logger.log("", Colors.RESET)
        logger.log("Please complete the Ubuntu setup and run this script again.", Colors.CYAN)
        return False

def verify_ubuntu_ready(logger, distro="Ubuntu"):
    """Verify Ubuntu is fully ready and can run commands."""
    logger.log("", Colors.RESET)
    logger.log("🔍 Verifying Ubuntu is ready...", Colors.BLUE)
    
    # Check if we can run basic commands
    try:
        # Test whoami
        result = subprocess.run(
            ["wsl", "-d", distro, "whoami"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            username = result.stdout.strip()
            logger.log(f"✅ Ubuntu user: {username}", Colors.GREEN)
        else:
            logger.log("❌ Cannot verify Ubuntu user", Colors.RED)
            return False
        
        # Test basic command
        result = subprocess.run(
            ["wsl", "-d", distro, "echo", "test"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            logger.log("✅ Ubuntu is responding to commands", Colors.GREEN)
        else:
            logger.log("⚠️ Ubuntu may not be fully ready", Colors.YELLOW)
            return False
        
        # Check if Python3 is available (or can be installed)
        result = subprocess.run(
            ["wsl", "-d", distro, "which", "python3"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            logger.log("✅ Python3 is available in Ubuntu", Colors.GREEN)
        else:
            logger.log("⚠️ Python3 not found (will be installed during setup.py)", Colors.YELLOW)
        
        return True
    except Exception as e:
        logger.log(f"❌ Error verifying Ubuntu: {e}", Colors.RED)
        return False

def main():
    # Check if running on Windows
    if platform.system() != "Windows":
        print("=" * 60)
        print("❌ This script is for Windows only!")
        print("=" * 60)
        print("")
        print("If you're on macOS or Linux, you can run setup.py directly.")
        print("If you're on Windows, please run this script from Windows (not WSL).")
        sys.exit(1)
    
    # Check if already running inside WSL
    if os.environ.get('WSL_DISTRO_NAME'):
        print("=" * 60)
        print("⚠️  You're running this script inside WSL!")
        print("=" * 60)
        print("")
        print("This script should be run from Windows PowerShell or Command Prompt,")
        print("not from inside WSL.")
        print("")
        print("Please:")
        print("1. Exit WSL (type 'exit')")
        print("2. Open PowerShell or Command Prompt")
        print("3. Run: python presetup.py")
        sys.exit(1)
    
    base_dir = Path(__file__).parent.absolute()
    logs_dir = base_dir / "logs" / "setup"
    logs_dir.mkdir(parents=True, exist_ok=True)

    now = datetime.datetime.now()
    day = now.strftime("%d")
    mon = now.strftime("%b")
    year = now.strftime("%Y")
    hour = now.strftime("%I").lstrip("0") or "0"
    minute = now.strftime("%M")
    ampm = now.strftime("%p").lower()
    ts = f"{day}_{mon}_{year}_{hour}_{minute}_{ampm}"
    log_file_path = logs_dir / f"wsl_setup_{ts}.log"
    logger = Logger(log_file_path)
    
    try:
        logger.log("", Colors.RESET)
        logger.log("=" * 60, Colors.BLUE)
        logger.log("🪟 Windows WSL2 Setup Wizard", Colors.BLUE)
        logger.log("=" * 60, Colors.BLUE)
        logger.log("", Colors.RESET)
        logger.log("This script will set up WSL2 and Ubuntu for Windows.", Colors.CYAN)
        logger.log("After this completes, you can run 'python setup.py' to continue.", Colors.CYAN)
        logger.log("", Colors.RESET)
        logger.log(f"📝 Logging to: {log_file_path}", Colors.YELLOW)
        logger.log("", Colors.RESET)

        # Check current WSL status
        logger.log("🔍 Checking WSL2 status...", Colors.BLUE)
        wsl_installed, distro, ready = check_wsl_installed(logger)
        
        # Check for catastrophic failure if Ubuntu is detected
        if wsl_installed and distro == "Ubuntu":
            if check_wsl_catastrophic_failure(logger, distro):
                logger.log("", Colors.RESET)
                logger.log("❌ WSL is experiencing a catastrophic failure error.", Colors.RED)
                logger.log("", Colors.RESET)
                logger.log("📋 This usually means Ubuntu needs to be unregistered and reinstalled.", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log("Would you like to automatically fix this? (y/n): ", Colors.YELLOW)
                response = input().strip().lower()
                if response == 'y' or response == 'yes':
                    logger.log("", Colors.RESET)
                    logger.log("🔧 Attempting to fix WSL...", Colors.BLUE)
                    logger.log("", Colors.RESET)
                    logger.log("Step 1/2: Unregistering Ubuntu...", Colors.CYAN)
                    try:
                        unregister_result = subprocess.run(
                            ["wsl", "--unregister", "Ubuntu"],
                            capture_output=True,
                            text=True,
                            timeout=30
                        )
                        if unregister_result.returncode == 0:
                            logger.log("✅ Ubuntu unregistered successfully", Colors.GREEN)
                        else:
                            logger.log("⚠️ Unregister command completed with warnings", Colors.YELLOW)
                    except Exception as e:
                        logger.log(f"⚠️ Could not unregister Ubuntu: {e}", Colors.YELLOW)
                        logger.log("   Please run manually: wsl --unregister Ubuntu", Colors.CYAN)
                    
                    logger.log("", Colors.RESET)
                    logger.log("Step 2/2: Reinstalling Ubuntu...", Colors.CYAN)
                    logger.log("   This will download Ubuntu (~200MB) and may take several minutes.", Colors.YELLOW)
                    try:
                        install_result = subprocess.run(
                            ["wsl", "--install", "-d", "Ubuntu"],
                            capture_output=True,
                            text=True,
                            timeout=600
                        )
                        if install_result.returncode == 0:
                            logger.log("✅ Ubuntu reinstalled successfully!", Colors.GREEN)
                            logger.log("", Colors.RESET)
                            logger.log("⚠️ IMPORTANT: Ubuntu will launch automatically.", Colors.YELLOW)
                            logger.log("   Please complete the initial setup (username and password).", Colors.CYAN)
                            logger.log("   Then run this script again to verify everything is ready.", Colors.CYAN)
                            logger.log("", Colors.RESET)
                            return
                        else:
                            logger.log("⚠️ Installation may require a restart or manual steps", Colors.YELLOW)
                            logger.log("   Please check the output above for details.", Colors.CYAN)
                    except Exception as e:
                        logger.log(f"❌ Could not reinstall Ubuntu: {e}", Colors.RED)
                        logger.log("   Please run manually: wsl --install -d Ubuntu", Colors.CYAN)
                else:
                    logger.log("", Colors.RESET)
                    logger.log("📋 Manual fix steps:", Colors.CYAN)
                    logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
                    logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
                    logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
                    logger.log("   4. Run this script again", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    sys.exit(1)
        
        if ready and distro == "Ubuntu":
            logger.log("", Colors.RESET)
            logger.log("✅ WSL2 and Ubuntu are already set up and ready!", Colors.GREEN)
            logger.log("", Colors.RESET)
            
            # Verify it's actually ready
            if verify_ubuntu_ready(logger, distro):
                logger.log("", Colors.RESET)
                logger.log("=" * 60, Colors.GREEN)
                logger.log("🎉 Setup Complete!", Colors.GREEN)
                logger.log("=" * 60, Colors.GREEN)
                logger.log("", Colors.RESET)
                logger.log("✅ WSL2 and Ubuntu are ready to use.", Colors.GREEN)
                logger.log("", Colors.RESET)
                logger.log("📋 Next Steps:", Colors.CYAN)
                logger.log("   1. Run: python setup.py", Colors.YELLOW)
                logger.log("   2. The setup script will install Python and dependencies", Colors.CYAN)
                logger.log("   3. Then run: python run.py to start the server", Colors.CYAN)
                logger.log("", Colors.RESET)
                return
            else:
                logger.log("", Colors.RESET)
                logger.log("⚠️ Ubuntu is installed but not fully ready.", Colors.YELLOW)
                logger.log("   Attempting to fix...", Colors.CYAN)
        
        elif wsl_installed and distro == "Ubuntu" and not ready:
            logger.log("", Colors.RESET)
            logger.log("⚠️ Ubuntu is installed but needs initial user setup.", Colors.YELLOW)
            logger.log("", Colors.RESET)
            
            if prompt_ubuntu_setup(logger):
                if verify_ubuntu_ready(logger, distro):
                    logger.log("", Colors.RESET)
                    logger.log("=" * 60, Colors.GREEN)
                    logger.log("🎉 Setup Complete!", Colors.GREEN)
                    logger.log("=" * 60, Colors.GREEN)
                    logger.log("", Colors.RESET)
                    logger.log("✅ WSL2 and Ubuntu are ready to use.", Colors.GREEN)
                    logger.log("", Colors.RESET)
                    logger.log("📋 Next Steps:", Colors.CYAN)
                    logger.log("   1. Run: python setup.py", Colors.YELLOW)
                    logger.log("   2. The setup script will install Python and dependencies", Colors.CYAN)
                    logger.log("   3. Then run: python run.py to start the server", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    return
            else:
                logger.log("", Colors.RESET)
                logger.log("❌ Ubuntu setup is not complete. Please follow the instructions above.", Colors.RED)
                sys.exit(1)
        
        elif wsl_installed and not distro:
            logger.log("", Colors.RESET)
            logger.log("⚠️ WSL is installed but Ubuntu is not found.", Colors.YELLOW)
            logger.log("   Installing Ubuntu...", Colors.CYAN)
            logger.log("", Colors.RESET)
            
            if install_wsl2(logger):
                logger.log("", Colors.RESET)
                logger.log("⚠️ Installation initiated. A restart may be required.", Colors.YELLOW)
                logger.log("   After restart, run this script again to complete setup.", Colors.CYAN)
                sys.exit(0)
            else:
                logger.log("", Colors.RESET)
                logger.log("❌ Failed to install Ubuntu. Please check the errors above.", Colors.RED)
                sys.exit(1)
        
        else:
            logger.log("", Colors.RESET)
            logger.log("❌ WSL2 is not installed.", Colors.RED)
            logger.log("", Colors.RESET)
            
            response = input("Would you like to install WSL2 and Ubuntu now? (y/n): ").strip().lower()
            if response == 'y' or response == 'yes':
                if install_wsl2(logger):
                    logger.log("", Colors.RESET)
                    logger.log("⚠️ Installation initiated. A restart may be required.", Colors.YELLOW)
                    logger.log("   After restart, run this script again to complete setup.", Colors.CYAN)
                    sys.exit(0)
                else:
                    logger.log("", Colors.RESET)
                    logger.log("❌ Installation failed. Please check the errors above.", Colors.RED)
                    logger.log("   You may need to run this script as Administrator.", Colors.YELLOW)
                    sys.exit(1)
            else:
                logger.log("", Colors.RESET)
                logger.log("Setup cancelled. WSL2 is required for Windows users.", Colors.YELLOW)
                sys.exit(0)
        
    except KeyboardInterrupt:
        logger.log("", Colors.RESET)
        logger.log("Setup cancelled by user.", Colors.YELLOW)
        sys.exit(1)
    except Exception as e:
        logger.log(f"❌ Unexpected error: {e}", Colors.RED)
        sys.exit(1)
    finally:
        logger.close()

if __name__ == "__main__":
    main()

