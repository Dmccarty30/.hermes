---
name: cross-platform-virtual-environments
description: Debug and fix virtual environment issues across WSL/Windows boundaries, including PowerShell execution policy errors, platform incompatibility, and cross-platform path resolution
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [WSL, Windows, Python, Virtual-Environment, PowerShell, Debugging]
    related_skills: [root-cause-tracing, systematic-debugging, verification-before-completion]
---

# Cross-Platform Virtual Environments

Debug and fix virtual environment issues when working across WSL (Windows Subsystem for Linux) and Windows boundaries. Common problems include PowerShell execution policy errors, platform-incompatible Python binaries, and cross-platform path resolution failures.

## When to Use

Use this skill when encountering:
- PowerShell errors: "File cannot be loaded. The file is not digitally signed"
- Windows virtual environment binaries in WSL (`.exe` files instead of Linux ELF binaries)
- Path resolution issues with `\\wsl.localhost` or `/mnt/c/` mounts
- Activation scripts failing due to cross-platform incompatibility
- Python interpreter mismatches between WSL and Windows

## Root Cause Analysis Pattern

### Symptom Analysis
```
Error: File \\\\wsl.localhost\\Ubuntu\\home\\user\\project\\.venv\\Scripts\\activate.ps1 cannot be loaded. The file is not digitally signed.
```

### Forensic Investigation Steps

1. **Check virtual environment platform:**
   ```bash
   # Linux/WSL side
   ls -la .venv/Scripts/  # Windows venv has .exe files
   ls -la .venv/bin/      # Linux venv has ELF binaries
   
   # Critical: Check pyvenv.cfg
   cat .venv/pyvenv.cfg
   # Look for: home = C:\\Users\\... (Windows) vs /usr/bin/python (Linux)
   ```

2. **Identify execution context:**
   ```bash
   # Where is the script being executed?
   echo $OSTYPE
   uname -a
   # PowerShell on Windows vs bash on WSL
   ```

3. **Check PowerShell execution policy:**
   ```powershell
   Get-ExecutionPolicy -List
   # Restricted = no scripts, RemoteSigned = local scripts OK
   ```

4. **Verify path compatibility:**
   ```bash
   # WSL path: /home/user/project/.venv/Scripts/activate.ps1
   # Windows path via WSL: \\\\wsl.localhost\\Ubuntu\\home\\user\\project\\.venv\\Scripts\\activate.ps1
   # Check if path exists from both contexts
   ```

## Common Root Causes

### 1. Cross-Platform Virtual Environment
**Problem:** Virtual environment created on one platform, used on another
- Windows venv in WSL: `.exe` files, `Scripts/` directory, Windows Python path
- Linux venv on Windows: ELF binaries, `bin/` directory, Linux Python path

**Detection:**
```bash
# Check pyvenv.cfg for platform clues
grep -i "home" .venv/pyvenv.cfg
# Windows: home = C:\\Users\\...
# Linux: home = /usr/bin/python3
```

### 2. PowerShell Execution Policy
**Problem:** Default `Restricted` or `RemoteSigned` policy blocks `.ps1` scripts

**Impact:** Scripts from WSL paths treated as "remote" requiring digital signature

**Detection:**
```powershell
# From PowerShell (Windows side)
Get-ExecutionPolicy -Scope CurrentUser
# Restricted = blocked, RemoteSigned = local scripts OK
```

### 3. Path Translation Issues
**Problem:** `\\wsl.localhost` paths not properly resolved

**Impact:** PowerShell sees WSL paths as network locations, applies stricter security

**Detection:**
```powershell
# Test path accessibility
Test-Path "\\\\wsl.localhost\\Ubuntu\\home\\user\\project\\.venv\\Scripts\\activate.ps1"
```

## Remediation Strategies

### Option 1: Fix PowerShell Execution Policy
```powershell
# Safe: Allow local scripts only
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Verify
Get-ExecutionPolicy -List

# One-time bypass for testing
PowerShell -ExecutionPolicy Bypass -File "\\\\wsl.localhost\\...\\activate.ps1"
```

**Security Notes:**
- `RemoteSigned` allows locally created scripts (acceptable for development)
- Avoid `Unrestricted` in production environments
- Consider `-Scope Process` for temporary bypass

