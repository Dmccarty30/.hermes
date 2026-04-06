#!/bin/bash
# Fix cross-platform virtual environment issues for crawl4ai
# Security researcher edition - includes validation and forensic logging

set -e

PROJECT_DIR="/home/sweetpc/.hermes/workspace/v3/crawl4aiv1/crawl4ai"
LOG_FILE="/tmp/venv_fix_$(date +%Y%m%d_%H%M%S).log"

echo "=== Virtual Environment Fix Script ===" | tee -a "$LOG_FILE"
echo "Timestamp: $(date)" | tee -a "$LOG_FILE"
echo "Project: $PROJECT_DIR" | tee -a "$LOG_FILE"
echo "User: $(whoami)" | tee -a "$LOG_FILE"
echo "OS: $(uname -a)" | tee -a "$LOG_FILE"

cd "$PROJECT_DIR" || { echo "ERROR: Cannot cd to project directory"; exit 1; }

# Forensic capture of current state
echo "--- Current State ---" | tee -a "$LOG_FILE"
if [ -f ".venv/pyvenv.cfg" ]; then
    echo "pyvenv.cfg:" | tee -a "$LOG_FILE"
    cat .venv/pyvenv.cfg | tee -a "$LOG_FILE"
else
    echo "No .venv/pyvenv.cfg found" | tee -a "$LOG_FILE"
fi

if [ -d ".venv/Scripts" ]; then
    echo "Windows-style venv detected (Scripts/)" | tee -a "$LOG_FILE"
    VENV_TYPE="windows"
elif [ -d ".venv/bin" ]; then
    echo "Linux-style venv detected (bin/)" | tee -a "$LOG_FILE"
    VENV_TYPE="linux"
else
    echo "No virtual environment structure detected" | tee -a "$LOG_FILE"
    VENV_TYPE="none"
fi

# Check Python version compatibility
echo "--- Python Versions ---" | tee -a "$LOG_FILE"
if command -v python3 &> /dev/null; then
    SYSTEM_PYTHON=$(python3 --version)
    echo "System Python: $SYSTEM_PYTHON" | tee -a "$LOG_FILE"
else
    echo "WARNING: python3 not found" | tee -a "$LOG_FILE"
fi

if [ "$VENV_TYPE" = "windows" ] && [ -f ".venv/Scripts/python.exe" ]; then
    echo "Windows venv Python: $(.venv/Scripts/python.exe --version 2>&1)" | tee -a "$LOG_FILE"
elif [ "$VENV_TYPE" = "linux" ] && [ -f ".venv/bin/python" ]; then
    echo "Linux venv Python: $(.venv/bin/python --version 2>&1)" | tee -a "$LOG_FILE"
fi

# Decision logic
echo "--- Analysis ---" | tee -a "$LOG_FILE"
if [ "$VENV_TYPE" = "windows" ]; then
    echo "ISSUE: Windows virtual environment being used in WSL/Linux" | tee -a "$LOG_FILE"
    echo "CAUSE: uv or venv created on Windows, now accessing from WSL" | tee -a "$LOG_FILE"
    echo "IMPACT: PowerShell activation fails, Windows binaries unusable" | tee -a "$LOG_FILE"
    
    read -p "Recreate Linux-compatible virtual environment? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Recreating virtual environment for Linux..." | tee -a "$LOG_FILE"
        rm -rf .venv
        if command -v uv &> /dev/null; then
            echo "Using uv sync..." | tee -a "$LOG_FILE"
            uv sync --python 3.12 2>&1 | tee -a "$LOG_FILE"
        else
            echo "Using python -m venv..." | tee -a "$LOG_FILE"
            python3 -m venv .venv 2>&1 | tee -a "$LOG_FILE"
            source .venv/bin/activate
            pip install -e . 2>&1 | tee -a "$LOG_FILE"
        fi
        echo "SUCCESS: New Linux virtual environment created" | tee -a "$LOG_FILE"
        echo "Activate with: source $PROJECT_DIR/.venv/bin/activate" | tee -a "$LOG_FILE"
    else
        echo "Keeping Windows venv. Alternative activation methods:" | tee -a "$LOG_FILE"
        echo "1. Use PowerShell from Windows host:" | tee -a "$LOG_FILE"
        echo "   PowerShell -ExecutionPolicy Bypass -Command \"& '\\\\wsl.localhost\\Ubuntu$PROJECT_DIR\\.venv\\Scripts\\activate.ps1'\""
        echo "2. Change execution policy:" | tee -a "$LOG_FILE"
        echo "   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser"
        echo "3. Use Python directly:" | tee -a "$LOG_FILE"
        echo "   python.exe = \\\\wsl.localhost\\Ubuntu$PROJECT_DIR\\.venv\\Scripts\\python.exe"
    fi
elif [ "$VENV_TYPE" = "linux" ]; then
    echo "Linux virtual environment detected - checking health..." | tee -a "$LOG_FILE"
    if [ -f ".venv/bin/activate" ]; then
        echo "Environment appears valid." | tee -a "$LOG_FILE"
        echo "Activate with: source $PROJECT_DIR/.venv/bin/activate" | tee -a "$LOG_FILE"
    else
        echo "WARNING: Missing activation script" | tee -a "$LOG_FILE"
    fi
else
    echo "No virtual environment found. Creating new one..." | tee -a "$LOG_FILE"
    if command -v uv &> /dev/null; then
        uv sync --python 3.12 2>&1 | tee -a "$LOG_FILE"
    else
        python3 -m venv .venv 2>&1 | tee -a "$LOG_FILE"
        source .venv/bin/activate
        pip install -e . 2>&1 | tee -a "$LOG_FILE"
    fi
    echo "SUCCESS: Virtual environment created" | tee -a "$LOG_FILE"
fi

# Security validation
echo "--- Security Validation ---" | tee -a "$LOG_FILE"
if [ -f ".venv/bin/activate" ] || [ -f ".venv/Scripts/activate.ps1" ]; then
    echo "Checking activation script permissions..." | tee -a "$LOG_FILE"
    if [ -f ".venv/bin/activate" ]; then
        ls -la .venv/bin/activate | tee -a "$LOG_FILE"
        # Check for suspicious patterns (curl, wget, eval)
        if grep -q -E "(curl|wget|eval|bash -c)" .venv/bin/activate; then
            echo "WARNING: Suspicious pattern in activate script!" | tee -a "$LOG_FILE"
        fi
    fi
    if [ -f ".venv/Scripts/activate.ps1" ]; then
        ls -la .venv/Scripts/activate.ps1 | tee -a "$LOG_FILE"
        if grep -q -E "(Invoke-Expression|Start-Process|DownloadFile)" .venv/Scripts/activate.ps1; then
            echo "WARNING: Suspicious PowerShell pattern!" | tee -a "$LOG_FILE"
        fi
    fi
fi

echo "--- Fix Complete ---" | tee -a "$LOG_FILE"
echo "Log saved to: $LOG_FILE" | tee -a "$LOG_FILE"
echo "Forensic artifacts preserved in log" | tee -a "$LOG_FILE"