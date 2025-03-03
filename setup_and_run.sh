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
host="healthnerd-db-1.chi2u60o27i6.us-west-1.rds.amazonaws.com"
port=3306
user="admin"
password="adminadmin123"
database="healthnerd"
hf_token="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"
NCBI_API_KEY="5275a4be608dedfb6723ba15fe147d4d5d09"
OPENAI_API_KEY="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"
ELSEVIER_API_KEY="edd238c129a9640cdfe057f59ae71980"
SPRINGER_API_KEY="c946184dd4ce4a8699dba3b704d94b0a"
WILEY_API_KEY="a5048b88-6fb0-4e94-b65c-03a8bc2dc651"
ENTREZ_EMAIL="syw279@nyu.edu"
OXFORD_API_KEY="b71b28bd2e5dd42e37eea26f5456fb9f"
OXFORD_APP_HEADER="4d9be369"
IEEEXPLORE_API_KEY="ummugsv8kc68uryqt5mwuxd3"
EOL

# Install required packages
echo "📦 Installing required packages..."
pip install python-dotenv pandas openai mysql-connector-python scipy PyMuPDF biopython metapub tenacity fastapi sse-starlette scikit-learn python-multipart uvicorn beautifulsoup4 json5

# Run Uvicorn Server
echo "🚀 To start the server, please run:"
echo "./run_uvicorn.sh"
