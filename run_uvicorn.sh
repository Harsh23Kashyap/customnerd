#!/bin/bash

echo "🚀 Starting Uvicorn Server..."

# Detect OS
OS=$(uname -s)
if [[ "$OS" == "Darwin" ]]; then
    PLATFORM="Mac"
elif [[ "$OS" == "Linux" ]]; then
    PLATFORM="Linux"
elif [[ "$OS" =~ MINGW64_NT|MSYS_NT|CYGWIN_NT ]]; then
    PLATFORM="Windows"
else
    echo "❌ Unsupported OS detected!"
    exit 1
fi

echo "🖥️ Detected Platform: $PLATFORM"

# Change to backend directory
if [[ -d "customnerd-backend" ]]; then
    echo "🔗 Navigating to backend directory..."
    cd customnerd-backend
else
    echo "❌ Error: 'backend' directory not found!"
    exit 1
fi

# Activate virtual environment
if [[ "$PLATFORM" == "Windows" ]]; then
    echo "🔗 Activating virtual environment..."
    source venv/Scripts/activate
    pip install pywin32
else
    echo "🔗 Activating virtual environment..."
    source venv/bin/activate
fi

# Start uvicorn server
echo "🌐 Starting server with hot reload..."
echo "⏳ Starting server... This may take a few moments."
echo "✨ Wait for the message: 'INFO:     Application startup complete'"
echo ""

# Open website in default browser
WEBSITE_FILE="../customnerd-website/index.html"
if [[ -f "$WEBSITE_FILE" ]]; then
    echo "🌐 Opening website in default browser..."
    if [[ "$PLATFORM" == "Mac" ]]; then
        open "$WEBSITE_FILE" >/dev/null 2>&1 &
    elif [[ "$PLATFORM" == "Linux" ]]; then
        if command -v xdg-open >/dev/null 2>&1; then
            xdg-open "$WEBSITE_FILE" >/dev/null 2>&1 &
        elif command -v sensible-browser >/dev/null 2>&1; then
            sensible-browser "$WEBSITE_FILE" >/dev/null 2>&1 &
        elif command -v gnome-open >/dev/null 2>&1; then
            gnome-open "$WEBSITE_FILE" >/dev/null 2>&1 &
        else
            echo "⚠️  No suitable browser opener found on Linux"
        fi
    elif [[ "$PLATFORM" == "Windows" ]]; then
        powershell.exe -NoProfile -Command "Start-Process '$WEBSITE_FILE'" >/dev/null 2>&1 &
    fi
else
    echo "⚠️  Website file not found at $WEBSITE_FILE"
fi

python3 -m uvicorn main:app --reload
