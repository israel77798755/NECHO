#                      NECHO  
      AI-Powered Technology Career Guidance Platform

NECHO is an AI-powered technology career guidance platform designed to help students explore technology careers, develop relevant skills, and follow structured learning paths.

It provides an AI career mentor that helps students understand technical concepts, explore career opportunities, and receive guidance based on their learning goals.

## 1. Project Overview

Choosing a technology career can be difficult, especially for students who are unsure where to begin, what skills to learn, or how to gain practical experience.

NECHO aims to address this challenge by combining artificial intelligence, retrieval-augmented generation (RAG), and career roadmap resources into one platform.

The goal is to provide students with accessible, practical, and personalized technology career guidance.

## 2. Key Features

### AI Career Mentor
- AI-powered conversational career guidance.
- Gemini integration for generating responses.
- Conversation context management.
- Student-aware guidance.
- Retrieval-augmented generation for relevant career knowledge.

### User Authentication
- Student registration.
- User login.
- JWT-based authentication.
- Authenticated API access.

### Career Guidance
- Technology career exploration.
- AI-assisted career roadmap generation.
- Guidance based on student goals and background.

### Knowledge Retrieval
- Roadmap knowledge ingestion.
- Document splitting and processing.
- Semantic search using sentence embeddings.
- FAISS vector indexing and retrieval.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Programming language | TypeScript |
| Frontend build tool | Vite |
| Backend | FastAPI |
| Backend language | Python |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| AI model | Google Gemini |
| AI orchestration | LangChain and LangGraph |
| RAG vector search | FAISS |
| Embeddings | Sentence Transformers |
| Authentication | JWT |
| Version control | Git and GitHub |

## 4. System Architecture

NECHO follows a client-server architecture.

```text
                 STUDENT
                    |
                    v
          REACT + TYPESCRIPT
              FRONTEND
                    |
               HTTP / API
                    |
                    v
             FASTAPI BACKEND
                    |
          +---------+---------+
          |         |         |
          v         v         v
      AUTH       AI CHAT   CAREER
      SERVICE    SERVICE   GUIDANCE
          |         |
          |         v
          |     LANGGRAPH
          |         |
          |         v
          |      GEMINI
          |         |
          |         v
          |       RAG
          |         |
          |         v
          |       FAISS
          |         |
          +---------+
                |
                v
             POSTGRESQL
```

The frontend communicates with the backend through HTTP API requests.

The backend handles authentication, database operations, AI interactions, and career guidance. Gemini generates AI responses, while the RAG system retrieves relevant information from the career knowledge base.

## 5. Project Structure

The project is organized into separate frontend and backend applications.

```text
NECHO/
|
|-- backend/
|   |-- routers/
|   |-- services/
|   |-- models/
|   |-- main.py
|   |-- config.py
|   |
|-- frontend/
|   |-- src/
|   |-- public/
|   |-- package.json
|   |
|-- knowledge_base/
|   |-- roadmap/
|
|-- storage/
|   |-- faiss_index/
|
|-- tests/
|
|-- alembic/
|
|-- .env
|-- .gitignore
|-- README.md
```

Some generated data and environment files are excluded from version control.

## 6. Local Installation and Setup

### Prerequisites

Install the following:

- Python
- Node.js and npm
- PostgreSQL
- Git
- A Google Gemini API key

### Clone the repository

```bash
git clone https://github.com/israel77798798755/NECHO.git
cd NECHO
```

### Backend setup

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install the backend dependencies:

```bash
pip install -r requirements.txt
```

Configure the required environment variables in the root `.env` file.

The configuration must include the database connection, Gemini API key, authentication secret, and other settings required by the backend.

Never commit `.env` or expose API keys and database credentials.

Run database migrations:

```bash
alembic upgrade head
```

Start the backend:

```bash
python -m uvicorn backend.main:app --reload
```

Backend URL:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

### Frontend setup

Open another terminal:

```bash
cd frontend
npm install
npm run dev
```

Frontend development URL:

```text
http://localhost:5173
```

Build the frontend for production:

```bash
npm run build
```

## 7. API Endpoints

The following are implemented backend endpoints:

| Method | Endpoint | Description |
|---|---|---|
| GET | `/health` | Check backend health |
| POST | `/auth/register` | Register a user |
| POST | `/auth/login` | Authenticate a user |
| GET | `/auth/me` | Retrieve authenticated user information |
| GET | `/auth/admin/dashboard` | Admin dashboard API endpoint |
| POST | `/api/chat` | Send a message to the AI mentor |

Authenticated endpoints require an appropriate access token.

Interactive API documentation is available through FastAPI Swagger UI at `/docs`.

## 8. Testing

Run the backend test suite from the project root:

```bash
python -m pytest -v
```

Check Python code compilation:

```bash
python -m compileall backend
```

Build the frontend:

```bash
cd frontend
npm run build
```

## 9. Development Methodology

NECHO is developed using an Agile-inspired iterative development approach.

The project is built incrementally, with features implemented, tested, evaluated, and improved throughout development.

The development approach includes:

- Incremental feature development.
- Continuous testing and debugging.
- Regular feedback and improvements.
- Version control using Git and GitHub.
- Adaptation of requirements as the project evolves.

This approach allows problems to be identified early and improvements to be introduced without waiting for the entire system to be completed.

## 10. Future Improvements

Planned improvements include:

-> More personalized AI mentoring and teaching.
-> Improved career recommendation capabilities.
-> Enhanced student dashboard.
-> Visual career roadmap dashboard.
-> Student learning progress tracking.
-> Dedicated administrative dashboard.
-> Improved conversation history management.
-> Production deployment and monitoring.

## 11. Project Status

NECHO is under active development.

The authentication system, AI chat functionality, database integration, RAG pipeline, and initial frontend are implemented.

Further improvements to AI mentoring, administrative functionality, and production deployment are planned.

## 12. License

A project license has not yet been specified.

---

**NECHO — Helping students discover, learn, and grow in technology.**
