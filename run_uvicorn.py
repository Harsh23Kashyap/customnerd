import os
import sys
import subprocess
import platform
import webbrowser
import time
from pathlib import Path

# Color codes for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    RESET = '\033[0m'

    @staticmethod
    def print(text, color=RESET):
        if platform.system() == "Windows":
            print(text)
        else:
            print(f"{color}{text}{Colors.RESET}")

def main():
    Colors.print("🚀 Starting Uvicorn Server...", Colors.RESET)

    # 1. Detect OS
    os_name = platform.system()
    if os_name == "Darwin":
        platform_name = "Mac"
    elif os_name == "Linux":
        platform_name = "Linux"
    elif os_name == "Windows":
        platform_name = "Windows"
    else:
        Colors.print("❌ Unsupported OS detected!", Colors.RED)
        sys.exit(1)

    Colors.print(f"🖥️ Detected Platform: {platform_name}", Colors.RESET)

    # 2. Check and navigate to backend directory
    # Assuming script is run from customnerd/ directory
    base_dir = Path(__file__).parent.absolute()
    backend_dir = base_dir / "customnerd-backend"

    if not backend_dir.exists():
        Colors.print("❌ Error: 'customnerd-backend' directory not found!", Colors.RED)
        sys.exit(1)

    # 3. Locate virtual environment
    venv_dir = backend_dir / "nerd_engine_venv"
    if platform_name == "Windows":
        venv_python = venv_dir / "Scripts" / "python.exe"
        venv_pip = venv_dir / "Scripts" / "pip.exe"
    else:
        venv_python = venv_dir / "bin" / "python"
        venv_pip = venv_dir / "bin" / "pip"

    if not venv_python.exists():
        Colors.print(f"❌ Virtual environment not found at {venv_dir}. Please run setup_and_run.py first.", Colors.RED)
        sys.exit(1)
    
    Colors.print("🔗 Found virtual environment...", Colors.RESET)

    # Windows specific: Install pywin32 if needed
    if platform_name == "Windows":
        try:
            # Check if pywin32 is installed by trying to import win32api (part of pywin32)
            # We run this check in the venv python
            subprocess.check_call([str(venv_python), "-c", "import win32api"], stderr=subprocess.DEVNULL)
        except subprocess.CalledProcessError:
            Colors.print("Installing pywin32 for Windows...", Colors.YELLOW)
            try:
                subprocess.check_call([str(venv_pip), "install", "pywin32"])
            except subprocess.CalledProcessError:
                Colors.print("⚠️ Failed to install pywin32. Server might not run correctly.", Colors.YELLOW)

    # 4. Open website in default browser
    website_file = base_dir / "customnerd-website" / "index.html"
    if website_file.exists():
        Colors.print("🌐 Opening website in default browser...", Colors.RESET)
        webbrowser.open(f"file://{website_file.absolute()}")
    else:
        Colors.print(f"⚠️ Website file not found at {website_file}", Colors.YELLOW)

    # 5. Start uvicorn server
    Colors.print("🌐 Starting server with hot reload...", Colors.RESET)
    Colors.print("⏳ Starting server... This may take a few moments.", Colors.RESET)
    Colors.print("✨ Wait for the message: 'INFO:     Application startup complete'", Colors.RESET)
    print()

    # Change into backend dir to run uvicorn
    os.chdir(backend_dir)
    
    # We execute uvicorn via the venv python to ensure we use the venv's packages
    cmd = [str(venv_python), "-m", "uvicorn", "main:app", "--reload"]
    
    try:
        subprocess.call(cmd)
    except KeyboardInterrupt:
        print("\nServer stopped by user.")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nOperation cancelled.")
        sys.exit(1)

