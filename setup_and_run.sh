#!/bin/bash

echo "🚀 Starting Backend Setup..."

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
    echo "❌ Unsupported OS detected!"
    exit 1
fi

echo "🖥️ Detected Platform: $PLATFORM"

# Change to backend directory
if [[ -d "customnerd-backend" ]]; then
    cd customnerd-backend
else
    echo "❌ Error: 'customnerd-backend' directory not found!"
    exit 1
fi

# Create virtual environment (Python 3.12)
echo "🐍 Setting up Python Virtual Environment..."
if [[ "$PLATFORM" == "Windows" ]]; then
    python -m venv venv
else
    python3 -m venv venv
fi

# Activate Virtual Environment
if [[ "$PLATFORM" == "Mac" || "$PLATFORM" == "Linux" ]]; then
    if [[ -f "venv/bin/activate" ]]; then
        source venv/bin/activate
    else
        echo "❌ Error: Virtual environment not found at venv/bin/activate!"
        exit 1
    fi
elif [[ "$PLATFORM" == "Windows" ]]; then
    if [[ -f "venv/Scripts/activate" ]]; then
        source venv/Scripts/activate
    else
        echo "❌ Error: Virtual environment not found at venv/Scripts/activate!"
        exit 1
    fi
fi

# Install dependencies
echo "📦 Installing Dependencies..."
pip install -r requirements.txt

# Create Environment Variables File
echo "🔧 Setting Up Environment Variables..."
cat <<EOL > variables.env
NCBI_API_KEY=""
OPENAI_API_KEY=""
ELSEVIER_API_KEY=""
SPRINGER_API_KEY=""
WILEY_API_KEY=""
ENTREZ_EMAIL=""
OXFORD_API_KEY=""
OXFORD_APP_HEADER=""
EOL

# Install required packages
echo "📦 Installing required packages..."
pip install python-dotenv pandas openai mysql-connector-python scipy PyMuPDF biopython metapub tenacity fastapi sse-starlette scikit-learn python-multipart uvicorn beautifulsoup4 json5

# Run Uvicorn Server
echo "🚀 To start the server, please run:"
echo "./run_uvicorn.sh"
