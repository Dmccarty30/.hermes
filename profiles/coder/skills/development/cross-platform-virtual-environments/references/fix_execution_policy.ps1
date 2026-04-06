<![CDATA[# Fix PowerShell execution policy for virtual environment activation
# Security researcher edition - includes audit logging and safety checks

param(
    [Parameter(Mandatory=$false)]
    [string]$ProjectPath = ".",
    [Parameter(Mandatory=$false)]
    [switch]$WhatIf
)

$ErrorActionPreference = "Stop"
$LogFile = "$env:TEMP\execution_policy_fix_$(Get-Date -Format 'yyyyMMdd_HHmmss').log"

function Write-Log {
    param([string]$Message)
    $Timestamp = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    "$Timestamp - $Message" | Out-File -FilePath $LogFile -Append
    Write-Host $Message
}

function Test-SuspiciousPatterns {
    param([string]$Content)
    
    $SuspiciousPatterns = @(
        "Invoke-Expression",
        "Start-Process.*-ArgumentList",
        "DownloadFile",
        "WebClient",
        "Net.WebClient",
        "FromBase64String",
        "IEX",
        "iex",
        "powershell.*-EncodedCommand",
        "base64",
        "bypass.*-executionpolicy"
    )
    
    $found = $false
    foreach ($pattern in $SuspiciousPatterns) {
        if ($Content -match $pattern) {
            Write-Log "WARNING: Pattern '$pattern' found in script"
            $found = $true
        }
    }
    return $found
}

Write-Log "=== Execution Policy Fix Script ==="
Write-Log "Timestamp: $(Get-Date)"
Write-Log "User: $env:USERNAME"
Write-Llog "Computer: $env:COMPUTERNAME"
Write-Log "Project Path: $ProjectPath"
Write-Log "WhatIf Mode: $WhatIf"

# Resolve project path
if (-not [System.IO.Path]::IsPathRooted($ProjectPath)) {
    $ProjectPath = Join-Path (Get-Location) $ProjectPath
}
$ProjectPath = [System.IO.Path]::GetFullPath($ProjectPath)

# Current execution policy audit
Write-Log "--- Current Execution Policies ---"
$Policies = Get-ExecutionPolicy -List
foreach ($policy in $Policies) {
    Write-Log "$($policy.Scope): $($policy.ExecutionPolicy)"
}

# Check if script exists and is accessible
$ActivateScript = Join-Path $ProjectPath ".venv\Scripts\activate.ps1"
if (Test-Path $ActivateScript) {
    Write-Log "Activate script found: $ActivateScript"
    $ScriptHash = Get-FileHash $ActivateScript -Algorithm SHA256
    Write-Log "SHA256: $($ScriptHash.Hash)"
    
    # Check script content for suspicious patterns
    $Content = Get-Content $ActivateScript -Raw
    $SuspiciousFound = Test-SuspiciousPatterns -Content $Content
    
    if ($SuspiciousFound) {
        Write-Log "SECURITY ALERT: Suspicious patterns detected in activation script!"
        Write-Log "Review script content before changing execution policy."
    } else {
        Write-Log "Activate script appears clean - no suspicious patterns found."
    }
} else {
    Write-Log "ERROR: Activate script not found at $ActivateScript"
    Write-Log "Check if virtual environment exists and path is correct"
    
    # Look for alternative activation scripts
    if (Test-Path (Join-Path $ProjectPath ".venv\Scripts\activate.bat")) {
        Write-Log "Found activate.bat - can use this instead of PowerShell"
        Write-Log "Usage: .venv\Scripts\activate.bat"
    }
    if (Test-Path (Join-Path $ProjectPath ".venv\bin\activate")) {
        Write-Log "Found Linux-style activate script - use bash/WSL instead"
        Write-Log "Usage: source .venv/bin/activate"
    }
    
    exit 1
}

# Determine safe policy change
$CurrentUserPolicy = (Get-ExecutionPolicy -Scope CurrentUser).ToString()
Write-Log "CurrentUser policy: $CurrentUserPolicy"

if ($CurrentUserPolicy -eq "Restricted") {
    Write-Log "POLICY: Restricted - no scripts allowed"
    Write-Log "RECOMMENDATION: Change to RemoteSigned (local scripts OK, remote require signature)"
    
    if ($WhatIf) {
        Write-Log "WhatIf: Would change execution policy to RemoteSigned for CurrentUser"
    } else {
        $Confirmation = Read-Host "Change execution policy to RemoteSigned for CurrentUser? (Y/N)"
        if ($Confirmation -eq 'Y') {
            try {
                Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser -Force
                Write-Log "SUCCESS: Policy changed to RemoteSigned"
                
                # Verify change
                $NewPolicy = Get-ExecutionPolicy -Scope CurrentUser
                Write-Log "New CurrentUser policy: $NewPolicy"
            } catch {
                Write-Log "ERROR: Failed to change policy: $_"
                Write-Log "NOTE: May require Administrator privileges"
                Write-Log "Alternative: Run with -ExecutionPolicy Bypass flag"
            }
        } else {
            Write-Log "Policy change declined by user"
        }
    }
} elseif ($CurrentUserPolicy -eq "RemoteSigned") {
    Write-Log "POLICY: RemoteSigned - already allows local scripts"
    Write-Log "The activate script should run without policy issues"
} else {
    Write-Log "POLICY: $CurrentUserPolicy - review if appropriate for your environment"
}

# Alternative activation methods
Write-Log "--- Alternative Activation Methods ---"
Write-Log "1. Bypass policy for single session:"
Write-Log "   PowerShell -ExecutionPolicy Bypass -File `"$ActivateScript`""
Write-Log "2. Run with unrestricted scope for process only:"
Write-Log "   powershell.exe -Command `"& {Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass; & '$ActivateScript'}`""
Write-Log "3. Use Python directly (no activation):"
Write-Log "   $ProjectPath\.venv\Scripts\python.exe"
Write-Log "4. Use batch file activation:"
Write-Log "   $ProjectPath\.venv\Scripts\activate.bat"

# Test activation if policy allows
if ((Get-ExecutionPolicy -Scope CurrentUser) -notin @("Restricted", "Undefined")) {
    Write-Log "--- Testing Activation ---"
    if (-not $WhatIf) {
        try {
            # Create temporary test script that sources activation
            $TestScript = "$env:TEMP\test_activation.ps1"
            @"
# Test activation
`$OriginalPath = `$env:PATH
try {
    & '$ActivateScript'
    Write-Host "Activation successful"
    Write-Host "VIRTUAL_ENV: `$env:VIRTUAL_ENV"
    Write-Host "PATH prefix: `$(`$env:PATH.Substring(0, [math]::Min(100, `$env:PATH.Length)))..."
} catch {
    Write-Host "Activation failed: `$_"
}
`$env:PATH = `$OriginalPath
"@ | Out-File $TestScript
            
            & powershell.exe -ExecutionPolicy Bypass -File $TestScript
            Write-Log "Test completed"
            Remove-Item $TestScript -Force -ErrorAction SilentlyContinue
        } catch {
            Write-Log "Test failed: $_"
        }
    } else {
        Write-Log "WhatIf: Would test activation with bypass policy"
    }
} else {
    Write-Log "Skipping activation test due to restricted policy"
}

Write-Log "--- Security Notes ---"
Write-Log "1. RemoteSigned policy allows locally created scripts (acceptable risk for dev)"
Write-Log "2. Consider using ConstrainedLanguage mode for sensitive environments"
Write-Log "3. Audit PowerShell script execution: Get-WinEvent -LogName 'Microsoft-Windows-PowerShell/Operational'"
Write-Log "4. Use AppLocker or WDAC for additional restriction"
Write-Log "5. Regularly review virtual environment activation scripts"

Write-Log "--- Completion ---"
Write-Log "Log file: $LogFile"
Write-Log "Script complete. Review log for details."

# Output log location
Write-Host "Log saved to: $LogFile" -ForegroundColor Green]]>