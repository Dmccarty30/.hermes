#!/bin/bash
# Diagnostic and remediation script for cross-platform virtual environment issues
# Usage: ./fix_venv.sh [project_directory]

set -e

PROJECT_DIR="${1:-$(pwd)}"
LOG_FILE="/tmp/venv_fix_$(date +%Y%m%d_%H%M%S).log"

echo "=== Cross-Platform Virtual Environment Fix ===" | tee -a "$LOG_FILE"
echo "Timestamp: $(date)" | tee -a "$LOG_FILE"
echo "Project: $PROJECT_DIR" | tee -a "$LOG_FILE"
echo "User: $(whoami)" | tee -a "$LOG_FILE"
echo "OS: $(uname -a)" | tee -a "$LOG_FILE"

cd "$PROJECT_DIR" || { echo "ERROR: Cannot cd to project directory" | tee -a "$LOG_FILE"; exit 1; }

# Forensic capture of current state
echo "--- Current State ---" | tee -a "$LOG_FILE"
if [ -f ".venv/pyvenv.cfg" ]; then
    echo "pyvenv.cfg contents:" | tee -a "$LOG_FILE"
    cat .venv/pyvenv.cfg | tee -a "$LOG_FILE"
else
    echo "No .venv/pyvenv.cfg found" | tee -a "$LOG_FILE"
fi

# Detect virtual environment type
if [ -d ".venv/Scripts" ]; then
    echo "Windows-style virtual environment detected (Scripts/ directory)" | tee -a "$LOG_FILE"
    VENV_TYPE="windows"
    if [ -f ".venv/Scripts/python.exe" ]; then
        echo "Python executable: .venv/Scripts/python.exe" | tee -a "$LOG_FILE"
        file .venv/Scripts/python.exe | tee -a "$LOG_FILE"
    fi
elif [ -d ".venv/bin" ]; then
    echo "Linux-style virtual environment detected (bin/ directory)" | tee -a "$LOG_FILE"
    VENV_TYPE="linux"
    if [ -f ".venv/bin/python" ]; then
        echo "Python executable: .venv/bin/python" | tee -a "$LOG_FILE"
        file .venv/bin/python | tee -a "$LOG_FILE"
    fi
else
    echo "No virtual environment structure detected" | tee -a "$LOG_FILE"
    VENV_TYPE="none"
fi

# Check Python version compatibility
echo "--- Python Versions ---" | tee -a "$LOG_FILE"
if command -v python3 &> /dev/null; then
    SYSTEM_PYTHON=$(python3 --version 2>&1)
    echo "System Python: $SYSTEM_PYTHON" | tee -a "$LOG_FILE"
else
    echo "WARNING: python3 not found" | tee -a "$LOG_FILE"
fi

# Decision logic based on platform mismatch
echo "--- Analysis ---" | tee -a "$LOG_FILE"
CURRENT_PLATFORM=$(uname -s)
if [[ "$CURRENT_PLATFORM" == "Linux" && "$VENV_TYPE" == "windows" ]]; then
    echo "ISSUE: Windows virtual environment being used in Linux/WSL" | tee -a "$LOG_FILE"
    echo "CAUSE: Virtual environment created on Windows, now accessing from WSL/Linux" | tee -a "$LOG_FILE"
    echo "IMPACT: PowerShell activation fails, Windows binaries unusable in Linux" | tee -a "$LOG_FILE"
    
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
            if [ -f "requirements.txt" ]; then
                pip install -r requirements.txt 2>&1 | tee -a "$LOG_FILE"
            elif [ -f "pyproject.toml" ]; then
                pip install -e . 2>&1 | tee -a "$LOG_FILE"
            fi
        fi
        echo "SUCCESS: New Linux virtual environment created" | tee -a "$LOG_FILE"
        echo "Activate with: source $PROJECT_DIR/.venv/bin/activate" | tee -a "$LOG_FILE"
    else
        echo "Keeping Windows venv. Alternative activation methods:" | tee -a "$LOG_FILE"
        echo "1. Use PowerShell from Windows host:" | tee -a "$LOG_FILE"
        echo "   PowerShell -ExecutionPolicy Bypass -Command \"& '\\\\wsl.localhost\\Ubuntu$PROJECT_DIR\\.venv\\Scripts\\activate.ps1'\"" | tee -a "$LOG_FILE"
        echo "2. Change execution policy:" | tee -a "$LOG_FILE"
        echo "   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser" | tee -a "$LOG_FILE"
        echo "3. Use Python directly:" | tee -a "$LOG_FILE"
        echo "   python.exe = \\\\wsl.localhost\\Ubuntu$PROJECT_DIR\\.venv\\Scripts\\python.exe" | tee -a "$LOG_FILE"
    fi
