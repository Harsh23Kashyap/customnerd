# === Nerd Engine Backend Setup (All Platforms) ===
# For: All users (macOS, Linux, Windows via WSL2) running the initial backend installation.

import os
import sys
import subprocess
import platform
import shutil
import re
import datetime
from pathlib import Path

# ------------------------------------------------------------------------------------
# This setup script must run in a Linux environment (native Linux or WSL2 on Windows).
# Reason:
# The backend depends on Python packages that require native C/C++ compilation.
# On Windows, these packages frequently fail to build due to missing MSVC tools and
# incompatibilities with Windows' build toolchain.
#
# Libraries that commonly fail on Windows:
#   - chroma-hnswlib
#   - greenlet
#   - httptools
#   - kiwisolver
#   - numpy (Meson-based)
#   - Levenshtein
#
# Windows does not ship with the required compilers or POSIX headers. Installing
# Visual Studio Build Tools is unreliable and heavy, and many packages still do not
# support Windows builds.
#
# Because of this, run the backend inside a Linux environment.
#
# For macOS/Linux users:
#   - The script works natively. Just run: python3 setup.py
#
# For Windows users:
#   - FIRST: Run 'python presetup.py' to install and configure WSL2/Ubuntu
#   - THEN: Run 'python setup.py' (it will automatically run inside WSL2)
#   - This ensures full compatibility with Python build tools and avoids Windows
#     compiler issues entirely.
#
# Running inside WSL2/Ubuntu guarantees:
#   - GCC/Clang toolchain available
#   - build-essential support
#   - Stable wheels for all required packages
#   - Identical environment for all developers
#
# TLDR: 
#   - macOS/Linux: Run setup.py directly
#   - Windows: Run presetup.py first, then setup.py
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
        self.log_file.write(f"Setup Log - Started at {datetime.datetime.now()}\n")
        self.log_file.write("="*50 + "\n")
        
    def log(self, text, color=None, end='\n'):
        # Print to console
        if color and platform.system() != "Windows":
             print(f"{color}{text}{Colors.RESET}", end=end)
        else:
             print(text, end=end)

        # Write to file
        clean_text = strip_ansi(text)
        # Only add timestamp if it looks like a full log message (not partial line)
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
        self.log_file.write(f"Setup Log - Finished at {datetime.datetime.now()}\n")
        self.log_file.close()

def run_command(cmd, logger, cwd=None):
    logger.log(f"Running command: {' '.join(cmd)}", Colors.BLUE)
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        encoding='utf-8', 
        errors='replace',
        cwd=cwd
    )
    
    while True:
        output = process.stdout.readline()
        if output == '' and process.poll() is not None:
            break
        if output:
            print(output, end='') # Stream to console directly to preserve formatting
            logger.raw_log(output) # Stream to file
            
    rc = process.poll()
    if rc != 0:
        raise subprocess.CalledProcessError(rc, cmd)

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
            logger.log("📋 To fix this, you need to unregister and reinstall Ubuntu:", Colors.CYAN)
            logger.log("", Colors.RESET)
            logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
            logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
            logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
            logger.log("   4. Run this script again", Colors.YELLOW)
            logger.log("", Colors.RESET)
            logger.log("Or run: python presetup.py", Colors.CYAN)
            logger.log("", Colors.RESET)
            return False
        
        # Try to run a simple command in Ubuntu to check if it's ready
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
            logger.log("📋 To fix this, you need to unregister and reinstall Ubuntu:", Colors.CYAN)
            logger.log("", Colors.RESET)
            logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
            logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
            logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
            logger.log("   4. Run this script again", Colors.YELLOW)
            logger.log("", Colors.RESET)
            logger.log("Or run: python presetup.py", Colors.CYAN)
            logger.log("", Colors.RESET)
            return False
        
        if result.returncode == 0 and result.stdout.strip():
            username = result.stdout.strip()
            logger.log(f"✅ Ubuntu setup complete (user: {username})", Colors.GREEN)
            return True
        else:
            # If whoami fails, Ubuntu might not be set up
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
            logger.log("📋 To fix this, you need to unregister and reinstall Ubuntu:", Colors.CYAN)
            logger.log("", Colors.RESET)
            logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
            logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
            logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
            logger.log("   4. Run this script again", Colors.YELLOW)
            logger.log("", Colors.RESET)
            logger.log("Or run: python presetup.py", Colors.CYAN)
            logger.log("", Colors.RESET)
            return False
        # If we can't run commands, Ubuntu might need initial setup
        logger.log(f"⚠️ Could not verify Ubuntu setup: {e}", Colors.YELLOW)
        return False

