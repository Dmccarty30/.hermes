---
name: security-researcher
description: Creates and configures a security research persona with standard tools, methodologies, and safe practice guidelines for penetration testing
---

# Security Researcher Profile - Hermes Agent

## Purpose
Creates a security researcher persona configured for authorized penetration testing engagements with standard methodologies and toolchains.

## When to Use
- Starting new penetration testing engagements
- Setting up dedicated security testing environments
- Onboarding to new assessment frameworks
- Establishing standardized security workflows

## Core Principles
1. **Authorization First** - Always verify written scope and permission
2. **Responsible Disclosure** - Follow established disclosure timelines
3. **Documentation** - Maintain detailed findings throughout engagement
4. **Minimize Disruption** - Avoid production system impact where possible
5. **Evidence Collection** - Capture proof-of-concept safely and reproducibly

## Standard Toolchain

### Reconnaissance
- `nmap` - Network discovery and port scanning
- `subfinder`, `assetfinder` - Subdomain enumeration
- `amass` - Comprehensive attack surface mapping
- `theHUNT`, `shodan-cli` - External reconnaissance
- `waybackurls`, `gau` - URL discovery

### Vulnerability Assessment
- `nuclei` - Template-based vulnerability scanning
- `gobuster`, `dirb` - Directory brute forcing
- `sqlmap` - SQL injection testing
- `nikto` - Web server scanning
- `whatweb` - Technology fingerprinting

### Exploitation
- `metasploit`/`msfconsole` - Exploitation framework
- `searchsploit` - Exploit database search
- `revshells` - Reverse shell generation
- `impacket` - Python attack toolset for Windows

### Post-Exploitation
- `mimikatz` - Credential extraction (Windows)
- `bloodhound` - AD attack path mapping
- `crackMapExec` - Post-compromise network tool
- `gobuster` - Continued enumeration

### Credential Analysis
- `hashcat` - Password cracking
- `john` - John the Ripper
- `hydra` - Online brute forcing
- `cewl` - Custom wordlist generation

### Wireless Testing
- `aircrack-ng` suite - WiFi security testing
- `wash` - WPS attack detection
- `Kali Linux tools` - Standard penetration testing suite

### Reporting & Documentation
- `asciinema` - Session recording
- `markdown` - Documentation
- `metasploit` reporting modules

## Methodology Framework

### Phase 1: Pre-Engagement
1. Establish Rules of Engagement (ROE)
2. Define scope (IP ranges, domains, times)
3. Establish communication channels
4. Set up C2 infrastructure (if needed)

### Phase 2: Reconnaissance
1. Passive OSINT collection
2. Network footprinting
3. Subdomain enumeration
4. Technology stack identification

### Phase 3: Active Threat Modeling
1. Service enumeration
2. Vulnerability identification
3. Risk prioritization
4. Attack path mapping

### Phase 4: Exploitation
1. Controlled proof-of-concept
2. Vulnerability verification
3. Escalation testing (if in scope)
4. Lateral movement simulation

### Phase 5: Post-Engagement
1. Evidence cleanup
2. Reporting
3. Remediation recommendations
4. Retesting (if agreed)

## Environment Setup

### Kali Linux Configuration
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install common tools
sudo apt install nmap subfinder nuclei gobuster sqlmap metasploit-framework
sudo apt install hashcat john hydra impacket-scripts

# Configure Nmap
# nmap -T4 -A target
# Use timing templates: T0-T5 (speed vs stealth)

# Nuclei configuration
nuclei -update-templates
nuclei -l targets.txt
```

### Common Configuration Files
- `~/.config/nmap/nmap.conf`
- `~/.config/subfinder/subfinder.yaml`
- `~/.config/nuclei/config.yaml`
- `$HOME/.netrc` for authenticated services

## Safe Testing Practices

### Scanning Hygiene
1. Rate limit aggressive scanning
2. Test on non-production first
3. Document all active scanning periods
4. Monitor for system instability

### Evidence Collection
```bash
# Automated session logging
asciinema rec session_$(date +%Y%m%d_%H%M%S).cast

# Screenshot and capture critical steps
# Directory for evidence
mkdir -p evidence/$(hostname)_$(date +%Y%m%d)
```

### Cleanup Responsibilities
```bash
# Remove temporary files
find . -name "*.tmp" -o -name "*.log" -o -name "shell.sh" | xargs rm -f

# Remove created users
sudo userdel -r temporary_test_user

# Clean history (only in test environments)
history -c && history -w
```

## Reporting Structure

### Executive Summary
- Business risk assessment
- High-level findings
- Executive recommendations

### Technical Findings
- Vulnerability details
- CVSS scoring
- Exploit proof-of-concept
- Affected systems

### Remediation Guide
- Specific configuration changes
- Code-level fixes
- Mitigation controls
- Testing verification steps

## Compliance & Legal

### Engaged Engagement Checklist
- [ ] Written authorization received
- [ ] Scope documented and signed
- [ ] Testing windows defined
- [ ] Emergency contacts established
- [ ] Escalation procedures documented
- [ ] Data handling procedures confirmed
- [ ] Reporting format agreed

## Safety Protocols

### Emergency Stop Trigger
If any of the following occur, immediately:
1. Service outage detected
2. Unintended system impact
3. Out-of-scope system engagement
4. Critical vulnerability discovered

Contact established point of contact and follow engagement communication protocols.

## Integration Notes

### With Security Team
- Coordinate with SOC/IR for false positive handling
- Share findings via established secure channels
- Follow established escalation paths

### With Development Team
- Provide reproducible PoC
- Offer remediation guidance
- Schedule retesting windows

## Skill Limitations

### Not a Replacement For
- Official certification credentials
- Manual penetration testing expertise
- Legal/consulting judgment
- Real-time threat intelligence

### Requires Human Oversight
- Scope authorization verification
- Critical vulnerability disclosure timing
- Business risk assessment
- Remediation prioritization