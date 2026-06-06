# PromptIQ - AI Collaboration Analytics Platform

An AI chat platform that measures how effectively developers collaborate with AI.

## Overview

PromptIQ is not ChatGPT. Instead of measuring AI output quality, **PromptIQ measures the quality of human-AI interaction**.

The platform collects chat sessions, extracts structured evaluation facts from prompts, and generates explainable metrics about AI collaboration quality across 8 key dimensions:

- **Prompt Quality** - Are prompts well-formed and clear?
- **Context Attachment** - Is sufficient information provided?
- **Relevance** - Are prompts aligned with project goals?
- **Decomposition** - Are complex tasks broken into subtasks?
- **Redundancy** - Are there repeated/duplicate prompts?
- **Clarification** - Are meaningful clarification questions asked?
- **Verification** - Does the user verify AI responses?
- **Over-Reliance** - Is there blind acceptance of AI outputs?

## Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.11)
- **Database**: PostgreSQL + SQLAlchemy ORM
- **LLM**: Anthropic Claude Haiku
- **Auth**: JWT-based authentication

### Frontend
- **Framework**: Next.js 15 + React 19
- **Language**: TypeScript
- **Styling**: Tailwind CSS
- **Charts**: Recharts
- **UI**: ShadCN UI components

### Infrastructure
- **Containerization**: Docker
- **Orchestration**: Docker Compose

## Project Structure

```
.
├── backend/                    # FastAPI application
│   ├── app/
│   │   ├── models/            # SQLAlchemy models
│   │   ├── routes/            # API endpoints
│   │   ├── services/          # Business logic
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── scoring/           # Scoring algorithms
│   │   ├── config.py          # Configuration
│   │   └── database.py        # Database setup
│   ├── main.py                # App entry point
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                   # Next.js application
│   ├── app/
│   │   ├── auth/              # Auth pages
│   │   ├── chat/              # Chat interface
│   │   ├── dashboard/         # Analytics dashboard
│   │   ├── layout.tsx         # Root layout
│   │   └── page.tsx           # Home page
│   ├── components/            # Reusable components
│   ├── lib/                   # Utilities & API client
│   ├── package.json
│   └── Dockerfile
│
├── docker-compose.yml         # Multi-container setup
└── README.md
```

## Quick Start

### Prerequisites
- Docker & Docker Compose
- Anthropic API Key (get at https://console.anthropic.com)

### Setup

1. **Clone and setup environment:**
   ```bash
   cd /Users/dhruv/founders_hackathon_hamburg
   
   # Copy example env
   cp backend/.env.example backend/.env
   
   # Add your Anthropic API key
   echo "ANTHROPIC_API_KEY=your-key-here" >> backend/.env
   ```

2. **Start services with Docker Compose:**
   ```bash
   docker-compose up --build
   ```

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

### Local Development (without Docker)

**Backend:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export ANTHROPIC_API_KEY=your-key
uvicorn main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user

### Projects
- `GET /api/projects` - List user's projects
- `POST /api/projects` - Create new project
- `GET /api/projects/{id}` - Get project details

### Sessions
- `GET /api/sessions/{projectId}` - List sessions for project
- `POST /api/sessions` - Create new session
- `PUT /api/sessions/{id}` - End session

### Messages
- `GET /api/messages/{sessionId}` - Get session messages
- `POST /api/messages/{sessionId}` - Send message and get AI response

### Scores
- `GET /api/scores/session/{sessionId}` - Get session scores
- `GET /api/scores/dashboard/overview` - Get dashboard overview

## User Flow

1. **Sign Up** → Create account
2. **Onboarding** → Select role (e.g., "Senior Engineer") + describe project
3. **Chat** → Start chatting with AI
4. **Evaluation** → Each prompt is evaluated in real-time
5. **Dashboard** → View metrics and insights

## Core Concepts

### Structured Fact Extraction

Instead of asking LLM: "Rate this prompt 1-100"

We ask: "Is the task clear? Boolean"

This ensures:
- **Consistency** - Same facts across sessions
- **Explainability** - Users understand why scores are what they are
- **Auditability** - Facts are verifiable
- **Lower Cost** - Simpler LLM prompts

### Session State Management

Rather than sending entire chat history to evaluator, we maintain:
```json
{
  "goal": "Build FastAPI authentication service",
  "topics": ["JWT", "authentication", "database"],
  "summary": "User is implementing login and token handling"
}
```

This allows scaling to long conversations without token explosion.

## MVP Features (Implemented)

✅ User authentication (JWT)
✅ Chat interface (ChatGPT-like)
✅ LLM integration (Claude Haiku)
✅ Structured fact extraction
✅ 4 core scorers (quality, context, clarity, completeness)
✅ Dashboard overview page
✅ Session management
✅ Message persistence
✅ Real-time evaluation

## Future Enhancements

- Embeddings-based redundancy detection (sentence-transformers)
- Advanced telemetry for over-reliance detection
- Radar chart visualization (8 dimensions)
- Trends page with historical score analysis
- Advanced insights with LLM-generated recommendations
- Export/sharing functionality
- Team collaboration features
- Production authentication (Clerk/NextAuth)

## Database Schema

### Core Tables
- `users` - User accounts
- `projects` - User projects with role & description
- `sessions` - Chat sessions
- `messages` - Chat messages (user + assistant)
- `prompt_facts` - Extracted evaluation facts
- `session_state` - Session context (goal, topics, summary)
- `session_scores` - Calculated scores

## Environment Variables

```bash
# Backend
DATABASE_URL=postgresql://user:password@localhost:5432/promptiq
ANTHROPIC_API_KEY=sk-ant-...
JWT_SECRET=your-secret-key
DEBUG=False

# Frontend
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

## Development Guidelines

- **Backend**: FastAPI patterns, dependency injection, structured responses
- **Frontend**: React hooks, TypeScript strict mode, reusable components
- **Database**: SQLAlchemy ORM, migrations via scripts
- **API**: RESTful design, consistent error responses

## Testing

```bash
# Backend tests
cd backend
pytest

# Frontend tests (coming soon)
cd frontend
npm test
```

## Deployment

For production:
1. Build Docker images: `docker-compose build`
2. Use environment-specific `.env` files
3. Deploy to cloud (AWS/GCP/Azure)
4. Set up monitoring and logs
5. Configure CI/CD pipeline

## Performance Considerations

- **Chat**: Streaming responses for better UX
- **Evaluation**: Async processing for large batches
- **Database**: Indexes on session_id, user_id, timestamp
- **Frontend**: Next.js optimization, code splitting

## Troubleshooting

**Backend won't start:**
- Check DATABASE_URL is correct
- Ensure PostgreSQL is running
- Verify ANTHROPIC_API_KEY is set

**Messages not persisting:**
- Check database connection
- Run migrations if needed
- Review backend logs: `docker logs promptiq_backend`

**Frontend can't reach backend:**
- Verify NEXT_PUBLIC_API_URL is correct
- Check CORS origins in backend config
- Ensure backend is running: `curl http://localhost:8000/health`

## License

Hackathon Project - All Rights Reserved

## Support

For issues or questions, check backend logs:
```bash
docker logs promptiq_backend
docker logs promptiq_frontend
```

Or access API docs: http://localhost:8000/docs
