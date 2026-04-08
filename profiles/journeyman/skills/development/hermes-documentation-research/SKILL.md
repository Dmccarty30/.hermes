---
name: hermes-documentation-research
title: Research Hermes Agent Documentation
category: development
description: Navigate Hermes Agent official documentation to find specific topics, especially when dealing with site navigation challenges and hierarchical documentation structures.
trigger: When user asks about Hermes Agent features, configuration, or needs to research specific Hermes Agent topics like profiles, skills, or MCP integration.
---

# Research Hermes Agent Documentation

## Overview

Hermes Agent has official documentation at `https://hermes-agent.nousresearch.com/docs/` with a hierarchical structure. The documentation site can present navigation challenges including SSL errors, timeouts, and CAPTCHAs on external search engines.

## Key Documentation URLs

### Primary Documentation
- **Main docs**: `https://hermes-agent.nousresearch.com/docs/`
- **Getting started**: `https://hermes-agent.nousresearch.com/docs/getting-started/quickstart`
- **Profiles documentation**: `https://hermes-agent.nousresearch.com/docs/user-guide/profiles`
- **Skills documentation**: `https://hermes-agent.nousresearch.com/docs/skills`

### Alternative Approaches When Direct Access Fails
1. If `hermes-agent.nousresearch.com` has issues, try searching GitHub: `https://github.com/NousResearch/hermes-agent`
2. Use browser navigation with full snapshots to capture sidebar structure
3. Leverage internal site search (Ctrl+K on docs site)

## Navigation Strategy

### 1. Initial Access
```bash
# Try primary URL first
browser_navigate https://hermes-agent.nousresearch.com/docs/

# If SSL errors occur, try different subdomains
browser_navigate https://hermes-agent.nousresearch.com/docs/getting-started/quickstart
```

### 2. Site Navigation
The documentation uses a hierarchical sidebar:
- Getting Started
- Using Hermes
  - CLI Interface
  - Configuration
  - Sessions
  - **Profiles: Running Multiple Agents** ← Key profile documentation
  - Git Worktrees
  - Docker
  - Security
  - Checkpoints & Rollback
- Features
- Messaging Platforms
- Integrations
- Guides & Tutorials
- Developer Guide
- Reference

### 3. Finding Profile Information
Profiles are covered in depth in the "Using Hermes" section:
- **URL**: `/docs/user-guide/profiles`
- **Key concepts**: Profile isolation, command aliases, cloning options
- **Navigation path**: Using Hermes → Profiles: Running Multiple Agents

### 4. Using Site Search
The documentation has built-in search (Ctrl+K):
1. Click on search box (@e11 in snapshot)
2. Type search term (e.g., "profile management")
3. Press Enter
4. Clear search with "✕" button (@e12)

## Common Documentation Topics

### Profiles Documentation Key Points
1. **What profiles are**: Fully isolated Hermes environments with separate:
   - config.yaml
   - .env (API keys)
   - SOUL.md (system prompt)
   - Memory stores
   - Session databases
   - Skills
   - Cron jobs

2. **Profile creation commands**:
   ```bash
   hermes profile create <name>           # Blank profile
   hermes profile create <name> --clone   # Clone config only
   hermes profile create <name> --clone-all  # Clone everything
   ```

3. **Command aliases**: Each profile creates its own command (e.g., `coder chat`, `coder setup`)

4. **Directory structure**: `~/.hermes/profiles/<name>/`

### Session Management
- URL: `/docs/user-guide/sessions`
- Key features: Session resume, cross-session search, SQLite + JSONL storage

### Skills System
- URL: `/docs/skills`
- Skill management, creation, and deployment

## Troubleshooting

### Website Access Issues
**Problem**: SSL errors, timeouts, or CAPTCHAs
**Solution**:
1. Verify the correct URL: `hermes-agent.nousresearch.com`
2. Use full browser snapshots to capture sidebar
3. Navigate through sidebar buttons rather than direct URLs
4. If search engines show CAPTCHAs, use direct navigation within the docs site

### Finding Specific Topics
**Problem**: Can't locate specific feature documentation
**Solution**:
1. Use sidebar navigation hierarchy
2. Leverage internal site search (Ctrl+K)
3. Check "Using Hermes" section for most configuration topics
4. Look for breadcrumb navigation in the docs

## Best Practices

1. **Always start with the docs URL pattern**: `https://hermes-agent.nousresearch.com/docs/<section>/<topic>`
2. **Use sidebar navigation**: Click on section buttons (@e13, @e14, etc.) to expand/collapse
3. **Take full snapshots**: Use `browser_snapshot(full=true)` to capture complete documentation content
4. **Search internally**: Use site search before resorting to external search engines
5. **Check breadcrumbs**: The breadcrumb navigation shows current location: Home → Section → Topic

## Pitfalls to Avoid

1. **Wrong domain**: Don't use `hermes-agent.com` or `docs.hermes-agent.com`
2. **External search engines**: May trigger CAPTCHAs; prefer internal site search
3. **Missing sidebar clicks**: Expand sections by clicking buttons to reveal nested topics
4. **Assuming direct URLs**: Some sections require sidebar navigation first

## Verification

After finding documentation:
1. Verify the topic matches user request
2. Capture key command examples
3. Note configuration paths and directory structures
4. Document URL for future reference
5. Summarize key concepts for the user

This approach ensures reliable access to Hermes Agent documentation despite potential site navigation challenges.