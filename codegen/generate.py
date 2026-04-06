#!/usr/bin/env python3
"""Project template generator for rapid development."""
import os
import sys
from pathlib import Path

def create_project(name: str, template: str = 'fastapi'):
    """Create new project from template."""
    output = Path(f"./{name}")
    output.mkdir(exist_ok=True)
    
    templates = {
        'fastapi': ['main.py', 'config.py', 'models.py', 'routes.py', 'requirements.txt', 'README.md'],
        'flask': ['app.py', 'config.py', 'models.py', 'routes.py', 'requirements.txt', 'README.md'],
        'worker': ['worker.py', 'config.py', 'tasks.py', 'requirements.txt', 'README.md']
    }
    
    if template not in templates:
        print(f"Unknown template: {template}")
        return
    
    for file in templates[template]:
        (output / file).write_text(f"# {file}\n")
    
    print(f"✅ Created project '{name}' with template '{template}'")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: generate.py <project_name> [template]")
        sys.exit(1)
    
    create_project(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else 'fastapi')
