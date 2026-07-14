# AI-First CRM - HCP Interaction Management

A complete, production-ready CRM for pharmaceutical field representatives to log and manage interactions with Healthcare Professionals (HCPs).

## Features

- **Dual Interaction Logging**: Structured form or natural language via AI assistant
- **LangGraph-Powered AI**: Extracts structured CRM data from conversations
- **Interactive Dashboard**: Statistics, recent interactions, upcoming follow-ups
- **Doctor (HCP) Management**: CRUD operations for doctors, hospitals, specializations
- **Interaction History**: Search, filter, and view all past interactions
- **JWT Authentication**: Secure login/register with refresh tokens
- **Modern UI**: React 19 + Material UI with dark mode support
- **Dockerized Deployment**: Single-command setup via Docker Compose
- **Database Support**: PostgreSQL (with MySQL compatibility via SQLAlchemy)
- **Alembic Migrations**: Database schema versioning
- **Tests**: Unit tests for backend, including LangGraph tools

## Tech Stack

### Frontend
- React 19
- Vite
- Redux Toolkit
- React Router
- Axios
- Material UI
- Recharts

### Backend
- Python 3.12
- FastAPI
- SQLAlchemy 2.0
- Alembic
- Pydantic 2
- Uvicorn
- LangGraph
- LangChain
- Groq API (default model: gemma2-9b-it)

### Database
- PostgreSQL (default)
- MySQL (configurable via environment variables)

### DevOps
- Docker
- Docker Compose

## Project Structure

```
ai-first-crm/
├── backend/
│   ├── alembic/
│   │   └── versions/
│   ├── app/
│   │   ├── auth/
│   │   ├── config/
│   │   ├── database/
│   │   ├── langgraph/
│   │   ├── middleware/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   └── utils/
│   ├── tests/
│   ├── .env.example
│   ├── Dockerfile
│   ├── alembic.ini
│   ├── requirements.txt
│   └── seed.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── store/
│   │   │   └── slices/
│   │   └── theme/
│   ├── .env.example
│   ├── Dockerfile
│   ├── index.html
│   ├── package.json
│   └── vite.config.js
├── docker-compose.yml
└── README.md
```

## Architecture Overview

1. **Frontend (React)**: Renders UI, manages state via Redux, makes API calls
2. **REST API (FastAPI)**: Handles requests, authentication, business logic
3. **LangGraph Agent**: Orchestrates AI tools, intent detection, and LLM responses
4. **Database (PostgreSQL)**: Stores users, doctors, interactions, etc.
5. **LLM (Groq)**: Processes natural language, extracts entities, generates responses

## Getting Started

