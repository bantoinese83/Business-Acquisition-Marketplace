# Business Acquisition Marketplace

<p align="left">
  <a href="https://www.python.org/" target="_blank" rel="noreferrer">
    <img src="https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white" alt="Python 3.11 badge" />
  </a>
  <a href="https://nodejs.org/" target="_blank" rel="noreferrer">
    <img src="https://img.shields.io/badge/node.js-18-339933?logo=node.js&logoColor=white" alt="Node.js 18 badge" />
  </a>
  <a href="https://nextjs.org/" target="_blank" rel="noreferrer">
    <img src="https://img.shields.io/badge/next.js-14-000000?logo=next.js&logoColor=white" alt="Next.js 14 badge" />
  </a>
  <a href="https://www.djangoproject.com/" target="_blank" rel="noreferrer">
    <img src="https://img.shields.io/badge/django-4.2-092E20?logo=django&logoColor=white" alt="Django 4.2 badge" />
  </a>
  <a href="#license">
    <img src="https://img.shields.io/badge/license-Proprietary-555555" alt="License badge" />
  </a>
  <a href="#development-workflow--quality-gates">
    <img src="https://img.shields.io/badge/ci-ready-blue?logo=githubactions&logoColor=white" alt="CI Ready badge" />
  </a>
</p>

A secure, audit-ready platform for business owners and qualified acquirers to list, diligence, and close transactions end-to-end.

> **TL;DR**
> - Backend: Django + PostgreSQL + Redis + Celery + Channels
> - Frontend: Next.js App Router + Tailwind + React Query + Zustand
> - Infra ready: Docker, Makefile/npm workflows, Neon/Postgres, AWS S3 helpers

## Architecture

- **Backend**: Django + Django REST Framework
- **Frontend**: Next.js + TypeScript
- **Database**: PostgreSQL
- **Cache/Queue**: Redis
- **Task Queue**: Celery
- **Real-time**: Django Channels (WebSockets)
- **Object Storage**: AWS S3 (via `django-storages`)
- **CI Hooks**: Makefile + npm scripts (typecheck, lint, format, Knip)

### Monorepo at a Glance

| Layer | Tech | Highlights |
| --- | --- | --- |
| Backend | Django 4.2, DRF, Celery, Channels | JWT auth, RBAC, audit logging, escrow hooks, data rooms, S3 integration |
| Frontend | Next.js 14 App Router, React 18, Tailwind, React Query | Marketing pages, onboarding forms, reusable UI components, error boundaries |
| Tooling | Makefile, npm scripts, Docker, Ruff, ESLint, TypeScript, Knip | `make dev`, `npm run check:all`, port killers, quality gate in one command |
| Infra Ready | Neon/Postgres, Redis, AWS S3 | `.env` templates, SSL-ready DB config, automatic S3 bucket bootstrap |

## Project Structure

```
.
├── backend/          # Django backend
│   ├── config/       # Django project settings
│   ├── apps/         # Django apps
│   └── manage.py
├── frontend/         # Next.js frontend
│   ├── src/
│   ├── public/
│   └── package.json
├── docker-compose.yml
├── Dockerfile.backend
├── Dockerfile.frontend
└── README.md
```

## Quick Start

### Prerequisites

- Docker & Docker Compose (optional)
- Python 3.11+
- Node.js 18+
- Make (for Makefile commands)

### Local Development

**Option 1: Using Makefile (Recommended)**
```bash
# Initial setup
make setup

# Start all development servers
make dev

# Or start individually
make dev-backend    # Backend only
make dev-frontend   # Frontend only
```

**Option 2: Using npm scripts**
```bash
# Initial setup
npm run setup

# Start all development servers
npm run dev
```

**Option 3: Using Docker**
```bash
# Start all services
make docker-up
# or
npm run docker:up
```

**Option 4: Manual**
1. Clone the repository
2. Copy `.env.example` to `.env` and configure
3. Run `docker-compose up` for full stack
4. Or run backend/frontend separately (see below)

### Backend Setup

**Using Makefile:**
```bash
make install-backend    # Install dependencies
make backend-migrate    # Run migrations
make backend-superuser  # Create superuser
make backend-run       # Start server
```

**Or manually:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Frontend Setup

**Using Makefile:**
```bash
make install-frontend  # Install dependencies
make frontend-run      # Start server
```

**Or manually:**
```bash
cd frontend
npm install
npm run dev
```

## Available Commands

### Makefile Commands

Run `make help` to see all available commands. Common commands:

**Development:**
- `make dev` - Start all development servers
- `make dev-backend` - Start only backend
- `make dev-frontend` - Start only frontend
- `make status` - Check service status

**Setup & Installation:**
- `make setup` - Complete initial setup
- `make install-backend` - Install Python dependencies
- `make install-frontend` - Install Node.js dependencies

**Database:**
- `make migrate` - Run migrations
- `make makemigrations` - Create new migrations
- `make superuser` - Create Django superuser
- `make db-reset` - Reset database (WARNING: deletes data)

**Port Management:**
- `make kill-ports` - Kill all common development ports
- `make kill-port-8000` - Kill port 8000 (Django)
- `make kill-port-3000` - Kill port 3000 (Next.js)
- `make kill-port PORT=8080` - Kill specific port

