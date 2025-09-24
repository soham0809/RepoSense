# InsightSphere - Complete Workflow Overview

## 🎯 What We're Building

**InsightSphere** is an AI-powered platform for querying and analyzing codebases using natural language. It allows developers to:
- Upload GitHub repositories for analysis
- Ask questions about code in natural language
- Get AI-powered answers with source citations
- Manage authentication and user sessions

## 🏗️ Architecture Overview

### Microservices Architecture
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend      │    │  Auth Service   │    │ Ingestion Svc   │
│   (Next.js)     │◄──►│  (Node.js/JS)   │    │   (FastAPI)     │
│   Port: 3001    │    │   Port: 8004    │    │   Port: 8001    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                       │                       │
         │              ┌─────────────────┐              │
         └─────────────►│   RAG Service   │◄─────────────┘
                        │   (FastAPI)     │
                        │   Port: 8002    │
                        └─────────────────┘
                                 │
                    ┌─────────────────────────────┐
                    │      Infrastructure         │
                    │  ┌─────────┐ ┌─────────┐   │
                    │  │MongoDB  │ │PostgreSQL│   │
                    │  │(Auth)   │ │(Users)   │   │
                    │  └─────────┘ └─────────┘   │
                    │  ┌─────────┐ ┌─────────┐   │
                    │  │RabbitMQ │ │ChromaDB │   │
                    │  │(Queue)  │ │(Vectors)│   │
                    │  └─────────┘ └─────────┘   │
                    └─────────────────────────────┘
```

## 🔧 How It Works

### 1. **User Authentication Flow**
```
User Registration/Login → Auth Service → JWT Tokens → Protected Routes
```
- **Auth Service** (Node.js + MongoDB): Handles user registration, login, JWT token management
- **JWT Tokens**: Access tokens (15min) + Refresh tokens (7 days) with rotation
- **Security**: bcrypt password hashing, token revocation, rate limiting

### 2. **Repository Ingestion Flow**
```
GitHub URL → Ingestion Service → RabbitMQ → RAG Worker → ChromaDB
```
- **Ingestion Service**: Receives GitHub repo URLs, validates, queues jobs
- **RabbitMQ**: Message queue for async processing
- **RAG Worker**: Clones repo, extracts code files, creates embeddings
- **ChromaDB**: Vector database storing code embeddings for similarity search

### 3. **AI Query Flow**
```
User Question → RAG Service → ChromaDB Search → Gemini AI → Response + Sources
```
- **RAG Service**: Processes natural language questions
- **Vector Search**: Finds relevant code snippets using embeddings
- **Gemini AI**: Generates contextual answers using retrieved code
- **Source Citations**: Returns answer with original code references

## 🛠️ Technology Stack

### Backend Services
- **Auth Service**: Node.js + Express + MongoDB + JWT
- **Ingestion Service**: Python + FastAPI + RabbitMQ
- **RAG Service**: Python + FastAPI + LangChain + Gemini AI
- **User Service**: Python + FastAPI + PostgreSQL (legacy)

### Frontend
- **Framework**: Next.js 14 + TypeScript
- **Styling**: Tailwind CSS
- **State**: Zustand for auth state
- **API**: Custom fetch wrapper with JWT support

### Infrastructure
- **Databases**: MongoDB (auth), PostgreSQL (users), ChromaDB (vectors)
- **Queue**: RabbitMQ for async job processing
- **AI**: Google Gemini API (replaced OpenAI)
- **Containerization**: Docker + Docker Compose

### Industry-Ready Features
- **Async Handlers**: All routes wrapped with proper error handling
- **API Wrappers**: Standardized response format across services
- **Logging**: Winston-based structured logging
- **Security**: Helmet, CORS, rate limiting, input validation
- **Error Handling**: Global error middleware with proper HTTP status codes

## 📁 Project Structure

```
Project-AI/
├── auth-service/          # Node.js authentication service
│   ├── src/
│   │   ├── controllers/   # Route handlers with async wrappers
│   │   ├── models/        # MongoDB schemas (User, Token)
│   │   ├── middlewares/   # Auth guards, validation
│   │   ├── services/      # Business logic (token management)
│   │   ├── utils/         # JWT, password hashing
│   │   └── routes/        # API routes
│   ├── package.json       # Dependencies (Express, Mongoose, etc.)
│   └── Dockerfile         # Container config
├── frontend/              # Next.js web application
│   ├── app/              # App router pages
│   ├── lib/              # API client utilities
│   ├── store/            # Zustand state management
│   └── package.json      # Dependencies (Next.js, Tailwind)
├── rag-service/          # AI-powered Q&A service
│   ├── app/
│   │   ├── main.py       # FastAPI app with error handling
│   │   ├── rag.py        # RAG logic with Gemini integration
│   │   └── gemini_client.py # Gemini API wrapper
│   └── requirements.txt   # Python dependencies
├── ingestion-service/    # Repository processing service
│   ├── app/
│   │   ├── main.py       # FastAPI app
│   │   └── router.py     # Ingestion endpoints
│   └── requirements.txt
├── shared/               # Shared utilities
│   └── utils/
│       ├── api-response.js    # Standard API responses
│       ├── logger.js          # Winston logging
│       └── gemini-client.py   # Gemini AI client
├── docker-compose.yml    # Multi-service orchestration
├── .env                  # Environment variables
└── README.md
```

## 🔑 Required Credentials

### Essential API Keys
1. **Gemini API Key** (Google AI Studio)
   ```
   GEMINI_API_KEY=your_gemini_api_key_here
   ```
   - Get from: https://makersuite.google.com/app/apikey
   - Used for: AI-powered code analysis and Q&A

### Database Credentials
2. **MongoDB** (for auth-service)
   ```
   MONGODB_URI=mongodb://mongodb:27017/insightsphere
   ```

3. **PostgreSQL** (for user-service)
   ```
   DATABASE_URL=postgresql://insightsphere:insightsphere_pw@postgres:5432/insightsphere
   ```

### JWT Secrets (Generate Strong Random Strings)
4. **Auth Service Secrets**
   ```
   ACCESS_TOKEN_SECRET=your_strong_access_secret_here
   REFRESH_TOKEN_SECRET=your_strong_refresh_secret_here
   ```

### Optional Configuration
5. **Model Selection**
   ```
   GEMINI_MODEL=gemini-1.5-flash  # or gemini-1.5-pro for better quality
   EMBED_MODEL=sentence-transformers/all-MiniLM-L6-v2
   ```

## 🚀 How to Run

### 1. **Setup Environment**
```bash
# Clone and navigate to project
cd "Project-AI"

