#!/bin/bash
# Assistant setup verification

echo "=== Assistant Profile Verification ==="
echo ""

errors=0
warnings=0

# Check skill file
if [ -f "~/.hermes/skills/assistant/assistant/SKILL.md" ]; then
    echo "✅ Skill file exists"
else
    echo "❌ Skill file missing"
    ((errors++))
fi

# Check configuration
if [ -f "~/.hermes/assistant/profiles/assistant.yaml" ]; then
    echo "✅ Configuration file exists"
else
    echo "❌ Configuration missing"
    ((errors++))
fi

# Check scripts
if [ -f "~/.hermes/assistant/scripts/research.sh" ]; then
    echo "✅ Research script exists"
else
    echo "❌ Research script missing"
    ((warnings++))
fi

if [ -f "~/.hermes/assistant/scripts/organize.sh" ]; then
    echo "✅ Organize script exists"
else
    echo "❌ Organize script missing"
    ((warnings++))
fi

# Check templates
template_count=$(ls -1 ~/.hermes/assistant/templates/*.yaml 2>/dev/null | wc -l)
if [ $template_count -gt 0 ]; then
    echo "✅ Found $template_count task templates"
else
    echo "⚠️  No task templates found"
    ((warnings++))
fi

# Check README
if [ -f "~/.hermes/assistant/README.md" ]; then
    echo "✅ README documentation exists"
else
    echo "❌ README missing"
    ((warnings++))
fi

echo ""
echo "=== Summary ==="
echo "Errors: $errors"
echo "Warnings: $warnings"

if [ $errors -eq 0 ]; then
    echo "✅ Assistant profile setup successful!"
    exit 0
else
    echo "❌ Setup incomplete - $errors error(s) found"
    exit 1
fi
