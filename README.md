# 🚀 TaskAI – AI-Powered Task Manager built by "Lucas Ong"



> An AI-assisted task management application with a Next.js frontend and FastAPI backend.

TASKAI combines everyday task tracking with a conversational assistant. The web application provides task management and dashboard workflows, while the API exposes task, chat, statistics, and activity-history endpoints. The backend accepts an optional OpenAI API key; project documentation describes a rule-based fallback when no key is configured.

**Portfolio demo and shared data:** The login is a browser-only demo gate, not server-enforced authentication. All visitors use the same backend `demo_user`; tasks, chatbot actions, dashboard statistics, and activity history are shared. The API is publicly callable and does not provide tenant isolation. Do not deploy this demo with private or confidential data or treat the login screen as an access-control boundary.

## Capabilities

- Task creation, editing, deletion, and completion.
- Task organization using priority, due dates, tags, and categories (as supported by the current UI/API).
- Conversational interface for natural-language task workflows.
- Dashboard statistics and productivity summaries.
- Smart suggestions for prioritization and overdue work.
- Activity history.
- FastAPI-generated Swagger UI.

## Technology

| Layer | Technologies |
|---|---|
| Frontend | Next.js 16.5, React 19, TypeScript |
| Styling | Tailwind CSS 3 |
| UI utilities | Lucide React, clsx, tailwind-merge |
| HTTP client | Axios |
| Backend | Python, FastAPI, Uvicorn |
| Persistence | SQLAlchemy 2, SQLite by default |
| Validation/config | Pydantic v2, pydantic-settings, python-dotenv |
| AI | OpenAI Python SDK (optional) |

## Architecture

    Browser
       |
       v
    Next.js application
       | same-origin /api/* rewrite
       v
    FastAPI application
         ├── /api/tasks
         ├── /api/chat
         ├── /api/stats
         └── /api/history
             |
             v
       SQLAlchemy database
       (SQLite by default; DATABASE_URL configurable)

The browser sends requests to the same-origin /api path. Next.js rewrites those requests to the FastAPI service using the server-side BACKEND_URL setting, so the backend hostname is not embedded in the browser bundle. The backend initializes its database at application startup. CORS origins are configured through FRONTEND_URL and include local development origins.

## Repository layout

    .
    ├── backend/
    │   ├── app/
    │   │   ├── main.py            # FastAPI app and router registration
    │   │   ├── database.py        # Database setup
    │   │   └── routers/           # Tasks, chatbot, stats, history
    │   ├── requirements.txt
    │   ├── requirements-dev.txt
    │   ├── tests/
    │   ├── Dockerfile
    │   └── .env.example
    ├── frontend/
    │   ├── app/                   # Next.js App Router pages
    │   ├── components/
    │   ├── lib/
    │   ├── eslint.config.mjs
    │   └── package.json
    ├── specs/
    ├── architecture.png
    └── README.md

## Prerequisites

- Python 3.10 or newer.
- Node.js 22 or newer (the CI pipeline uses Node 22).
- npm.
- OpenAI API key only if enabling the hosted LLM path.

## Local setup

### Backend configuration

Create backend/.env using backend/.env.example as a starting point:

    APP_ENV=development
    SECRET_KEY=replace-with-a-long-random-secret
    DATABASE_URL=sqlite:///./tasks.db
    FRONTEND_URL=http://localhost:3000
    # Optional:
    OPENAI_API_KEY=

Do not commit the real .env file or API keys.

### Start the API

    cd backend
    python -m venv .venv
    # macOS / Linux
    source .venv/bin/activate
    # Windows PowerShell
    # .venv\Scripts\Activate.ps1
    pip install -r requirements.txt
    uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

API URLs:
- Health: http://localhost:8000/health
- API root: http://localhost:8000/
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Start the frontend

In a separate terminal, copy frontend/.env.example to frontend/.env.local and set BACKEND_URL to the backend address (default: http://127.0.0.1:8000):

    cd frontend
    npm ci
    npm run dev

Open http://localhost:3000. The browser calls the same-origin /api path; Next.js rewrites requests to the server-side BACKEND_URL. Set BACKEND_URL in the Vercel project environment for deployment.

## API overview

The backend registers routers under the /api prefix.

| Area | Base path | Purpose |
|---|---|---|
| Tasks | /api/tasks | Task CRUD and queries |
| Chatbot | /api/chat | Conversational task assistant |
| Statistics | /api/stats | Dashboard metrics and suggestions |
| History | /api/history | Activity history |

Use the live OpenAPI document at /docs for exact methods, request schemas, filters, and response shapes.

## Docker

The backend includes a Dockerfile. A repository-level Compose file is not currently present at the root, so the local commands above are the documented setup path. For deployment, build and run the backend image from backend/ and configure environment variables in the hosting platform.

## Testing and quality

Backend API tests cover health checks, task creation/listing/filtering, task updates and completion, deletion, dashboard statistics, activity history, validation, and missing-task responses.

Run backend tests:

    cd backend
    pip install -r requirements-dev.txt
    python -m pytest -q

Run frontend checks:

    cd frontend
    npm ci
    npm run lint
    npm run build

GitHub Actions has completed the current PR checks successfully: backend syntax checks and API tests passed (**6 passed, 6 deprecation warnings**); frontend lint and Next.js production build passed. The npm audit reported **0 known vulnerabilities**. The lint step still reports non-blocking warnings, including unused imports, state updates triggered from effects, and `Date.now()` use in the chatbot; npm also reports peer-dependency warnings because ESLint 10 exceeds the peer range declared by several Next.js ESLint plugins. These are quality follow-ups, not test/build failures.

## Security and production considerations

- Demo session behavior is not server-enforced authentication; the backend currently uses one shared `demo_user` for task and analytics endpoints.
- The login page is only a client-side demo gate and does not protect direct API requests. The backend refuses `APP_ENV=production` by default because server-side authentication and tenant isolation are not implemented. The `ALLOW_INSECURE_DEMO_IN_PRODUCTION=true` override is strictly for isolated, non-confidential portfolio demos and does not make the application suitable for real customer data.
- Configure a strong secret and restrict CORS to known frontend origins.
- Validate task and chat inputs on the server.
- The resume upload endpoint rejects PDF files larger than 10 MB; apply request size limits and rate limits to AI-backed endpoints as well.
- Avoid logging secrets or private task content.
- Use a managed database and migrations for persistent production deployments.
- Review authorization and user-data isolation before allowing multiple real users.

## Roadmap

- Introduce server-side authentication and per-user task ownership.
- Add database migrations and production database configuration.
- Add a privacy-safe demo video and screenshots after the live demo is verified.

## License

No root-level license file was identified during this review. Contact the repository owner for reuse permissions.
