#!/bin/bash

# Color Codes
GREEN=$(tput setaf 2)
RED=$(tput setaf 1)
YELLOW=$(tput setaf 3)
BLUE=$(tput setaf 4)
RESET=$(tput sgr0)

echo -e "${BLUE}🚀 Welcome to the CustomNerd Backend Setup Wizard!${RESET}"
echo "✨ Let's get your environment up and running..."

# Ensure Python is available before continuing
ensure_python() {
    if command -v python3 >/dev/null 2>&1; then
        PYTHON_CMD="python3"
        return 0
    elif command -v python >/dev/null 2>&1; then
        PYTHON_CMD="python"
        return 0
    fi

    echo -e "${YELLOW}⚠️ Python interpreter not found. Attempting to install...${RESET}"

    case "$PLATFORM" in
        "Mac")
            if command -v brew >/dev/null 2>&1; then
                echo "🛠️ Installing Python via Homebrew..."
                brew install python >/dev/null
            else
                echo "${RED}❌ Homebrew is not installed. Please install Homebrew from https://brew.sh and rerun this script.${RESET}"
                return 1
            fi
            ;;
        "Linux")
            if command -v apt-get >/dev/null 2>&1; then
                sudo apt-get update && sudo apt-get install -y python3 python3-venv python3-pip
            elif command -v dnf >/dev/null 2>&1; then
                sudo dnf install -y python3 python3-venv python3-pip
            elif command -v yum >/dev/null 2>&1; then
                sudo yum install -y python3
            elif command -v pacman >/dev/null 2>&1; then
                sudo pacman -Sy python
            else
                echo "${RED}❌ Could not detect a supported package manager. Please install Python manually and rerun this script.${RESET}"
                return 1
            fi
            ;;
        "Windows")
            echo "${RED}❌ Python is required but not installed. Please install it from https://www.python.org/downloads/ or via the Microsoft Store, then rerun this script.${RESET}"
            return 1
            ;;
        *)
            echo "${RED}❌ Unsupported platform for automatic Python installation.${RESET}"
            return 1
            ;;
    esac

    if command -v python3 >/dev/null 2>&1; then
        PYTHON_CMD="python3"
        return 0
    elif command -v python >/dev/null 2>&1; then
        PYTHON_CMD="python"
        return 0
    fi

    echo "${RED}❌ Python installation failed. Please install Python manually and rerun this script.${RESET}"
    return 1
}

# Detect OS
OS=$(uname -s)
if [[ "$OS" == "Darwin" ]]; then
    PLATFORM="Mac"
    echo "🍎 Running on macOS..."
elif [[ "$OS" == "Linux" ]]; then
    PLATFORM="Linux"
    echo "🐧 Running on Linux..."
elif [[ "$OS" =~ MINGW64_NT|MSYS_NT|CYGWIN_NT ]]; then
    PLATFORM="Windows"
    echo "🪟 Running on Windows..."
else
    echo "${RED}❌ Unsupported OS detected!${RESET}"
    exit 1
fi

if ! ensure_python; then
    exit 1
fi

# Change to backend directory
if [[ -d "customnerd-backend" ]]; then
    cd customnerd-backend
else
    echo "${RED}❌ 'customnerd-backend' directory not found!${RESET}"
    exit 1
fi

# Confirm environment creation
echo "⏳ Creating virtual environment..."
"$PYTHON_CMD" -m venv venv

# Activate Virtual Environment
echo "⚙️ Activating virtual environment..."
if [[ "$PLATFORM" == "Windows" ]]; then
    ACTIVATE_PATH="venv/Scripts/activate"
else
    ACTIVATE_PATH="venv/bin/activate"
fi

if [[ -f "$ACTIVATE_PATH" ]]; then
    source "$ACTIVATE_PATH"
else
    echo "${RED}❌ Could not find activation script at $ACTIVATE_PATH${RESET}"
    exit 1
fi
# Install Requirements
echo "📦 Installing Python packages from requirements.txt..."
REQUIREMENTS_FILE="requirements.txt"
FAILED_PKGS=()

while IFS= read -r package || [ -n "$package" ]; do
    [[ -z "$package" || "$package" == \#* ]] && continue
    echo -e "🔄 Installing ${YELLOW}$package${RESET}..."
    if ! pip install "$package"; then
        FAILED_PKGS+=("$package")
    fi
done < "$REQUIREMENTS_FILE"

# Retry installation of failed packages without version
for pkg in "${FAILED_PKGS[@]}"; do
    pkg_name="${pkg%%=*}"  # Extract package name without version
    echo -e "🔄 Retrying installation of ${YELLOW}$pkg_name${RESET}..."
    if pip install "$pkg_name"; then
        echo -e "${GREEN}✅ Successfully installed ${YELLOW}$pkg_name${RESET} without version."
        # Remove the package from the failed list if installation is successful
        FAILED_PKGS=("${FAILED_PKGS[@]/$pkg}")  # Remove the successfully installed package
    else
        echo -e "${RED}❌ Failed to install ${YELLOW}$pkg_name${RESET} again."
    fi
done

# Create .env file
echo "🔧 Generating environment variables file..."
cat <<EOL > variables.env
LLM="OpenAI"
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
EOL

# Show result
if [[ ${#FAILED_PKGS[@]} -eq 0 ]]; then
    echo -e "\n${GREEN}✅ All packages installed successfully!${RESET}"
    echo -e "${BLUE}🚀 You're ready to start the server:${RESET}"
    echo "    ./run_uvicorn.sh"
else
    echo -e "\n${YELLOW}⚠️ Some packages failed to install. Here's how to fix it:${RESET}"
    echo -e "${BLUE}1️⃣ Navigate to backend directory (if not already there):${RESET}"
    echo "    cd customnerd-backend"
    echo -e "${BLUE}2️⃣ Activate your environment:${RESET}"
    if [[ "$PLATFORM" == "Windows" ]]; then
        echo "    venv\\Scripts\\activate"
    else
        echo "    source venv/bin/activate"
    fi
    echo -e "${BLUE}3️⃣ Manually install the failed packages:${RESET}"
    for pkg in "${FAILED_PKGS[@]}"; do
        if [[ -n "$pkg" ]]; then
            echo "    pip install $pkg"
        fi
    done
    echo -e "${BLUE}4️⃣ Then start the server:${RESET}"
    echo "    ./run_uvicorn.sh"
fi

# Final message
echo -e "\n${GREEN}✨ Setup Complete! Tip of the Day:${RESET}"
echo "👉 ${YELLOW}Never forget to hydrate and commit your code! 💧💻${RESET}"
