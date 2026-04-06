---
name: hermes-profile-creation-workaround
category: development
description: Workaround for creating Hermes Agent profiles when automated methods fail (timeouts, --clone-all issues)
triggers:
  - When creating Hermes Agent profiles with complex configurations
  - When `--clone-all` flag causes timeouts
  - When need to manually migrate configuration between profiles
  - When creating specialized profiles for different purposes (coder, security, research)
usage_instructions: |
  Use this skill when creating new Hermes Agent profiles, especially when:
  1. The `--clone-all` flag times out or fails
  2. You need to create a profile with specific tool configurations
  3. You want to migrate configuration from existing profile manually
  4. Creating specialized profiles for different use cases

  This provides a reliable manual workflow when automated methods fail.
---

# Hermes Profile Creation Workaround

## Problem
Hermes Agent's automated profile creation (`--clone-all`) can timeout or fail when dealing with complex configurations, large skill libraries, or extensive session histories.

## Solution: Manual Profile Creation Workflow

### 1. Check Existing Profiles
```bash
hermes profile list
```

### 2. Delete Problematic Profiles (if needed)
```bash
# Interactive deletion
hermes profile delete <profile_name>

# Non-interactive deletion (via pipe)
echo "<profile_name>" | hermes profile delete <profile_name>
```

### 3. Create New Profile (Simple Clone)
```bash
# Use --clone instead of --clone-all (more reliable)
hermes profile create <new_name> --clone
```

### 4. Manually Copy Configuration Files
```bash
# Copy core configuration from source (usually ~/.hermes/)
cp ~/.hermes/config.yaml ~/.hermes/profiles/<new_name>/
cp ~/.hermes/.env ~/.hermes/profiles/<new_name>/
cp ~/.hermes/SOUL.md ~/.hermes/profiles/<new_name>/
```

### 5. Copy Skills Library (If Needed)
```bash
# Copy entire skills directory
cp -r ~/.hermes/skills ~/.hermes/profiles/<new_name>/ 2>/dev/null || echo "Copy failed or no skills"
```

### 6. Create Command Alias
```bash
hermes profile alias <new_name>
```

### 7. Verify Profile
```bash
hermes profile show <new_name>
```

### 8. Enable Additional Tools
```bash
# Check current tools
<new_name> tools list

# Enable any disabled tools
<new_name> tools enable rl
<new_name> tools enable <tool_name>
```

### 9. Test Functionality
```bash
# Quick test
<new_name> --help | head -5

# Test chat (with timeout to avoid hanging)
timeout 5 <new_name> chat <<< "/exit" 2>&1 | head -5
```

## Example: Creating "coder" Profile

```bash
# 1. Check existing
hermes profile list

# 2. Delete if exists (non-interactive)
echo "coder" | hermes profile delete coder

# 3. Create with simple clone
hermes profile create coder --clone

# 4. Manual config copy
cp ~/.hermes/config.yaml ~/.hermes/profiles/coder/
cp ~/.hermes/.env ~/.hermes/profiles/coder/
cp ~/.hermes/SOUL.md ~/.hermes/profiles/coder/

# 5. Copy skills
cp -r ~/.hermes/skills ~/.hermes/profiles/coder/

# 6. Create alias
hermes profile alias coder

# 7. Verify
hermes profile show coder

# 8. Enable all tools
coder tools enable rl  # RL Training often disabled by default

# 9. Test
coder --help | head -3
```

## Common Issues and Solutions

### Timeout with `--clone-all`
**Symptom**: Command hangs or times out
**Solution**: Use `--clone` instead and manually copy additional files

### Missing Command Alias
**Symptom**: `<profile_name>` command not found
**Solution**: Run `hermes profile alias <profile_name>`

### Prefill Messages Error
**Symptom**: "Prefill messages file not found"
**Solution**: Not critical - just copy if needed:
```bash
cp ~/.hermes/prefill.json ~/.hermes/profiles/<profile_name>/ 2>/dev/null || true
```

### Tool Disabled by Default
**Solution**: Check and enable disabled tools:
```bash
<profile_name> tools list | grep "✗ disabled"
<profile_name> tools enable <disabled_tool>
```

## Specialized Profile Configurations

### Security Testing Profile
```bash
hermes profile create pentest --clone
# Edit SOUL.md for security-focused personality
# Enable all tools: pentest tools enable all
```

### Research Profile  
```bash
hermes profile create research --clone
# Configure for research/analysis tasks
# Enable web, browser, file tools
```

### Code Development Profile
```bash
hermes profile create dev --clone
# Focus on terminal, file, code_execution tools
# Add coding-specific skills
```

## Verification Checklist
- [ ] Profile shows in `hermes profile list`
- [ ] Command alias exists (`which <profile_name>`)
- [ ] Config files present (`config.yaml`, `.env`, `SOUL.md`)
- [ ] Skills copied (if needed)
- [ ] All desired tools enabled
- [ ] Basic commands work (`<profile_name> --help`)

## Why This Works Better
1. **Reliability**: Manual copying avoids timeout issues
2. **Control**: Selective copying of only needed components
3. **Speed**: Faster than `--clone-all` for large configurations
4. **Flexibility**: Can customize exactly what gets copied

## Pitfalls to Avoid
- Don't copy `state.db` manually (causes database corruption)
- Check `.env` file for profile-specific API keys
- Verify tool configurations in copied `config.yaml`
- Test profile before extensive use

This manual workflow provides a reliable fallback when Hermes Agent's automated profile creation fails, ensuring you can always create fully-featured profiles for different purposes.