def check_wsl_installed(logger):
    """Check if WSL2 is installed and available."""
    try:
        # Check if wsl command exists
        result = subprocess.run(
            ["wsl", "--status"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            # Check WSL version
            version_result = subprocess.run(
                ["wsl", "--status"],
                capture_output=True,
                text=True,
                timeout=5
            )
            logger.log("✅ WSL is installed", Colors.GREEN)
            
            # Check for Ubuntu distribution
            list_result = subprocess.run(
                ["wsl", "--list", "--verbose"],
                capture_output=True,
                text=True,
                timeout=5
            )
            if "Ubuntu" in list_result.stdout or "ubuntu" in list_result.stdout.lower():
                logger.log("✅ Ubuntu distribution found", Colors.GREEN)
                
                # Check if Ubuntu setup is complete
                if not check_ubuntu_setup_complete(logger):
                    logger.log("", Colors.RESET)
                    logger.log("⚠️ Ubuntu needs initial setup!", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    logger.log("📋 Setup Instructions:", Colors.CYAN)
                    logger.log("   1. Launch Ubuntu from Start Menu or run: wsl -d Ubuntu", Colors.YELLOW)
                    logger.log("   2. Ubuntu will prompt you to create a username", Colors.YELLOW)
                    logger.log("   3. Enter your desired username (lowercase, no spaces)", Colors.YELLOW)
                    logger.log("   4. Enter and confirm your password", Colors.YELLOW)
                    logger.log("   5. Wait for Ubuntu to finish initializing", Colors.YELLOW)
                    logger.log("   6. Run this script again", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    return True, "Ubuntu"  # Return True but user needs to complete setup
                
                return True, "Ubuntu"
            else:
                logger.log("⚠️ Ubuntu distribution not found. Will install it.", Colors.YELLOW)
                return True, None
        return False, None
    except FileNotFoundError:
        logger.log("❌ WSL is not installed", Colors.RED)
        return False, None
    except Exception as e:
        logger.log(f"⚠️ Error checking WSL: {e}", Colors.YELLOW)
        return False, None

def find_installed_python_versions_macos(logger):
    """Find all Python versions installed via Homebrew on macOS."""
    versions = []
    try:
        result = subprocess.run(
            ["brew", "list", "--formula"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if result.returncode == 0:
            for line in result.stdout.split('\n'):
                if 'python@' in line:
                    versions.append(line.strip())
        return versions
    except Exception:
        return []

def switch_to_python311_macos(logger):
    """Automatically switch to Python 3.11 on macOS using Homebrew."""
    logger.log("", Colors.RESET)
    logger.log("=" * 60, Colors.BLUE)
    logger.log("🔄 Switching to Python 3.11 (macOS)", Colors.BLUE)
    logger.log("=" * 60, Colors.BLUE)
    logger.log("", Colors.RESET)
    
    # Step 1: Check if Homebrew is installed
    logger.log("Step 1/6: Checking Homebrew...", Colors.BLUE)
    try:
        subprocess.run(["brew", "--version"], capture_output=True, check=True, timeout=5)
        logger.log("✅ Homebrew found", Colors.GREEN)
    except (FileNotFoundError, subprocess.CalledProcessError):
        logger.log("❌ Homebrew not found. Please install it first:", Colors.RED)
        logger.log("   /bin/bash -c \"$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)\"", Colors.YELLOW)
        return False
    
    # Step 2: Check if Python 3.11 is installed
    logger.log("", Colors.RESET)
    logger.log("Step 2/6: Checking for Python 3.11...", Colors.BLUE)
    python311_installed = False
    try:
        result = subprocess.run(
            ["brew", "list", "python@3.11"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            python311_installed = True
            logger.log("✅ Python 3.11 is installed", Colors.GREEN)
        else:
            logger.log("⚠️ Python 3.11 not found. Installing...", Colors.YELLOW)
            logger.log("   This may take a few minutes...", Colors.CYAN)
            install_result = subprocess.run(
                ["brew", "install", "python@3.11"],
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                timeout=600
            )
            if install_result.returncode == 0:
                python311_installed = True
                logger.log("✅ Python 3.11 installed successfully", Colors.GREEN)
            else:
                logger.log("❌ Failed to install Python 3.11", Colors.RED)
                logger.log("   Please install manually: brew install python@3.11", Colors.YELLOW)
                return False
    except Exception as e:
        logger.log(f"❌ Error checking/installing Python 3.11: {e}", Colors.RED)
        return False
    
    # Step 3: Find all installed Python versions
    logger.log("", Colors.RESET)
    logger.log("Step 3/6: Finding installed Python versions...", Colors.BLUE)
    installed_versions = find_installed_python_versions_macos(logger)
    if installed_versions:
        logger.log(f"   Found: {', '.join(installed_versions)}", Colors.CYAN)
    else:
        logger.log("   No other Python versions found via Homebrew", Colors.CYAN)
    
    # Step 4: Unlink all Python versions
    logger.log("", Colors.RESET)
    logger.log("Step 4/6: Unlinking all Python versions...", Colors.BLUE)
    versions_to_unlink = ["python@3.14", "python@3.13", "python@3.12", "python@3.11", "python@3.10"]
    for version in versions_to_unlink:
        try:
            result = subprocess.run(
                ["brew", "unlink", version],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                logger.log(f"   ✅ Unlinked {version}", Colors.GREEN)
            # Don't log error if version doesn't exist
        except Exception:
            pass
    
    # Step 5: Link Python 3.11
    logger.log("", Colors.RESET)
    logger.log("Step 5/6: Linking Python 3.11...", Colors.BLUE)
    try:
        result = subprocess.run(
            ["brew", "link", "python@3.11", "--overwrite", "--force"],
            capture_output=True,
            text=True,
            timeout=30
        )
        if result.returncode == 0:
            logger.log("✅ Python 3.11 linked successfully", Colors.GREEN)
        else:
            logger.log(f"⚠️ Link command had warnings: {result.stderr[:200]}", Colors.YELLOW)
    except Exception as e:
        logger.log(f"⚠️ Error linking Python 3.11: {e}", Colors.YELLOW)
    
    # Step 6: Create universal python3 symlink
    logger.log("", Colors.RESET)
    logger.log("Step 6/6: Creating python3 symlink...", Colors.BLUE)
    homebrew_bin = "/opt/homebrew/bin"
    python311_bin = "/opt/homebrew/opt/python@3.11/bin/python3.11"
    python3_symlink = f"{homebrew_bin}/python3"
    
    try:
        # Remove existing symlink if it exists
        if os.path.exists(python3_symlink) or os.path.islink(python3_symlink):
            os.remove(python3_symlink)
        
        # Create new symlink
        os.symlink(python311_bin, python3_symlink)
        logger.log("✅ python3 symlink created", Colors.GREEN)
    except PermissionError:
        logger.log("⚠️ Permission denied. Trying with sudo...", Colors.YELLOW)
        try:
            subprocess.run(
                ["sudo", "ln", "-sf", python311_bin, python3_symlink],
                check=True,
                timeout=10
            )
            logger.log("✅ python3 symlink created (with sudo)", Colors.GREEN)
        except Exception as e:
            logger.log(f"⚠️ Could not create symlink: {e}", Colors.YELLOW)
            logger.log("   You may need to create it manually:", Colors.CYAN)
            logger.log(f"   ln -s {python311_bin} {python3_symlink}", Colors.YELLOW)
    except Exception as e:
        logger.log(f"⚠️ Could not create symlink: {e}", Colors.YELLOW)
    
    # Verify the switch
    logger.log("", Colors.RESET)
    logger.log("🔍 Verifying Python version...", Colors.BLUE)
    try:
        # Use the new python3 to check version
        result = subprocess.run(
            [python3_symlink, "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            version_str = result.stdout.strip()
            logger.log(f"✅ {version_str}", Colors.GREEN)
            if "3.11" in version_str:
                logger.log("", Colors.RESET)
                logger.log("✅ Successfully switched to Python 3.11!", Colors.GREEN)
                logger.log("", Colors.RESET)
                logger.log("💡 Important: Restart your terminal or run:", Colors.CYAN)
                logger.log("   hash -r", Colors.YELLOW)
                logger.log("   source ~/.zshrc  # or ~/.bashrc", Colors.YELLOW)
                logger.log("", Colors.RESET)
                logger.log("   Then run this script again.", Colors.CYAN)
                return True
            else:
                logger.log("⚠️ Python version is not 3.11. Please check manually.", Colors.YELLOW)
                return False
    except Exception as e:
        logger.log(f"⚠️ Could not verify Python version: {e}", Colors.YELLOW)
        return False

def check_python_version(logger):
    """Check Python version and warn about Python 3.12 compatibility issues (Windows only)."""
    try:
        version_info = sys.version_info
        major = version_info.major
        minor = version_info.minor
        platform_name = platform.system()
        is_wsl = bool(os.environ.get('WSL_DISTRO_NAME'))
        
        logger.log(f"🐍 Python version: {major}.{minor}.{version_info.micro}", Colors.CYAN)
        
        # Check for Python 3.14+ (incompatible with many packages)
        if major == 3 and minor >= 14:
            logger.log("", Colors.RESET)
            logger.log("❌ Python 3.14+ detected - INCOMPATIBLE!", Colors.RED)
            logger.log("   Python 3.14 has breaking changes that cause package incompatibilities.", Colors.YELLOW)
            logger.log("   Known issues: httpcore, httpx, and other packages fail to import.", Colors.YELLOW)
            logger.log("   Required: Use Python 3.11 or 3.12 instead.", Colors.CYAN)
            logger.log("", Colors.RESET)
            logger.log("=" * 60, Colors.BLUE)
            logger.log("📥 Installation Guide", Colors.BLUE)
            logger.log("=" * 60, Colors.BLUE)
            logger.log("", Colors.RESET)
            
            if platform_name == "Darwin":
                logger.log("🍎 macOS - Python 3.14+ detected", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log("Would you like to automatically switch to Python 3.11? (y/n): ", Colors.YELLOW)
                response = input().strip().lower()
                if response == 'y' or response == 'yes':
                    if switch_to_python311_macos(logger):
                        logger.log("", Colors.RESET)
                        logger.log("✅ Python version switched! Please restart your terminal and run this script again.", Colors.GREEN)
                        sys.exit(0)
                    else:
                        logger.log("", Colors.RESET)
                        logger.log("❌ Failed to switch Python version automatically.", Colors.RED)
                        logger.log("", Colors.RESET)
                        logger.log("📥 Manual Installation Steps:", Colors.CYAN)
                        logger.log("", Colors.RESET)
                        logger.log("Step 1/2: Install Python 3.11", Colors.YELLOW)
                        logger.log("   brew install python@3.11", Colors.RESET)
                        logger.log("", Colors.RESET)
                        logger.log("Step 2/2: Run setup with Python 3.11", Colors.YELLOW)
                        logger.log("   python3.11 setup.py", Colors.RESET)
                        sys.exit(1)
                else:
                    logger.log("", Colors.RESET)
                    logger.log("📥 Manual Installation Steps:", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    logger.log("Step 1/2: Install Python 3.11", Colors.YELLOW)
                    logger.log("   brew install python@3.11", Colors.RESET)
                    logger.log("", Colors.RESET)
                    logger.log("Step 2/2: Run setup with Python 3.11", Colors.YELLOW)
                    logger.log("   python3.11 setup.py", Colors.RESET)
                    sys.exit(1)
            elif platform_name == "Linux" or is_wsl:
                logger.log("🐧 Linux/WSL - Installation Steps:", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log("Step 1/2: Install Python 3.11", Colors.YELLOW)
                logger.log("   sudo apt-get update", Colors.RESET)
                logger.log("   sudo apt-get install python3.11 python3.11-venv python3.11-pip", Colors.RESET)
                logger.log("", Colors.RESET)
                logger.log("Step 2/2: Run setup with Python 3.11", Colors.YELLOW)
                logger.log("   python3.11 setup.py", Colors.RESET)
            elif platform_name == "Windows":
                logger.log("🪟 Windows - Installation Steps:", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log("Step 1/2: Download and Install Python 3.11", Colors.YELLOW)
                logger.log("   1. Download from: https://www.python.org/downloads/release/python-3119/", Colors.BLUE)
                logger.log("   2. Download 'Windows installer (64-bit)'", Colors.RESET)
                logger.log("   3. Run the installer", Colors.RESET)
                logger.log("   4. During installation, check 'Add Python to PATH'", Colors.RESET)
                logger.log("", Colors.RESET)
                logger.log("Step 2/2: Run setup with Python 3.11", Colors.YELLOW)
                logger.log("   python3.11 setup.py", Colors.RESET)
            
            logger.log("", Colors.RESET)
            logger.log("=" * 60, Colors.BLUE)
            logger.log("", Colors.RESET)
            logger.log("❌ Setup cannot continue with Python 3.14+. Please install Python 3.11.", Colors.RED)
            sys.exit(1)
        
        # Only restrict Python 3.12+ on Windows/WSL, allow on macOS and Linux
        elif major == 3 and minor >= 12:
            if platform_name == "Windows" or (platform_name == "Linux" and is_wsl):
                logger.log("", Colors.RESET)
                logger.log("⚠️ Python 3.12+ detected on Windows/WSL", Colors.YELLOW)
                logger.log("   Some packages may have compatibility issues with Python 3.12+ on Windows.", Colors.YELLOW)
                logger.log("   Recommended: Use Python 3.11 for best compatibility.", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log("=" * 60, Colors.BLUE)
                logger.log("📥 Installation & Uninstallation Guide", Colors.BLUE)
                logger.log("=" * 60, Colors.BLUE)
                logger.log("", Colors.RESET)
                
                if is_wsl or (platform_name == "Linux" and is_wsl):
                    logger.log("🐧 Linux / WSL2 (Ubuntu) Instructions:", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    logger.log("Step 1/3: Install Python 3.11", Colors.YELLOW)
                    logger.log("   sudo apt-get update", Colors.RESET)
                    logger.log("   sudo apt-get install python3.11 python3.11-venv python3.11-pip", Colors.RESET)
                    logger.log("", Colors.RESET)
                    logger.log("Step 2/3: (Optional) Uninstall current Python 3.12", Colors.YELLOW)
                    logger.log("   sudo apt-get remove python3.12 python3.12-venv python3.12-pip", Colors.RESET)
                    logger.log("   sudo apt-get autoremove", Colors.RESET)
                    logger.log("", Colors.RESET)
                    logger.log("Step 3/3: Run setup with Python 3.11", Colors.YELLOW)
                    logger.log("   python3.11 setup.py", Colors.RESET)
                    logger.log("", Colors.RESET)
                    logger.log("💡 Note: You can keep both versions installed and just use python3.11 for this project.", Colors.CYAN)
                    
                elif platform_name == "Windows":
                    logger.log("🪟 Windows Instructions:", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    logger.log("Step 1/3: Download and Install Python 3.11", Colors.YELLOW)
                    logger.log("   1. Download from: https://www.python.org/downloads/release/python-3119/", Colors.BLUE)
                    logger.log("   2. Download 'Windows installer (64-bit)'", Colors.RESET)
                    logger.log("   3. Run the installer", Colors.RESET)
                    logger.log("   4. During installation, check 'Add Python to PATH'", Colors.RESET)
                    logger.log("", Colors.RESET)
                    logger.log("Step 2/3: (Optional) Uninstall current Python 3.12", Colors.YELLOW)
                    logger.log("   1. Open Settings > Apps > Installed apps", Colors.RESET)
                    logger.log("   2. Search for 'Python 3.12'", Colors.RESET)
                    logger.log("   3. Click Uninstall", Colors.RESET)
                    logger.log("", Colors.RESET)
                    logger.log("Step 3/3: Run setup with Python 3.11", Colors.YELLOW)
                    logger.log("   python3.11 setup.py", Colors.RESET)
                    logger.log("", Colors.RESET)
                    logger.log("💡 Note: On Windows, we recommend using WSL2 instead.", Colors.CYAN)
                    logger.log("   Run this script from Windows and it will use WSL2 automatically.", Colors.CYAN)
                
                logger.log("", Colors.RESET)
                logger.log("=" * 60, Colors.BLUE)
                logger.log("", Colors.RESET)
                
                response = input("Continue with Python 3.12+ anyway? (y/n): ").strip().lower()
                if response != 'y' and response != 'yes':
                    logger.log("", Colors.RESET)
                    logger.log("Setup cancelled. Please install Python 3.11 and try again.", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    logger.log("📚 Quick Reference Links:", Colors.CYAN)
                    logger.log("   Python 3.11 Downloads: https://www.python.org/downloads/release/python-3119/", Colors.BLUE)
                    logger.log("   Python Docs: https://docs.python.org/3.11/", Colors.BLUE)
                    sys.exit(0)
            elif platform_name == "Darwin":
                # macOS - Python 3.12 works but 3.11 is recommended
                logger.log("⚠️ Python 3.12+ detected on macOS", Colors.YELLOW)
                logger.log("   Python 3.12 works, but Python 3.11 is recommended for best compatibility.", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log("Would you like to switch to Python 3.11? (y/n): ", Colors.YELLOW)
                response = input().strip().lower()
                if response == 'y' or response == 'yes':
                    if switch_to_python311_macos(logger):
                        logger.log("", Colors.RESET)
                        logger.log("✅ Python version switched! Please restart your terminal and run this script again.", Colors.GREEN)
                        sys.exit(0)
                    else:
                        logger.log("", Colors.RESET)
                        logger.log("⚠️ Failed to switch automatically. Continuing with Python 3.12...", Colors.YELLOW)
                else:
                    logger.log("   Continuing with Python 3.12...", Colors.CYAN)
            elif platform_name == "Linux" and not is_wsl:
                # Native Linux - Python 3.12 is fine, just log it
                logger.log("✅ Python 3.12+ detected on Linux - compatible!", Colors.GREEN)
        elif major == 3 and minor == 11:
            logger.log("✅ Python 3.11 detected - excellent compatibility!", Colors.GREEN)
        elif major == 3 and minor < 11:
            logger.log("⚠️ Python 3.10 or earlier detected", Colors.YELLOW)
            logger.log("   Python 3.11+ is recommended for best compatibility.", Colors.CYAN)
            logger.log("", Colors.RESET)
            
            if platform_name == "Darwin":
                logger.log("🍎 macOS - Would you like to automatically switch to Python 3.11? (y/n): ", Colors.CYAN)
                response = input().strip().lower()
                if response == 'y' or response == 'yes':
                    if switch_to_python311_macos(logger):
                        logger.log("", Colors.RESET)
                        logger.log("✅ Python version switched! Please restart your terminal and run this script again.", Colors.GREEN)
                        sys.exit(0)
                    else:
                        logger.log("", Colors.RESET)
                        logger.log("❌ Failed to switch Python version automatically.", Colors.RED)
                        logger.log("", Colors.RESET)
                        logger.log("📥 Manual Installation Steps:", Colors.CYAN)
                        logger.log("", Colors.RESET)
                        logger.log("Step 1/2: Install Python 3.11", Colors.YELLOW)
                        logger.log("   brew install python@3.11", Colors.RESET)
                        logger.log("", Colors.RESET)
                        logger.log("Step 2/2: Run setup with Python 3.11", Colors.YELLOW)
                        logger.log("   python3.11 setup.py", Colors.RESET)
                        sys.exit(1)
                else:
                    logger.log("", Colors.RESET)
                    logger.log("📥 Manual Installation Steps:", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    logger.log("Step 1/2: Install Python 3.11", Colors.YELLOW)
                    logger.log("   brew install python@3.11", Colors.RESET)
                    logger.log("", Colors.RESET)
                    logger.log("Step 2/2: Run setup with Python 3.11", Colors.YELLOW)
                    logger.log("   python3.11 setup.py", Colors.RESET)
                    sys.exit(1)
            elif platform_name == "Linux" or is_wsl:
                logger.log("📥 Installation Steps:", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log("Step 1/2: Install Python 3.11", Colors.YELLOW)
                logger.log("   sudo apt-get update", Colors.RESET)
                logger.log("   sudo apt-get install python3.11 python3.11-venv python3.11-pip", Colors.RESET)
                logger.log("", Colors.RESET)
                logger.log("Step 2/2: Run setup with Python 3.11", Colors.YELLOW)
                logger.log("   python3.11 setup.py", Colors.RESET)
                sys.exit(1)
            else:
                logger.log("📥 Installation Steps:", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log("Step 1/2: Download and Install Python 3.11", Colors.YELLOW)
                logger.log("   https://www.python.org/downloads/release/python-3119/", Colors.BLUE)
                logger.log("   During installation, check 'Add Python to PATH'", Colors.RESET)
                logger.log("", Colors.RESET)
                logger.log("Step 2/2: Run setup with Python 3.11", Colors.YELLOW)
                logger.log("   python3.11 setup.py", Colors.RESET)
                sys.exit(1)
        
        return True
    except Exception as e:
        logger.log(f"⚠️ Could not check Python version: {e}", Colors.YELLOW)
        return True  # Continue anyway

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
        logger.log("Step 1/3: Enabling WSL feature...", Colors.BLUE)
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
        logger.log("Step 2/3: Enabling Virtual Machine Platform...", Colors.BLUE)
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
        
        # Step 3: Install WSL2 and Ubuntu
        logger.log("", Colors.RESET)
        logger.log("Step 3/3: Installing WSL2 and Ubuntu...", Colors.BLUE)
        logger.log("   This will download Ubuntu (~200MB) and may take several minutes.", Colors.CYAN)
        
        try:
            # Use wsl --install to install WSL2 and Ubuntu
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
                logger.log("   Then run this script again.", Colors.CYAN)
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

def windows_path_to_wsl(windows_path):
    """Convert Windows path to WSL path."""
    # Convert C:\Users\... to /mnt/c/Users/...
    path_str = str(windows_path).replace('\\', '/')
    if ':' in path_str:
        drive_letter = path_str[0].lower()
        path_str = path_str.replace(f'{drive_letter}:', f'/mnt/{drive_letter}')
    return path_str

def run_in_wsl(script_path, base_dir, logger, distro="Ubuntu"):
    """Run the setup script inside WSL2."""
    logger.log("", Colors.RESET)
    logger.log("=" * 60, Colors.BLUE)
    logger.log("🐧 Running Setup Inside WSL2 (Ubuntu)", Colors.BLUE)
    logger.log("=" * 60, Colors.BLUE)
    logger.log("", Colors.RESET)
    
    # Convert Windows paths to WSL paths
    wsl_script_path = windows_path_to_wsl(script_path)
    wsl_base_dir = windows_path_to_wsl(base_dir)
    
    logger.log(f"📁 Windows path: {base_dir}", Colors.CYAN)
    logger.log(f"📁 WSL path: {wsl_base_dir}", Colors.CYAN)
    logger.log("", Colors.RESET)
    
    # Check if Ubuntu setup is complete first
    logger.log("🔍 Verifying Ubuntu is ready...", Colors.BLUE)
    if not check_ubuntu_setup_complete(logger, distro):
        logger.log("", Colors.RESET)
        logger.log("❌ Ubuntu needs initial user setup before proceeding.", Colors.RED)
        logger.log("", Colors.RESET)
        logger.log("📋 Please complete Ubuntu setup:", Colors.CYAN)
        logger.log("   1. Launch Ubuntu: wsl -d Ubuntu", Colors.YELLOW)
        logger.log("   2. Create your username and password when prompted", Colors.YELLOW)
        logger.log("   3. Wait for Ubuntu to finish initializing", Colors.YELLOW)
        logger.log("   4. Run this script again", Colors.YELLOW)
        return False
    
    # Check if Python3 is available in WSL
    logger.log("🔍 Checking Python3 in WSL...", Colors.BLUE)
    try:
        # First check Python version
        version_result = subprocess.run(
            ["wsl", "-d", distro, "python3", "--version"],
            capture_output=True,
            text=True,
            timeout=10
        )
        if version_result.returncode == 0:
            version_str = version_result.stdout.strip()
            logger.log(f"✅ Found {version_str}", Colors.GREEN)
            
            # Check if it's Python 3.12
            if "3.12" in version_str:
                logger.log("⚠️ Python 3.12 detected in WSL", Colors.YELLOW)
                logger.log("   Some packages may have compatibility issues.", Colors.YELLOW)
                logger.log("   Consider installing Python 3.11: sudo apt-get install python3.11", Colors.CYAN)
        else:
            logger.log("⚠️ Python3 not found in WSL. Installing...", Colors.YELLOW)
            subprocess.run(
                ["wsl", "-d", distro, "sudo", "apt-get", "update"],
                timeout=60
            )
            # Try to install Python 3.11 first, fallback to default python3
            install_result = subprocess.run(
                ["wsl", "-d", distro, "sudo", "apt-get", "install", "-y", "python3.11", "python3.11-venv", "python3.11-pip", "build-essential"],
                capture_output=True,
                timeout=300
            )
            if install_result.returncode != 0:
                # Fallback to default python3
                subprocess.run(
                    ["wsl", "-d", distro, "sudo", "apt-get", "install", "-y", "python3", "python3-venv", "python3-pip", "build-essential"],
                    timeout=300
                )
            logger.log("✅ Python3 installed in WSL", Colors.GREEN)
    except subprocess.TimeoutExpired:
        logger.log("⏱️ Python3 check timed out. Ubuntu may be slow to respond.", Colors.YELLOW)
        logger.log("   This might indicate Ubuntu needs initial setup.", Colors.CYAN)
        return False
    except Exception as e:
        logger.log(f"⚠️ Could not check/install Python3: {e}", Colors.YELLOW)
        logger.log("   Ubuntu may need initial user setup. Please run: wsl -d Ubuntu", Colors.CYAN)
        return False
    
    logger.log("", Colors.RESET)
    logger.log("🚀 Executing setup script in WSL2...", Colors.BLUE)
    logger.log("", Colors.RESET)
    
    # Run the setup script inside WSL
    try:
        cmd = [
            "wsl", "-d", distro,
            "bash", "-c",
            f"cd {wsl_base_dir} && python3 {wsl_script_path}"
        ]
        
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            encoding='utf-8',
            errors='replace'
        )
        
        error_output = ""
        while True:
            output = process.stdout.readline()
            if output == '' and process.poll() is not None:
                break
            if output:
                print(output, end='')
                logger.raw_log(output)
                # Check for catastrophic failure in output (now includes both stdout and stderr)
                if "catastrophic failure" in output.lower() or "e_unexpected" in output.lower():
                    error_output = output
                    # Immediately detect and handle catastrophic failure
                    logger.log("", Colors.RESET)
                    logger.log("❌ WSL is experiencing a catastrophic failure error.", Colors.RED)
                    logger.log("", Colors.RESET)
                    logger.log("📋 To fix this, you need to unregister and reinstall Ubuntu:", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
                    logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
                    logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
                    logger.log("   4. Run this script again", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    logger.log("Or run: python presetup.py", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    # Wait for process to finish before returning
                    process.wait()
                    return False
        
        rc = process.poll()
        if rc != 0:
            # Check if it's a catastrophic failure
            if error_output and ("catastrophic failure" in error_output.lower() or "e_unexpected" in error_output.lower()):
                logger.log("", Colors.RESET)
                logger.log("❌ WSL is experiencing a catastrophic failure error.", Colors.RED)
                logger.log("", Colors.RESET)
                logger.log("📋 To fix this, you need to unregister and reinstall Ubuntu:", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
                logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
                logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
                logger.log("   4. Run this script again", Colors.YELLOW)
                logger.log("", Colors.RESET)
                logger.log("Or run: python presetup.py", Colors.CYAN)
                logger.log("", Colors.RESET)
                return False
            raise subprocess.CalledProcessError(rc, cmd)
        
        return True
    except subprocess.CalledProcessError as e:
        # Check error output for catastrophic failure
        error_str = str(e).lower()
        if "catastrophic" in error_str or "e_unexpected" in error_str:
            logger.log("", Colors.RESET)
            logger.log("❌ WSL is experiencing a catastrophic failure error.", Colors.RED)
            logger.log("", Colors.RESET)
            logger.log("📋 To fix this, you need to unregister and reinstall Ubuntu:", Colors.CYAN)
            logger.log("", Colors.RESET)
            logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
            logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
            logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
            logger.log("   4. Run this script again", Colors.YELLOW)
            logger.log("", Colors.RESET)
            logger.log("Or run: python presetup.py", Colors.CYAN)
            logger.log("", Colors.RESET)
            return False
        logger.log(f"❌ Setup failed in WSL2: {e}", Colors.RED)
        return False
    except Exception as e:
        error_str = str(e).lower()
        # Check if the exception message contains catastrophic failure indicators
        if "catastrophic" in error_str or "e_unexpected" in error_str:
            logger.log("", Colors.RESET)
            logger.log("❌ WSL is experiencing a catastrophic failure error.", Colors.RED)
            logger.log("", Colors.RESET)
            logger.log("📋 To fix this, you need to unregister and reinstall Ubuntu:", Colors.CYAN)
            logger.log("", Colors.RESET)
            logger.log("   1. Run: wsl --unregister Ubuntu", Colors.YELLOW)
            logger.log("   2. Run: wsl --install -d Ubuntu", Colors.YELLOW)
            logger.log("   3. After Ubuntu launches, create your username and password", Colors.YELLOW)
            logger.log("   4. Run this script again", Colors.YELLOW)
            logger.log("", Colors.RESET)
            logger.log("Or run: python presetup.py", Colors.CYAN)
            logger.log("", Colors.RESET)
            return False
        logger.log(f"❌ Error running setup in WSL2: {e}", Colors.RED)
        return False

def main():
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
    log_file_path = logs_dir / f"setup_{ts}.log"
    logger = Logger(log_file_path)
    
    try:
        logger.log("🚀 Welcome to the Nerd Engine Backend Setup Wizard!", Colors.BLUE)
        logger.log(f"📝 Logging setup progress to: {log_file_path}", Colors.YELLOW)
        logger.log("✨ Let's get your environment up and running...", Colors.RESET)

        # 1. Detect OS and Platform
        os_name = platform.system()
        is_wsl = bool(os.environ.get('WSL_DISTRO_NAME'))
        
        if os_name == "Darwin":
            platform_name = "Mac"
            logger.log("🍎 Running on macOS...", Colors.RESET)
        elif os_name == "Linux":
            platform_name = "Linux"
            if is_wsl:
                wsl_distro = os.environ.get('WSL_DISTRO_NAME', 'Unknown')
                if 'ubuntu' in wsl_distro.lower() or 'Ubuntu' in wsl_distro:
                    logger.log(f"🐧 Running on Linux (WSL2 - Ubuntu: {wsl_distro})...", Colors.GREEN)
                else:
                    logger.log(f"🐧 Running on Linux (WSL2 - {wsl_distro})...", Colors.YELLOW)
                    logger.log("   This script is optimized for Ubuntu. Proceeding anyway...", Colors.CYAN)
            else:
                logger.log("🐧 Running on Linux...", Colors.RESET)
        elif os_name == "Windows":
            platform_name = "Windows"
            logger.log("🪟 Running on Windows...", Colors.RESET)
            logger.log("", Colors.RESET)
            
            # Check if we're already running inside WSL
            if is_wsl:
                wsl_distro = os.environ.get('WSL_DISTRO_NAME', 'Unknown')
                # Verify it's Ubuntu specifically
                if 'ubuntu' in wsl_distro.lower() or 'Ubuntu' in wsl_distro:
                    logger.log(f"✅ Already running inside WSL2 (Ubuntu: {wsl_distro}). Proceeding with setup...", Colors.GREEN)
                else:
                    logger.log(f"⚠️ Running inside WSL2 but distribution is '{wsl_distro}', not Ubuntu.", Colors.YELLOW)
                    logger.log("   This script is optimized for Ubuntu. Proceeding anyway...", Colors.CYAN)
                logger.log("", Colors.RESET)
            else:
                # We're on Windows but NOT in WSL - try to automatically run inside WSL first
                logger.log("🔍 Detected Windows outside WSL. Attempting to run inside WSL2...", Colors.BLUE)
                logger.log("", Colors.RESET)
                
                script_path = Path(__file__).absolute()
                distro = "Ubuntu"  # Default to Ubuntu
                
                # First, try to run inside WSL immediately (best case scenario)
                try:
                    logger.log("🚀 Attempting to run setup inside WSL2...", Colors.CYAN)
                    if run_in_wsl(script_path, base_dir, logger, distro):
                        logger.log("", Colors.RESET)
                        logger.log("✅ Setup completed successfully in WSL2!", Colors.GREEN)
                        sys.exit(0)
                except FileNotFoundError:
                    # WSL command not found - WSL is not installed
                    logger.log("", Colors.RESET)
                    logger.log("❌ WSL2 is not installed.", Colors.RED)
                    logger.log("", Colors.RESET)
                    logger.log("📋 To set up WSL2, run:", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    logger.log("   python presetup.py", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    logger.log("Or manually install WSL2:", Colors.CYAN)
                    logger.log("   1. Open PowerShell as Administrator", Colors.YELLOW)
                    logger.log("   2. Run: wsl --install", Colors.YELLOW)
                    logger.log("   3. Restart your computer", Colors.YELLOW)
                    logger.log("   4. After restart, Ubuntu will launch automatically", Colors.YELLOW)
                    logger.log("   5. Set up your Ubuntu username and password", Colors.YELLOW)
                    logger.log("   6. Run this script again", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    sys.exit(1)
                except Exception:
                    # If automatic execution failed, check what's wrong and provide specific guidance
                    logger.log("", Colors.RESET)
                    logger.log("⚠️ Could not automatically run setup in WSL2. Diagnosing issue...", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    
                    # Check for WSL2 installation
                    wsl_installed, detected_distro = check_wsl_installed(logger)
                    
                    if not wsl_installed:
                        logger.log("", Colors.RESET)
                        logger.log("❌ WSL2 is not installed.", Colors.RED)
                        logger.log("", Colors.RESET)
                        logger.log("📋 To set up WSL2, run:", Colors.CYAN)
                        logger.log("", Colors.RESET)
                        logger.log("   python presetup.py", Colors.YELLOW)
                        logger.log("", Colors.RESET)
                        logger.log("Or manually install WSL2:", Colors.CYAN)
                        logger.log("   1. Open PowerShell as Administrator", Colors.YELLOW)
                        logger.log("   2. Run: wsl --install", Colors.YELLOW)
                        logger.log("   3. Restart your computer", Colors.YELLOW)
                        logger.log("   4. After restart, Ubuntu will launch automatically", Colors.YELLOW)
                        logger.log("   5. Set up your Ubuntu username and password", Colors.YELLOW)
                        logger.log("   6. Run this script again", Colors.YELLOW)
                        logger.log("", Colors.RESET)
                        sys.exit(1)
                    
                    if detected_distro:
                        distro = detected_distro
                    
                    if not detected_distro:
                        logger.log("", Colors.RESET)
                        logger.log("⚠️ WSL is installed but Ubuntu distribution not found.", Colors.YELLOW)
                        logger.log("", Colors.RESET)
                        logger.log("📋 To install Ubuntu, run:", Colors.CYAN)
                        logger.log("", Colors.RESET)
                        logger.log("   python presetup.py", Colors.YELLOW)
                        logger.log("", Colors.RESET)
                        logger.log("Or manually install Ubuntu:", Colors.CYAN)
                        logger.log("   wsl --install -d Ubuntu", Colors.YELLOW)
                        logger.log("", Colors.RESET)
                        sys.exit(1)
                    
                    # Verify Ubuntu is ready
                    if not check_ubuntu_setup_complete(logger, distro):
                        logger.log("", Colors.RESET)
                        logger.log("⚠️ Ubuntu is installed but needs initial user setup.", Colors.YELLOW)
                        logger.log("", Colors.RESET)
                        logger.log("📋 To complete Ubuntu setup, run:", Colors.CYAN)
                        logger.log("", Colors.RESET)
                        logger.log("   python presetup.py", Colors.YELLOW)
                        logger.log("", Colors.RESET)
                        logger.log("Or manually complete Ubuntu setup:", Colors.CYAN)
                        logger.log("   1. Launch Ubuntu: wsl -d Ubuntu", Colors.YELLOW)
                        logger.log("   2. Create your username and password when prompted", Colors.YELLOW)
                        logger.log("   3. Wait for Ubuntu to finish initializing", Colors.YELLOW)
                        logger.log("   4. Run this script again", Colors.YELLOW)
                        logger.log("", Colors.RESET)
                        sys.exit(1)
                    
                    # If we get here, WSL is installed and Ubuntu is ready, but run_in_wsl failed for another reason
                    logger.log("", Colors.RESET)
                    logger.log("⚠️ Could not automatically run setup in WSL2.", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    logger.log("📋 Please run this command manually:", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    logger.log(f"   wsl -d {distro}", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    logger.log("Then inside Ubuntu, run:", Colors.CYAN)
                    logger.log("", Colors.RESET)
                    # Convert Windows path to WSL path for the command
                    wsl_base_dir = windows_path_to_wsl(base_dir)
                    wsl_script_path = windows_path_to_wsl(script_path)
                    logger.log(f"   cd {wsl_base_dir}", Colors.YELLOW)
                    logger.log(f"   python3 {wsl_script_path}", Colors.YELLOW)
                    logger.log("", Colors.RESET)
                    sys.exit(1)
                
                    # If we get here, WSL is installed and Ubuntu is ready, but run_in_wsl failed for another reason
                logger.log("", Colors.RESET)
                logger.log("⚠️ Could not automatically run setup in WSL2.", Colors.YELLOW)
                logger.log("", Colors.RESET)
                logger.log("📋 Please run this command manually:", Colors.CYAN)
                logger.log("", Colors.RESET)
                logger.log(f"   wsl -d {distro}", Colors.YELLOW)
                logger.log("", Colors.RESET)
                logger.log("Then inside Ubuntu, run:", Colors.CYAN)
                logger.log("", Colors.RESET)
                # Convert Windows path to WSL path for the command
                wsl_base_dir = windows_path_to_wsl(base_dir)
                wsl_script_path = windows_path_to_wsl(script_path)
                logger.log(f"   cd {wsl_base_dir}", Colors.YELLOW)
                logger.log(f"   python3 {wsl_script_path}", Colors.YELLOW)
                logger.log("", Colors.RESET)
                sys.exit(1)
        else:
            logger.log("❌ Unsupported OS detected!", Colors.RED)
            sys.exit(1)

        # 2. Check Python version compatibility
        logger.log("🔍 Checking Python version...", Colors.BLUE)
        check_python_version(logger)
        logger.log("", Colors.RESET)

        # 3. Check and navigate to backend directory
        # Assuming script is run from customnerd/ directory
        backend_dir = base_dir / "customnerd-backend"

        if not backend_dir.exists():
            logger.log(f"❌ '{backend_dir.name}' directory not found!", Colors.RED)
            sys.exit(1)

        os.chdir(backend_dir)
        
        # 4. Create virtual environment
        venv_dir = backend_dir / "nerd_engine_venv"
        logger.log("⏳ Creating virtual environment...", Colors.RESET)
        
        try:
            run_command([sys.executable, "-m", "venv", str(venv_dir)], logger, cwd=str(backend_dir))
        except subprocess.CalledProcessError:
            logger.log("❌ Failed to create virtual environment.", Colors.RED)
            sys.exit(1)

        # 5. Determine paths for venv python and pip
        if platform_name == "Windows":
            venv_python = venv_dir / "Scripts" / "python.exe"
            venv_pip = venv_dir / "Scripts" / "pip.exe"
        else:
            venv_python = venv_dir / "bin" / "python"
            venv_pip = venv_dir / "bin" / "pip"

        if not venv_python.exists():
            logger.log(f"❌ Could not find python executable at {venv_python}", Colors.RED)
            sys.exit(1)

        # 6. Install Requirements
        logger.log("📦 Installing Python packages from requirements.txt...", Colors.RESET)
        requirements_file = backend_dir / "requirements.txt"
        
        failed_pkgs = []
        
        if requirements_file.exists():
            with open(requirements_file, 'r') as f:
                lines = f.readlines()
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                
                logger.log(f"🔄 Installing {line}...", Colors.YELLOW)
                try:
                    run_command([str(venv_pip), "install", line], logger, cwd=str(backend_dir))
                except subprocess.CalledProcessError:
                    failed_pkgs.append(line)
        else:
            logger.log("⚠️ requirements.txt not found!", Colors.YELLOW)

        # 7. Retry installation of failed packages without version
        still_failed_pkgs = []
        for pkg in failed_pkgs:
            pkg_name = pkg.split('==')[0].split('>=')[0].split('<=')[0].split('~=')[0]
            logger.log(f"🔄 Retrying installation of {pkg_name}...", Colors.YELLOW)
            try:
                run_command([str(venv_pip), "install", pkg_name], logger, cwd=str(backend_dir))
                logger.log(f"✅ Successfully installed {pkg_name} without version.", Colors.GREEN)
            except subprocess.CalledProcessError:
                logger.log(f"❌ Failed to install {pkg_name} again.", Colors.RED)
                still_failed_pkgs.append(pkg_name)

        # 8. Create variables.env file
        logger.log("🔧 Generating environment variables file...", Colors.RESET)
        env_content = """LLM="OpenAI"
NCBI_API_KEY=""
OPENAI_API_KEY=""
GEMINI_API_KEY=""
ELSEVIER_API_KEY=""
SPRINGER_API_KEY=""
WILEY_API_KEY=""
ENTREZ_EMAIL=""
OXFORD_API_KEY=""
OXFORD_APP_HEADER=""
GNEWS_API_KEY=""
NEWS_API_KEY=""
GUARDIAN_API_KEY=""
ADS_API_TOKEN=""
"""
        env_file = backend_dir / "variables.env"
        with open(env_file, "w") as f:
            f.write(env_content)

        # 9. Show result
        if not still_failed_pkgs:
            logger.log("")
            logger.log("✅ All packages installed successfully!", Colors.GREEN)
            logger.log("🚀 You're ready to start the server:", Colors.BLUE)
            logger.log("    python3 run.py", Colors.RESET)
        else:
            logger.log("")
            logger.log("⚠️ Some packages failed to install. Here's how to fix it:", Colors.YELLOW)
            logger.log("1️⃣ Navigate to backend directory:", Colors.BLUE)
            logger.log("    cd customnerd-backend")
            logger.log("2️⃣ Activate your environment:", Colors.BLUE)
            if platform_name == "Windows":
                logger.log("    nerd_engine_venv\\Scripts\\activate")
            else:
                logger.log("    source nerd_engine_venv/bin/activate")
            logger.log("3️⃣ Manually install the failed packages:", Colors.BLUE)
            for pkg in still_failed_pkgs:
                logger.log(f"    pip3 install {pkg}")
            logger.log("4️⃣ Then start the server:", Colors.BLUE)
            logger.log("    python3 run_uvicorn.py")

        # Final message
        logger.log("")
        logger.log("✨ Setup Complete! Tip of the Day:", Colors.GREEN)
        logger.log("👉 Never forget to hydrate and commit your code! 💧💻", Colors.YELLOW)
        logger.log(f"📁 Logs saved to: {log_file_path}", Colors.BLUE)
        
    finally:
        logger.close()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSetup cancelled by user.")
        sys.exit(1)

