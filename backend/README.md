---
title: TaskAI Backend
emoji: 🚀
colorFrom: indigo
colorTo: orange
sdk: docker
pinned: false
---

# TaskAI — FastAPI Backend

This is the FastAPI backend for [TASKAI](https://github.com/nightowl0487-a11y/TASKAI), an AI-powered task manager.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | API info |
| GET | `/health` | Health check |
| GET | `/docs` | Swagger UI |
| GET/POST | `/api/tasks/` | Task CRUD |
| POST | `/api/chat/` | AI Chatbot |
| GET | `/api/stats/dashboard` | Dashboard stats |
| GET | `/api/history/` | Activity log |

## Security limitation

This backend currently runs as a shared portfolio demo. It does not enforce user authentication or tenant isolation; all task data uses the shared `demo_user`. The frontend login is not an API security boundary. Do not store private or confidential data or expose this service as a multi-user production application.

## Environment Variables

Set these as **Secrets** in your Hugging Face Space settings:

| Variable | Required | Description |
|----------|----------|-------------|
| `OPENAI_API_KEY` | Optional | Enables GPT responses (falls back to rule engine if not set) |
| `FRONTEND_URL` | Recommended | Your Vercel frontend URL for CORS (e.g. `https://your-app.vercel.app`) |
| `SECRET_KEY` | Recommended | A random secret string |

## Deployment

This Space uses the **Docker** SDK. The `Dockerfile` at the root handles everything automatically.

1. Push the contents of the `backend/` folder to a new Hugging Face Space
2. Set the environment secrets above
3. The Space will build and run automatically
