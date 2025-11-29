import os
import sys
import subprocess
import platform
import shutil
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
            # Simple fallback for Windows if ANSI codes aren't supported by default
            # (though modern Windows terminals often support them)
            print(text)
        else:
            print(f"{color}{text}{Colors.RESET}")

def main():
    Colors.print("🚀 Welcome to the CustomNerd Backend Setup Wizard!", Colors.BLUE)
    Colors.print("✨ Let's get your environment up and running...", Colors.RESET)

    # 1. Detect OS and Platform
    os_name = platform.system()
    if os_name == "Darwin":
        platform_name = "Mac"
        Colors.print("🍎 Running on macOS...", Colors.RESET)
    elif os_name == "Linux":
        platform_name = "Linux"
        Colors.print("🐧 Running on Linux...", Colors.RESET)
    elif os_name == "Windows":
        platform_name = "Windows"
        Colors.print("🪟 Running on Windows...", Colors.RESET)
    else:
        Colors.print("❌ Unsupported OS detected!", Colors.RED)
        sys.exit(1)

    # 2. Check and navigate to backend directory
    # Assuming script is run from customnerd/ directory
    base_dir = Path(__file__).parent.absolute()
    backend_dir = base_dir / "customnerd-backend"

    if not backend_dir.exists():
        Colors.print(f"❌ '{backend_dir.name}' directory not found!", Colors.RED)
        sys.exit(1)

    os.chdir(backend_dir)
    
    # 3. Create virtual environment
    venv_dir = backend_dir / "nerd_engine_venv"
    Colors.print("⏳ Creating virtual environment...", Colors.RESET)
    
    try:
        subprocess.check_call([sys.executable, "-m", "venv", str(venv_dir)])
    except subprocess.CalledProcessError:
        Colors.print("❌ Failed to create virtual environment.", Colors.RED)
        sys.exit(1)

    # 4. Determine paths for venv python and pip
    if platform_name == "Windows":
        venv_python = venv_dir / "Scripts" / "python.exe"
        venv_pip = venv_dir / "Scripts" / "pip.exe"
    else:
        venv_python = venv_dir / "bin" / "python"
        venv_pip = venv_dir / "bin" / "pip"

    if not venv_python.exists():
        Colors.print(f"❌ Could not find python executable at {venv_python}", Colors.RED)
        sys.exit(1)

    # 5. Install Requirements
    Colors.print("📦 Installing Python packages from requirements.txt...", Colors.RESET)
    requirements_file = backend_dir / "requirements.txt"
    
    failed_pkgs = []
    
    if requirements_file.exists():
        with open(requirements_file, 'r') as f:
            lines = f.readlines()
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            
            Colors.print(f"🔄 Installing {line}...", Colors.YELLOW)
            try:
                subprocess.check_call([str(venv_pip), "install", line])
            except subprocess.CalledProcessError:
                failed_pkgs.append(line)
    else:
        Colors.print("⚠️ requirements.txt not found!", Colors.YELLOW)

    # 6. Retry installation of failed packages without version
    still_failed_pkgs = []
    for pkg in failed_pkgs:
        pkg_name = pkg.split('==')[0].split('>=')[0].split('<=')[0].split('~=')[0]
        Colors.print(f"🔄 Retrying installation of {pkg_name}...", Colors.YELLOW)
        try:
            subprocess.check_call([str(venv_pip), "install", pkg_name])
            Colors.print(f"✅ Successfully installed {pkg_name} without version.", Colors.GREEN)
        except subprocess.CalledProcessError:
            Colors.print(f"❌ Failed to install {pkg_name} again.", Colors.RED)
            still_failed_pkgs.append(pkg_name)

    # 7. Create variables.env file
    Colors.print("🔧 Generating environment variables file...", Colors.RESET)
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

    # 8. Show result
    if not still_failed_pkgs:
        print()
        Colors.print("✅ All packages installed successfully!", Colors.GREEN)
        Colors.print("🚀 You're ready to start the server:", Colors.BLUE)
        Colors.print("    python3 run_uvicorn.py", Colors.RESET)
    else:
        print()
        Colors.print("⚠️ Some packages failed to install. Here's how to fix it:", Colors.YELLOW)
        Colors.print("1️⃣ Navigate to backend directory:", Colors.BLUE)
        print("    cd customnerd-backend")
        Colors.print("2️⃣ Activate your environment:", Colors.BLUE)
        if platform_name == "Windows":
            print("    nerd_engine_venv\\Scripts\\activate")
        else:
            print("    source nerd_engine_venv/bin/activate")
        Colors.print("3️⃣ Manually install the failed packages:", Colors.BLUE)
        for pkg in still_failed_pkgs:
            print(f"    pip3 install {pkg}")
        Colors.print("4️⃣ Then start the server:", Colors.BLUE)
        print("    python3 run_uvicorn.py")

    # Final message
    print()
    Colors.print("✨ Setup Complete! Tip of the Day:", Colors.GREEN)
    Colors.print("👉 Never forget to hydrate and commit your code! 💧💻", Colors.YELLOW)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nSetup cancelled by user.")
        sys.exit(1)