# Copy and edit environment file
cp .env.example .env
# Edit .env with your Gemini API key and secrets
```

### 2. **Start All Services**
```bash
# Build and start all services
docker compose --env-file .env up --build -d

# Check service status
docker compose ps
```

### 3. **Access Applications**
- **Frontend**: http://localhost:3001
- **Auth API**: http://localhost:8004/health
- **RAG API**: http://localhost:8002/health
- **Ingestion API**: http://localhost:8001/health

### 4. **Test the Flow**
1. **Register/Login** at http://localhost:3001
2. **Submit Repository** for ingestion (GitHub URL)
3. **Ask Questions** about the code
4. **Get AI Responses** with source citations

## 🔄 Complete User Journey

### Phase 1: Authentication
```
User → Frontend → Auth Service → MongoDB → JWT Tokens → User Session
```

### Phase 2: Repository Upload
```
User → Frontend → Ingestion Service → RabbitMQ → RAG Worker → ChromaDB
```

### Phase 3: AI Querying
```
User Question → RAG Service → ChromaDB → Gemini AI → Contextual Answer
```

## 📈 What's Next

### Immediate Improvements
1. **Frontend Enhancement**
   - Dashboard for repository management
   - Chat interface for Q&A
   - File browser with syntax highlighting

2. **Advanced Features**
   - Multi-repository support
   - Query history and favorites
   - Code similarity search
   - Export functionality

3. **Production Readiness**
   - Rate limiting and quotas
   - Monitoring and metrics
   - Backup strategies
   - CI/CD pipelines

### Scaling Considerations
1. **Performance**
   - Redis caching layer
   - Database indexing optimization
   - CDN for static assets

2. **Security**
   - API key rotation
   - Audit logging
   - Input sanitization
   - RBAC (Role-Based Access Control)

3. **Infrastructure**
   - Kubernetes deployment
   - Load balancing
   - Auto-scaling
   - Health monitoring

## 🎯 Success Metrics

The platform is successful when:
- ✅ Users can register and authenticate securely
- ✅ GitHub repositories are processed and indexed
- ✅ AI provides accurate, contextual answers about code
- ✅ Source citations allow users to verify information
- ✅ System handles concurrent users efficiently
- ✅ All services are properly monitored and logged

## 🔧 Development Commands

```bash
# Start individual services for development
docker compose up auth-service -d
docker compose up rag-service -d
docker compose up frontend -d

# View logs
docker compose logs -f auth-service
docker compose logs -f rag-service

# Rebuild specific service
docker compose build auth-service
docker compose up auth-service -d

# Database access
docker exec -it project-ai-mongodb-1 mongosh
docker exec -it project-ai-postgres-1 psql -U insightsphere -d insightsphere
```

This architecture provides a solid foundation for an AI-powered code analysis platform with proper separation of concerns, security, and scalability.
