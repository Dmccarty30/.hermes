# Assistant Profile Setup

## Overview
The assistant profile is configured as a general-purpose agent for automation tasks, research, document management, and daily operations.

## Installation Status
✅ Profile loaded: `~/.hermes/skills/assistant/`  
✅ Configuration: `~/.hermes/assistant/profiles/assistant.yaml`  
✅ Scripts: `~/.hermes/assistant/scripts/`  
✅ Templates: `~/.hermes/assistant/templates/`

## Quick Start

### Using the Assistant

```bash
# Option 1: Direct command
hermes run --profile assistant "Organize all PDFs in Downloads folder"

# Option 2: Using our scripts
~/.hermes/assistant/scripts/research.sh "quantum computing 2024"
~/.hermes/assistant/scripts/organize.sh ~/Documents

# Option 3: Through skill management
skill run assistant "Your task here"
```

### Available Scripts

- `research.sh <topic>` - Quick research task
- `organize.sh <directory>` - File organization helper
- `draft.sh <outline>` - Email drafting assistant

### Task Templates

Available in `~/.hermes/assistant/templates/`:
- `research_task.yaml` - Standard research structure
- `organization_task.yaml` - File organization workflow
- `scheduling_task.yaml` - Task scheduling setup

## Configuration

### Environment Variables
```bash
export HERMES_ANTHROPIC_API_KEY="your-api-key"
export HERMES_ASSISTANT_PROFILE="assistant"
export HERMES_MAX_ITERATIONS=75
export HERMES_TEMPERATURE=0.4
```

### Model Settings
- **Model**: Claude 3.5 Sonnet
- **Temperature**: 0.4 (balanced creativity/determinism)
- **Max Tokens**: 8192
- **Auto-approve Tools**: Enabled

## Capabilities

1. **Research & Information**
   - Web research and data gathering
   - Document analysis and summarization
   - Comparative analysis

2. **Document Management**
   - File organization and sorting
   - Format conversion
   - Archive handling

3. **Communication**
   - Email drafting and management
   - Message distribution
   - Meeting coordination

4. **Task Automation**
   - Workflow orchestration
   - Scheduling and reminders
   - Multi-step process handling

## Security Notes

- All credentials stored in environment variables
- API keys never logged or exposed
- Files processed with appropriate permissions
- Rate limiting applied to external calls

## Troubleshooting

### Common Issues

1. **Profile not loading**
   ```bash
   # Verify skill exists
   skill_list | grep assistant
   
   # Check configuration
   cat ~/.hermes/assistant/profiles/assistant.yaml
   ```

2. **API errors**
   ```bash
   # Check API key
   echo $HERMES_ANTHROPIC_API_KEY
   
   # Test connection
   hermes agent --profile assistant "ping"
   ```

3. **Permission errors**
   ```bash
   # Fix file permissions
   chmod +x ~/.hermes/assistant/scripts/*.sh
   ```

## Next Steps

1. Set your API keys: `export HERMES_ANTHROPIC_API_KEY="your-key"`
2. Test with a simple task: `skill run assistant "Summarize this file: README.md"`
3. Explore templates in `~/.hermes/assistant/templates/`
4. Customize scripts for your workflow

## Support

For help:
- Check logs: `~/.hermes/logs/assistant/`
- View profile: `skill view assistant`
- List capabilities: `hermes agent --profile assistant --list-capabilities`