elif [[ "$CURRENT_PLATFORM" == "MINGW"* || "$CURRENT_PLATFORM" == "CYGWIN"* || "$CURRENT_PLATFORM" == "MSYS"* ]] && [[ "$VENV_TYPE" == "linux" ]]; then
    echo "ISSUE: Linux virtual environment being used in Windows/Git Bash" | tee -a "$LOG_FILE"
    echo "CAUSE: Virtual environment created in WSL/Linux, now accessing from Windows" | tee -a "$LOG_FILE"
    echo "IMPACT: Linux binaries unusable in Windows" | tee -a "$LOG_FILE"
    
    read -p "Recreate Windows-compatible virtual environment? (y/N): " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        echo "Recreating virtual environment for Windows..." | tee -a "$LOG_FILE"
        rm -rf .venv
        if command -v uv &> /dev/null; then
            echo "Using uv sync..." | tee -a "$LOG_FILE"
            uv sync --python 3.12 2>&1 | tee -a "$LOG_FILE"
        else
            echo "Using python -m venv..." | tee -a "$LOG_FILE"
            python -m venv .venv 2>&1 | tee -a "$LOG_FILE"
            .venv\\Scripts\\activate
            if [ -f "requirements.txt" ]; then
                pip install -r requirements.txt 2>&1 | tee -a "$LOG_FILE"
            elif [ -f "pyproject.toml" ]; then
                pip install -e . 2>&1 | tee -a "$LOG_FILE"
            fi
        fi
        echo "SUCCESS: New Windows virtual environment created" | tee -a "$LOG_FILE"
        echo "Activate with: $PROJECT_DIR\\.venv\\Scripts\\activate.ps1" | tee -a "$LOG_FILE"
    fi
elif [ "$VENV_TYPE" == "linux" ]; then
    echo "Linux virtual environment detected - checking health..." | tee -a "$LOG_FILE"
    if [ -f ".venv/bin/activate" ]; then
        echo "Environment appears valid." | tee -a "$LOG_FILE"
        echo "Activate with: source $PROJECT_DIR/.venv/bin/activate" | tee -a "$LOG_FILE"
    else
        echo "WARNING: Missing activation script" | tee -a "$LOG_FILE"
    fi
elif [ "$VENV_TYPE" == "windows" ]; then
    echo "Windows virtual environment detected - checking health..." | tee -a "$LOG_FILE"
    if [ -f ".venv/Scripts/activate.ps1" ]; then
        echo "Environment appears valid." | tee -a "$LOG_FILE"
        echo "Activate with PowerShell: & '$PROJECT_DIR\\.venv\\Scripts\\activate.ps1'" | tee -a "$LOG_FILE"
    else
        echo "WARNING: Missing activation script" | tee -a "$LOG_FILE"
    fi
else
    echo "No virtual environment found. Creating new one..." | tee -a "$LOG_FILE"
    if command -v uv &> /dev/null; then
        uv sync --python 3.12 2>&1 | tee -a "$LOG_FILE"
    else
        if [[ "$CURRENT_PLATFORM" == "Linux" ]]; then
            python3 -m venv .venv 2>&1 | tee -a "$LOG_FILE"
        else
            python -m venv .venv 2>&1 | tee -a "$LOG_FILE"
        fi
        if [[ "$CURRENT_PLATFORM" == "Linux" ]]; then
            source .venv/bin/activate
        else
            .venv\\Scripts\\activate
        fi
        if [ -f "requirements.txt" ]; then
            pip install -r requirements.txt 2>&1 | tee -a "$LOG_FILE"
        elif [ -f "pyproject.toml" ]; then
            pip install -e . 2>&1 | tee -a "$LOG_FILE"
        fi
    fi
    echo "SUCCESS: Virtual environment created" | tee -a "$LOG_FILE"
fi

# Security validation
echo "--- Security Validation ---" | tee -a "$LOG_FILE"
if [ -f ".venv/bin/activate" ] || [ -f ".venv/Scripts/activate.ps1" ]; then
    echo "Checking activation script permissions and integrity..." | tee -a "$LOG_FILE"
    if [ -f ".venv/bin/activate" ]; then
        ls -la .venv/bin/activate | tee -a "$LOG_FILE"
        # Check for suspicious patterns (curl, wget, eval)
        if grep -q -E "(curl|wget|eval|bash -c|sh -c)" .venv/bin/activate; then
            echo "WARNING: Suspicious pattern in activate script!" | tee -a "$LOG_FILE"
            grep -E "(curl|wget|eval|bash -c|sh -c)" .venv/bin/activate | tee -a "$LOG_FILE"
        fi
    fi
    if [ -f ".venv/Scripts/activate.ps1" ]; then
        ls -la .venv/Scripts/activate.ps1 | tee -a "$LOG_FILE"
        if grep -q -E "(Invoke-Expression|Start-Process|DownloadFile|WebClient|Net.WebClient|FromBase64String|IEX|iex)" .venv/Scripts/activate.ps1; then
            echo "WARNING: Suspicious PowerShell pattern!" | tee -a "$LOG_FILE"
            grep -E "(Invoke-Expression|Start-Process|DownloadFile|WebClient|Net.WebClient|FromBase64String|IEX|iex)" .venv/Scripts/activate.ps1 | tee -a "$LOG_FILE"
        fi
    fi
fi

echo "--- Fix Complete ---" | tee -a "$LOG_FILE"
echo "Log saved to: $LOG_FILE" | tee -a "$LOG_FILE"
echo "Forensic artifacts preserved in log" | tee -a "$LOG_FILE"