### Option 2: Recreate Platform-Compatible Virtual Environment
```bash
# For WSL/Linux usage
cd /path/to/project
rm -rf .venv

# Using uv (if available)
uv sync --python 3.12

# Using standard venv
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Option 3: Use Python Directly (No Activation)
```bash
# Windows venv from WSL (not recommended but works)
/home/user/project/.venv/Scripts/python.exe -c "import sys; print(sys.version)"

# Linux venv
/home/user/project/.venv/bin/python -c "import sys; print(sys.version)"
```

### Option 4: Cross-Platform Activation Wrapper
Create `activate_crossplatform.sh`:
```bash
#!/bin/bash
# Cross-platform virtual environment activation

PROJECT_DIR="/home/user/project"

if [[ -f "$PROJECT_DIR/.venv/bin/activate" ]]; then
    # Linux venv
    source "$PROJECT_DIR/.venv/bin/activate"
    echo "Activated Linux virtual environment"
elif [[ -f "$PROJECT_DIR/.venv/Scripts/activate.ps1" ]]; then
    # Windows venv - use PowerShell from WSL
    echo "Windows virtual environment detected"
    echo "Run from PowerShell:"
    echo "  & '\\\\wsl.localhost\\Ubuntu$PROJECT_DIR\\.venv\\Scripts\\activate.ps1'"
    echo "Or change execution policy:"
    echo "  Set-ExecutionPolicy RemoteSigned -Scope CurrentUser"
else
    echo "No virtual environment found"
    exit 1
fi
```

## Security Implications

### 1. Execution Policy Bypass
- Changing to `Unrestricted` lowers security posture
- `RemoteSigned` is safer but still allows local script execution
- Consider application control (AppLocker) for production systems

### 2. Cross-Platform Attack Surface
- WSL-Windows bridge enables path traversal: `\\wsl.localhost\Ubuntu\etc\passwd`
- PowerShell scripts from untrusted WSL locations
- Environment variable leakage between platforms

### 3. Forensic Artifacts to Capture
```bash
# For security investigations
cat .venv/pyvenv.cfg
sha256sum .venv/Scripts/activate.ps1
ls -la .venv/Scripts/  # Check file permissions
grep -r "eval\|curl\|wget" .venv/Scripts/  # Suspicious patterns
```

## Verification Commands

### Pre-Fix Validation
```bash
# 1. Check virtual environment type
file .venv/Scripts/python.exe 2>/dev/null || file .venv/bin/python3 2>/dev/null

# 2. Verify Python compatibility
.venv/Scripts/python.exe --version 2>/dev/null || .venv/bin/python3 --version 2>/dev/null

# 3. Check activation script integrity
sha256sum .venv/Scripts/activate.ps1 2>/dev/null || sha256sum .venv/bin/activate 2>/dev/null
```

### Post-Fix Validation
```bash
# 1. Test activation
source .venv/bin/activate  # Linux
# OR from PowerShell:
# & '\\wsl.localhost\Ubuntu\...\.venv\Scripts\activate.ps1'

# 2. Verify environment
which python
python --version
echo $VIRTUAL_ENV  # Should be set

# 3. Test imports
python -c "import sys; print(sys.prefix == sys.base_prefix)"
# False = in virtual environment, True = not in virtual environment
```

## Troubleshooting Checklist

- [ ] Check `pyvenv.cfg` for platform mismatch
- [ ] Verify PowerShell execution policy
- [ ] Test path accessibility from both platforms
- [ ] Check Python interpreter compatibility
- [ ] Validate activation script permissions
- [ ] Consider recreation vs. policy change trade-offs

## Related Tools

- **uv**: Cross-platform Python package manager, handles venv creation correctly
- **pyenv**: Python version management, can create platform-specific installations
- **Windows Terminal**: Better integration between PowerShell and WSL
- **VS Code Remote - WSL**: Development entirely within WSL context

## Best Practices

1. **Consistent Platform:** Develop entirely within WSL or Windows, not both
2. **Project Isolation:** Keep virtual environments within project directories
3. **Documentation:** Note platform requirements in README
4. **CI/CD:** Test on both platforms if cross-platform deployment required
5. **Security:** Regular audit of activation scripts and execution policies

## Example Fix Script

See `fix_venv.sh` in the references directory for a complete diagnostic and remediation script.

## References

- [PowerShell Execution Policies](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.security/set-executionpolicy)
- [WSL Filesystem Integration](https://learn.microsoft.com/en-us/windows/wsl/filesystems)
- [Python venv Documentation](https://docs.python.org/3/library/venv.html)
- [uv Documentation](https://docs.astral.sh/uv/)