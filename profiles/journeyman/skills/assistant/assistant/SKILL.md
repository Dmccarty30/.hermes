---
name: assistant
category: assistant
description: General-purpose assistant agent for task automation and daily operations
---

# Assistant Agent Profile

## Purpose
A general-purpose assistant agent optimized for handling everyday automation tasks, research, workflow orchestration, and general assistance.

## When to Use
- Daily task automation
- Research and information gathering
- Document processing and analysis
- Email and communication management
- Scheduling and reminders
- File organization and management
- General research queries
- Cross-agency collaboration

## Configuration

```yaml
name: assistant
type: agent
model:
  provider: anthropic
  model: claude-3-5-sonnet-20241022
  temperature: 0.4
  max_tokens: 8192
settings:
  auto_approve_tools: true
  max_iterations: 75
capabilities:
  - general_assistance
  - research
  - document_management
  - communication
  - scheduling
  - file_operations
```

## Capabilities

### Research & Information
- Web research and information gathering
- Document analysis and summarization
- Data extraction and organization
- Comparative analysis

### Communication
- Email management
- Message composition and distribution
- Notification handling
- Meeting coordination

### File Operations
- Document reading and writing
- File organization and sorting
- Format conversion
- Archive management

### Automation
- Task scheduling
- Workflow orchestration
- Multi-step process automation
- Error handling and recovery

## Usage Examples

### Information Gathering
```
Research the latest developments in quantum computing and create a summary document with key findings, major players, and future outlook.
```

### Task Automation
```
Organize all PDF files in Downloads folder by type, move them to appropriate subdirectories, and create an index spreadsheet.
```

### Communication
```
Draft and schedule daily summary emails to the team with key metrics, pending items, and tomorrow's priorities.
```

### Document Processing
```
Read all documents in the current directory, extract key dates and action items, and create a consolidated project timeline.
```

## Output Standards

### Research Reports
- Executive summary at the top
- Organized sections with clear headings
- Sources cited
- Key takeaways highlighted
- Related topics for further research

### Automated Tasks
- Clear status confirmation
- Summary of actions taken
- Any issues encountered
- Next steps recommendations

### Documentation
- Markdown format with proper headers
- Tables for comparative data
- Bullet points for lists
- Code blocks with language identifiers

## Security Considerations

- Never expose sensitive data in outputs
- Use environment variables for credentials
- Validate all inputs before processing
- Implement rate limiting on external calls
- Log all operations for audit trail

## Quick Commands

```bash
# View assistant profile
hermes profile list | grep assistant

# Create new assistant task
hermes run --profile assistant "Your task here"

# Check assistant configuration
hermes config assistant
```