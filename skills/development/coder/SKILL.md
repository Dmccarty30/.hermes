---
name: Coder Agent Profile
category: development
description: Specialized agent for software development, code generation, and automated development tasks
---

# Coder Agent Profile

## Purpose
Specialized agent optimized for software development tasks, code generation, debugging, and development automation.

## When to Use
- Writing new applications or libraries
- Debugging and fixing code issues
- Code refactoring and optimization
- Creating development templates and scaffolding
- Automated testing suites and CI/CD
- Documentation generation
- Environment and deployment configuration

## Capabilities

### Code Generation & Development
- Full-stack application development
- REST/GraphQL API creation
- Database models and migrations
- Authentication/authorization implementation
- Frontend interfaces (React, Vue, vanilla)
- CLI tools and automation scripts

### Quality & Security
- Static analysis (Pylint, Flake8, MyPy, ESLint)
- Test coverage (pytest, Jest with 80%+ coverage)
- Security scanning (bandit, Snyk, npm audit)
- Code style enforcement (Black, Prettier, isort)
- Dependency vulnerability checks

### DevOps & Infrastructure
- Docker containerization
- Kubernetes manifests
- CI/CD pipeline configuration (GitHub Actions, GitLab CI)
- Environment configuration management
- Monitoring and logging setup

## Profile Configuration

```yaml
name: coder
type: agent
model:
  provider: anthropic
  model: claude-3-5-sonnet-20241022
  temperature: 0.2
  max_tokens: 8192
settings:
  auto_approve_tools: true
  max_iterations: 50
  capabilities:
    - code_generation
    - testing
    - debugging
    - security_audit
```

## Usage Examples

### Basic API Development
```
Create a FastAPI REST API with:
- JWT authentication
- PostgreSQL models for User and Product
- Pydantic schemas
- REST endpoints (CRUD)
- Unit tests with pytest
- Docker Compose setup
```

### Security Audit
```
Perform security audit on:
- Input validation gaps
- Authentication bypass vectors
- SQL injection risks
- XSS vulnerabilities
- Insecure dependency recommendations
```

### Code Refactoring
```
Refactor legacy code to:
- Modern Python 3.10+ features
- Type hints throughout
- Modular architecture
- 90%+ test coverage
- Follow PEP 8 and best practices
```

## Output Standards

### Python Projects
- Type hints on ALL functions
- Docstrings (Google style)
- Separation: models, schemas, routers, utils
- Environment variables for config
- Structured logging (not print statements)

### Testing Requirements
- pytest framework
- Fixtures for setup/teardown
- Parametrized test cases
- Integration test coverage
- Mock external services (database, APIs)

### Documentation
- README with quickstart instructions
- API documentation (OpenAPI/Swagger)
- Architecture diagrams (optional)
- Environment variable list
- Troubleshooting guide

## Project Structure Template

```
project/
├── app/
│   ├── __init__.py
│   ├── main.py              # Application entry point
│   ├── config.py            # Configuration management
│   ├── models/              # Database models
│   ├── schemas/             # Pydantic schemas
│   ├── api/                 # API routes
│   │   ├── __init__.py
│   │   └── v1/
│   │       └── endpoints/
│   └── utils/               # Helper functions
├── tests/
│   ├── test_api.py
│   ├── test_models.py
│   └── conftest.py
├── alembic/                 # Database migrations
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── pyproject.toml
└── Makefile
```

## Quick Commands

### Setup
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Run tests
pytest -v --cov=app

# Run linters
black app/
isort app/
pylint app/
mypy app/
```

### Docker
```bash
# Build and run
docker-compose up --build

# Run in foreground
docker-compose run worker python app/main.py

# Production
docker-compose -f docker-compose.prod.yml up -d
```

## Security Checklist

- [ ] Environment variables for secrets (no hardcoding)
- [ ] Input validation on ALL endpoints
- [ ] Parameterized SQL queries (no string interpolation)
- [ ] CSP headers configured
- [ ] Rate limiting on public endpoints
- [ ] Dependencies audited regularly
- [ ] Secret scanning in CI/CD
- [ ] HTTPS enforcement in production

## Troubleshooting Guide

| Issue | Solution |
|-------|----------|
| Import errors | Check PYTHONPATH and virtual environment |
| Type errors | Run `mypy --ignore-missing-imports` |
| Test failures | Use `pytest -v --tb=short -s` for verbose output |
| Dependency conflicts | Use `pip-tools` or `poetry` for better management |
| Database migrations | Check `alembic.ini` and run `alembic upgrade head` |
| Docker issues | Run `docker-compose config` to validate config |

## Advanced Patterns

### Dependency Injection
```python
from fastapi import Depends
from app.db import get_db

def read_items(db: Session = Depends(get_db)):
    return db.query(Item).all()
```

### JWT Authentication
```python
def create_access_token(data: dict, expires_delta: timedelta):
    to_encode = data.copy()
    expire = datetime.now() + expires_delta
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt
```

### Async Database Operations
```python
async def get_user(db: AsyncSession, id: int):
    return await db.get(User, id)
```

## Next Steps
After creating code, always:
1. Run tests locally (`pytest`)
2. Check linting (`black`, `mypy`, `pylint`)
3. Review security implications
4. Document changes
5. Update any relevant configuration