### Prerequisites
- Docker & Docker Compose
- Groq API Key (free at [console.groq.com](https://console.groq.com))

### Installation & Setup

#### 1. Clone (or navigate to) the repository
```bash
cd ai-first-crm
```

#### 2. Set up environment variables

**Backend**: Copy `backend/.env.example` to `backend/.env`
```bash
cd backend
cp .env.example .env
```
Edit `backend/.env` and add your `GROQ_API_KEY`.

**Frontend**: Copy `frontend/.env.example` to `frontend/.env` (optional, defaults should work)
```bash
cd ../frontend
cp .env.example .env
```

#### 3. Start the application (Docker Compose)
```bash
cd ..  # go back to ai-first-crm root
docker compose up --build
```

This command will:
- Spin up a PostgreSQL container
- Run Alembic migrations to create tables
- Seed the database with sample data
- Start the FastAPI backend on port 8000
- Start the React frontend on port 5173

#### 4. Access the application
- **Frontend**: http://localhost:5173
- **Backend API Docs (Swagger UI)**: http://localhost:8000/docs
- **Backend API Docs (Redoc)**: http://localhost:8000/redoc

#### 5. Log in
Use these demo credentials to log in:
- Email: `rep@aifirstcrm.com`
- Password: `Rep@12345`

## Manual Setup (without Docker)

### Backend
1. Create a virtual environment
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   ```
2. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```
3. Set up PostgreSQL database, create `ai_first_crm` database
4. Copy .env.example to .env and set all variables
5. Run Alembic migrations
   ```bash
   alembic upgrade head
   ```
6. Seed the database
   ```bash
   python seed.py
   ```
7. Start the server
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```

### Frontend
1. Install dependencies
   ```bash
   cd frontend
   npm install
   ```
2. Start dev server
   ```bash
   npm run dev
   ```

## Environment Variables

### Backend
| Variable                | Description                                     | Default                                  |
|-------------------------|-------------------------------------------------|------------------------------------------|
| `APP_NAME`              | Application name                                | "AI First CRM"                           |
| `APP_ENV`               | Environment (development/production)            | "development"                            |
| `DEBUG`                 | Debug mode                                      | true                                     |
| `SECRET_KEY`            | Secret key for app                              | "change-me"                              |
| `JWT_SECRET_KEY`        | Secret key for JWT tokens                       | "change-me-jwt"                          |
| `JWT_ALGORITHM`         | JWT algorithm                                   | "HS256"                                  |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token validity (minutes)            | 30                                       |
| `REFRESH_TOKEN_EXPIRE_DAYS` | Refresh token validity (days)                | 7                                        |
| `DB_DRIVER`             | Database driver (postgresql/mysql)              | "postgresql"                             |
| `DB_HOST`               | Database host                                   | "localhost"                              |
| `DB_PORT`               | Database port                                   | 5432                                     |
| `DB_USER`               | Database username                               | "crm_user"                               |
| `DB_PASSWORD`           | Database password                               | "crm_password"                           |
| `DB_NAME`               | Database name                                   | "ai_first_crm"                           |
| `GROQ_API_KEY`          | Groq API key (**required**)                     | -                                        |
| `GROQ_MODEL`            | Groq model to use                               | "gemma2-9b-it"                           |
| `CORS_ORIGINS`          | Comma-separated list of allowed CORS origins    | "http://localhost:5173,http://localhost:3000" |
| `RATE_LIMIT`            | Global API rate limit                           | "100/minute"                             |

### Frontend
| Variable                | Description                                     | Default                                  |
|-------------------------|-------------------------------------------------|------------------------------------------|
| `VITE_API_BASE_URL`     | Backend API base URL                            | "http://localhost:8000/api/v1"           |

## LangGraph Workflow

1. **START** → User sends natural language message
2. **Understand Intent** → LLM classifies the user's intent (log interaction, search doctor, etc.)
3. **Choose Tool** → Select appropriate tool based on intent
4. **Execute Tool** → Tool interacts with database/APIs as needed
5. **LLM Response** → Generate natural language response based on tool output
6. **END** → Return response and extracted data to frontend

### Implemented Tools
1. `log_interaction`: Extract entities and log a new HCP interaction
2. `edit_interaction`: Modify an existing interaction
3. `search_doctor`: Search doctors by name, hospital, or specialization
4. `get_interaction_history`: Retrieve interaction history for a doctor
5. `recommend_follow_up`: Analyze past interactions and recommend next steps

## API Endpoints

### Authentication
| Method | Endpoint               | Description                               |
|--------|------------------------|-------------------------------------------|
| POST   | `/api/v1/auth/register`| Register a new user                       |
| POST   | `/api/v1/auth/login`   | Log in and get access/refresh tokens      |
| POST   | `/api/v1/auth/refresh` | Refresh access token using refresh token  |
| GET    | `/api/v1/auth/me`      | Get current authenticated user            |

### Doctors
| Method | Endpoint               | Description                               |
|--------|------------------------|-------------------------------------------|
| GET    | `/api/v1/doctors`      | List doctors (with pagination/search)     |
| POST   | `/api/v1/doctors`      | Create a new doctor                       |
| GET    | `/api/v1/doctors/{id}` | Get a specific doctor                     |
| PUT    | `/api/v1/doctors/{id}` | Update a doctor                           |
| DELETE | `/api/v1/doctors/{id}` | Delete a doctor                           |

### Interactions
| Method | Endpoint                    | Description                          |
|--------|-----------------------------|--------------------------------------|
| GET    | `/api/v1/interactions`      | List interactions (with filters)     |
| POST   | `/api/v1/interactions`      | Create a new interaction             |
| POST   | `/api/v1/interactions/summary/generate` | Generate AI summary from notes |
| GET    | `/api/v1/interactions/{id}` | Get a specific interaction           |
| PUT    | `/api/v1/interactions/{id}` | Update an interaction                |
| DELETE | `/api/v1/interactions/{id}` | Delete an interaction                |

### Chat & AI
| Method | Endpoint               | Description                               |
|--------|------------------------|-------------------------------------------|
| POST   | `/api/v1/chat`         | Chat with AI assistant                    |
| POST   | `/api/v1/langgraph/run`| Run LangGraph agent with custom state     |

### Dashboard
| Method | Endpoint               | Description                               |
|--------|------------------------|-------------------------------------------|
| GET    | `/api/v1/dashboard`    | Get dashboard statistics and recent items |

## Running Tests

### Backend
```bash
cd backend
pytest tests/ -v
```

### Frontend
```bash
cd frontend
npm run test
```

## Future Improvements
- Add role-based access control (RBAC)
- Implement email notifications for follow-ups
- Add calendar integration for follow-ups
- Add more LangGraph tools
- Implement export/import features
- Add multi-language support
- Add more analytics and charts
- Add CI/CD pipeline
- Add monitoring and observability
- Implement offline support

## License
MIT
