---
name: agui-rag-deployment
description: Guide for deploying pydantic-ai AGUI RAG agents - environment setup, dependency management, version compatibility fixes, and server startup
version: 1.0.0
---

# AGUI RAG Agent Deployment

Deploy pydantic-ai AGUI RAG agents with FastAPI backend and Next.js frontend.

## Quick Deployment

```bash
# 1. Set up environment variables
cd agent
cat > .env << EOF
LLM_PROVIDER=openai
LLM_MODEL=gpt-4
LLM_API_KEY=your_key_here
DATABASE_URL=postgresql://user:pass@localhost:5432/ragdb
EMBEDDING_MODEL=text-embedding-3-small
EOF

# 2. Install dependencies
pip install --break-system-packages -r requirements.txt
cd .. && npm install

# 3. Fix version compatibility (if needed)
pip install --break-system-packages "starlette<0.42.0" "fastapi<0.116.0"

# 4. Initialize database
cd agent && python3 -m agent.utils.db_utils init

# 5. Start servers
# Terminal 1: python3 agent.py
# Terminal 2: npm run dev
```

## Common Issues

### Starlette on_startup TypeError
**Symptoms**: `TypeError: Starlette.__init__() got unexpected keyword argument 'on_startup'`

**Cause**: Version conflict - `pydantic-ai[agui]` incompatible with `starlette>=0.49.0`

**Fix**: Downgrade to compatible versions
```bash
pip3 install --break-system-packages "starlette<0.42.0" "fastapi<0.116.0"
```

### Port Already In Use
```bash
lsof -ti:8000 | xargs kill -9
lsof -ti:3000 | xargs kill -9
```

### Database Not Found
```bash
createdb ragdb
# Or configure correct DATABASE_URL
```

## Architecture
- **Backend**: `agent/agent.py` (ASGI server on port 8000)
- **Frontend**: Next.js with CopilotKit (port 3000)
- **Config**: `agent/.env` (LLM keys, database URL)
- **Tools**: `agent/tools.py` (search_knowledge_base, etc.)

## Access Points
- Backend API: http://localhost:8000
- Frontend UI: http://localhost:3000