**Code Quality:**
- `make lint` - Run all linters
- `make format` - Format all code
- `make fix` - Auto-fix linting issues
- `make test` - Run all tests

**Docker:**
- `make docker-up` - Start Docker services
- `make docker-down` - Stop Docker services
- `make docker-logs` - View Docker logs

**Cleanup:**
- `make clean` - Clean temporary files
- `make clean-all` - Deep clean (removes node_modules, venv)

### npm Scripts

All Makefile commands are also available as npm scripts:
- `npm run dev` - Start all servers
- `npm run migrate` - Run migrations
- `npm run lint` - Run linters
- `npm run kill:ports` - Kill ports
- `npm run status` - Check status
- And many more... (see `package.json`)

## Features

- Business listings (public/private)
- Due diligence data rooms
- Secure messaging
- Digital document signing (DocuSign/HelloSign integration)
- Escrow integration
- Advanced search & filtering
- Buyer qualification
- User profiles
- Transaction workflow
- Real-time notifications
- Automatic S3 bucket creation

### Backend Capabilities

- **Accounts & RBAC**: Custom user model, buyer/seller roles, audit logging, JWT auth.
- **Listings & Transactions**: Publish workflows, offers, milestones, escrow placeholders.
- **Data Rooms & Documents**: Secure file uploads, validation, DocuSign/HelloSign hooks.
- **Messaging & Notifications**: Channels + Redis for real-time messaging, unread counts, WS routing.
- **Ops & Security**: Request logging middleware, security headers, throttling defaults, S3 bootstrap command.

### Frontend Capabilities

- **Marketing Experience**: Hero, feature highlights, “How it works”, About, Help, Blog.
- **Auth Flows**: Login + register with validation, buyer/seller selection, client-side guards.
- **Reusable UI**: `Button`, `LinkButton`, `Input`, `Card`, `Badge`, `Icon`, `ErrorBoundary`, `LoadingSpinner`.
- **Accessibility**: Keyboard navigation, focus trapping in mobile nav, ARIA labels, semantic headings.
- **State & Data**: React Query provider, axios API layer, hooks ready for integrating live endpoints.

## Frontend Routes & Pages

| Route | Description |
| --- | --- |
| `/` | Marketing landing page with hero, feature highlights, and CTA buttons |
| `/login` | Secure sign-in form with validation, error handling, and loading states |
| `/register` | Buyer/seller registration flow with password confirmation and user-type selection |
| `/contact` | Contact form with validation for name, email, subject, and message |
| `/listings` | Placeholder grid prepared for future dynamic listing data |
| `/how-it-works` | Step-by-step explanation of the transaction workflow |
| `/about` | Platform mission, differentiators, and trust signals |
| `/help`, `/blog`, `/privacy`, `/terms` | Supporting information pages ready for content |

All routes follow Next.js App Router conventions and support client-side navigation via reusable components (`Navbar`, `Footer`, `LinkButton`, etc.).

## Development Workflow & Quality Gates

| Action | Makefile | npm Script | Notes |
| --- | --- | --- | --- |
| Spin up everything | `make dev` | `npm run dev` | Boots backend + frontend with environment checks & port cleanup |
| Backend only | `make dev-backend` | `npm run dev:backend` | Django runserver with reload |
| Frontend only | `make dev-frontend` | `npm run dev:frontend` | Next.js App Router dev server |
| Install deps | `make setup` | `npm run setup` | Installs backend venv + frontend node modules |
| Quality gate | `make check-all` | `npm run check:all` | typecheck → build → lint → format → Knip dead-code sweep |
| Linting | `make lint` | `npm run lint` | Ruff for Python, ESLint for TS/JS |
| Formatting | `make format` | `npm run format` | Ruff formatter + Prettier |
| TypeScript only | `make typecheck` | `npm run typecheck:frontend` | Strict TS (`--noEmit --strict`) |
| Kill busy ports | `make kill-ports` | `npm run kill:ports` | Useful when re-running dev servers |

> **CI Tip:** Running `npm run check:all` locally mirrors the full suite run in CI/CD.

## Forms & Interactions

- **Reusable Inputs**: Shared `Input` component with labels, helper text, error states, and accessibility attributes.
- **Validation**: Client-side validation for email formats, password strength, and required fields.
- **Loading States**: Buttons indicate submission progress and disable repeat submissions.
- **Keyboard Support**: Full keyboard navigation, including Escape to close mobile menus and focus trapping.

## Accessibility & Quality

- **ARIA Attributes** on navigation controls, error banners, and forms.
- **Focus Management** for the mobile menu and interactive elements.
- **Responsive Design** across navigation, cards, and forms.
- **Quality Scripts**: `npm run check:all` or `make check-all` runs type checks, builds, linting, formatting, and dead-code detection.

## Screenshots

| View | Preview |
| --- | --- |
| Homepage | ![Homepage screenshot](docs/screenshots/homepage.png) |

## API Documentation

API docs available at `/api/docs/` when backend is running.

## S3 Bucket Setup

The application can automatically create the S3 bucket if it doesn't exist:

1. **Automatic (on startup)**: Set `AUTO_CREATE_S3_BUCKET=True` in `.env` (default)
2. **Manual command**: Run `python manage.py setup_s3_bucket`

The bucket will be created with proper CORS configuration for web access.

## License

Proprietary

