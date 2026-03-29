# Neurolytics

**Predictive cognitive simulation for marketing content.**

Neurolytics uses AI-based neural response modeling to predict how marketing content
(video, audio, text) performs cognitively — measuring attention, emotion, memory
encoding, cognitive load, and decision intent — before you spend a single euro.

> Built on Meta's TRIBE v2 brain foundation model with an abstraction layer for
> model swappability. MVP runs entirely with a mock model (no GPU required).

## Architecture

```
┌─────────────┐     ┌─────────────────┐     ┌──────────────┐
│   Next.js   │────>│   FastAPI API   │────>│   PostgreSQL  │
│   Frontend  │<────│   (Backend)     │<────│   Database    │
│   :3000     │     │   :8000         │     │   :5432       │
└─────────────┘     └────────┬────────┘     └──────────────┘
                             │
                    ┌────────▼────────┐     ┌──────────────┐
                    │  Celery Worker  │────>│    Redis      │
                    │  (Analysis)     │<────│    :6379      │
                    └────────┬────────┘     └──────────────┘
                             │
                    ┌────────▼────────┐
                    │  Brain Model    │
                    │  (Mock / TRIBE) │
                    └─────────────────┘
```

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14, Tailwind CSS, Recharts, TypeScript |
| Backend | FastAPI, SQLAlchemy 2.0 (async), Pydantic v2 |
| Workers | Celery + Redis |
| Database | PostgreSQL 15 |
| Brain Model | TRIBE v2 abstraction (mock for dev) |
| Auth | JWT + bcrypt |
| Infrastructure | Docker Compose, Nginx, GitHub Actions |

## Quick Start

```bash
# 1. Clone and configure
cp .env.example .env

# 2. Start all services
docker-compose up -d

# 3. Access the application
open http://localhost        # Frontend (via Nginx)
open http://localhost:8000/docs  # API documentation (Swagger)
```

## Development Setup

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"

# Run API server
uvicorn app.main:app --reload --port 8000

# Run Celery worker
celery -A app.workers.celery_app worker --loglevel=info
```

### Frontend

```bash
cd frontend
npm install
npm run dev   # http://localhost:3000
```

### Running Tests

```bash
cd backend
pip install aiosqlite  # For SQLite test DB
pytest tests/ -v
```

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection (async) | `postgresql+asyncpg://...` |
| `REDIS_URL` | Redis connection | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT signing key | `change-this-in-production` |
| `USE_MOCK_MODEL` | Use mock brain model | `true` |
| `S3_BUCKET` | File storage bucket | (empty = local storage) |
| `ANTHROPIC_API_KEY` | For LLM recommendations | (optional) |

See `.env.example` for all variables.

## API Documentation

When running, interactive API docs are available at:
- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

### Key Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/v1/auth/register` | Create account |
| `POST` | `/api/v1/auth/login` | Get JWT token |
| `POST` | `/api/v1/upload/` | Upload content file |
| `POST` | `/api/v1/analysis/` | Trigger analysis |
| `GET` | `/api/v1/analysis/{id}` | Poll status |
| `GET` | `/api/v1/analysis/{id}/results` | Get full results |
| `POST` | `/api/v1/ab-tests/` | Create A/B comparison |

## TRIBE v2 Integration

The brain model uses an abstraction layer (`backend/app/brain/base.py`) that allows
swapping between:

- **MockModel** (default) — Generates realistic synthetic data. No GPU needed.
- **TribeV2Model** — Real TRIBE v2 inference. Requires GPU + model weights.

See `ml/README.md` for TRIBE v2 setup instructions.

## Pricing Tiers

| Tier | Analyses/Month | Price |
|------|---------------|-------|
| Starter | 10 | EUR 29/mo |
| Pro | 100 | EUR 99/mo |
| Agency | 500 | EUR 299/mo |
| Enterprise | Unlimited | Custom |

## Roadmap

- [ ] Real TRIBE v2 integration on GPU infrastructure
- [ ] Stripe payment integration
- [ ] LLM-powered narrative recommendations (Claude API)
- [ ] Meta Ads API integration (auto-analyze before publish)
- [ ] Real-time video analysis (streaming)
- [ ] Multi-language content support
- [ ] Custom model fine-tuning on marketing content
- [ ] Figma plugin for design content analysis

## License

- **Application code:** MIT
- **TRIBE v2 model:** CC BY-NC (Meta Research). See `ml/README.md`.
