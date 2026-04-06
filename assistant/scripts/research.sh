#!/bin/bash
# Quick research task assistant
TASK="$1"
if [ -z "$TASK" ]; then
    echo "Usage: research.sh '<your research topic>'"
    exit 1
fi
echo "🔍 Researching: $TASK"
echo "This would invoke the assistant agent with your research task."
echo "Configure your API keys and run: hermes agent --profile assistant"
