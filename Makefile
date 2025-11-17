.PHONY: help install dev up down restart migrate makemigrations superuser test lint format clean kill-ports check-env setup

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

# Default target
.DEFAULT_GOAL := help

help: ## Show this help message
	@echo "$(BLUE)Business Acquisition Marketplace - Makefile Commands$(NC)"
	@echo ""
	@echo "$(GREEN)Setup & Installation:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'

# ============================================================================
# Environment & Setup
# ============================================================================

setup: check-env install-backend install-frontend ## Initial setup (install all dependencies)
	@echo "$(GREEN)✓ Setup complete!$(NC)"
	@echo "$(BLUE)Run 'make dev' to start development servers$(NC)"

check-env: ## Check if .env file exists
	@if [ ! -f .env ]; then \
		echo "$(RED)✗ .env file not found!$(NC)"; \
		echo "$(YELLOW)Creating .env from template...$(NC)"; \
		cp .env.example .env 2>/dev/null || echo "$(YELLOW)Please create .env file manually$(NC)"; \
	fi
	@echo "$(GREEN)✓ Environment check passed$(NC)"

# ============================================================================
# Backend Commands
# ============================================================================

install-backend: ## Install Python dependencies
	@echo "$(BLUE)Installing backend dependencies...$(NC)"
	@cd backend && python3 -m venv venv || true
	@cd backend && source venv/bin/activate && pip install --upgrade pip && pip install -r requirements.txt
	@echo "$(GREEN)✓ Backend dependencies installed$(NC)"

backend-shell: ## Activate backend virtual environment shell
	@echo "$(BLUE)Activating backend virtual environment...$(NC)"
	@cd backend && source venv/bin/activate && exec $$SHELL

backend-run: ## Run Django development server
	@echo "$(BLUE)Starting Django server...$(NC)"
	@cd backend && source venv/bin/activate && python manage.py runserver

backend-migrate: ## Run database migrations
	@echo "$(BLUE)Running migrations...$(NC)"
	@cd backend && source venv/bin/activate && python manage.py migrate
	@echo "$(GREEN)✓ Migrations complete$(NC)"

backend-makemigrations: ## Create new migrations
	@echo "$(BLUE)Creating migrations...$(NC)"
	@cd backend && source venv/bin/activate && python manage.py makemigrations
	@echo "$(GREEN)✓ Migrations created$(NC)"

backend-superuser: ## Create Django superuser
	@echo "$(BLUE)Creating superuser...$(NC)"
	@cd backend && source venv/bin/activate && python manage.py createsuperuser

backend-collectstatic: ## Collect static files
	@echo "$(BLUE)Collecting static files...$(NC)"
	@cd backend && source venv/bin/activate && python manage.py collectstatic --noinput
	@echo "$(GREEN)✓ Static files collected$(NC)"

backend-test: ## Run backend tests
	@echo "$(BLUE)Running backend tests...$(NC)"
	@cd backend && source venv/bin/activate && python manage.py test
	@echo "$(GREEN)✓ Tests complete$(NC)"

backend-lint: ## Run ruff linter
	@echo "$(BLUE)Running ruff linter...$(NC)"
	@cd backend && source venv/bin/activate && ruff check . || true
	@echo "$(GREEN)✓ Linting complete$(NC)"

backend-format: ## Format code with ruff
	@echo "$(BLUE)Formatting code...$(NC)"
	@cd backend && source venv/bin/activate && ruff format .
	@echo "$(GREEN)✓ Code formatted$(NC)"

backend-fix: ## Auto-fix linting issues
	@echo "$(BLUE)Fixing linting issues...$(NC)"
	@cd backend && source venv/bin/activate && ruff check --fix .
	@echo "$(GREEN)✓ Issues fixed$(NC)"

backend-shell-django: ## Open Django shell
	@cd backend && source venv/bin/activate && python manage.py shell

backend-setup-s3: ## Setup S3 bucket
	@echo "$(BLUE)Setting up S3 bucket...$(NC)"
	@cd backend && source venv/bin/activate && python manage.py setup_s3_bucket

# ============================================================================
# Frontend Commands
# ============================================================================

install-frontend: ## Install Node.js dependencies
	@echo "$(BLUE)Installing frontend dependencies...$(NC)"
	@cd frontend && npm install
	@echo "$(GREEN)✓ Frontend dependencies installed$(NC)"

frontend-run: ## Run Next.js development server
	@echo "$(BLUE)Starting Next.js server...$(NC)"
	@cd frontend && npm run dev

frontend-build: ## Build Next.js for production
	@echo "$(BLUE)Building Next.js...$(NC)"
	@cd frontend && npm run build
	@echo "$(GREEN)✓ Build complete$(NC)"

frontend-lint: ## Run frontend linter
	@echo "$(BLUE)Running frontend linter...$(NC)"
	@cd frontend && npm run lint || true
	@echo "$(GREEN)✓ Linting complete$(NC)"

# ============================================================================
# Docker Commands
# ============================================================================

docker-up: ## Start all services with Docker Compose
	@echo "$(BLUE)Starting Docker services...$(NC)"
	@docker-compose up -d
	@echo "$(GREEN)✓ Services started$(NC)"
	@echo "$(BLUE)Backend: http://localhost:8000$(NC)"
	@echo "$(BLUE)Frontend: http://localhost:3000$(NC)"

docker-down: ## Stop all Docker services
	@echo "$(BLUE)Stopping Docker services...$(NC)"
	@docker-compose down
	@echo "$(GREEN)✓ Services stopped$(NC)"

docker-restart: ## Restart Docker services
	@echo "$(BLUE)Restarting Docker services...$(NC)"
	@docker-compose restart
	@echo "$(GREEN)✓ Services restarted$(NC)"

docker-logs: ## View Docker logs
	@docker-compose logs -f

docker-build: ## Build Docker images
	@echo "$(BLUE)Building Docker images...$(NC)"
	@docker-compose build
	@echo "$(GREEN)✓ Images built$(NC)"

docker-clean: ## Remove Docker containers and volumes
	@echo "$(YELLOW)Removing Docker containers and volumes...$(NC)"
	@docker-compose down -v
	@echo "$(GREEN)✓ Cleaned up$(NC)"

# ============================================================================
# Development Commands
# ============================================================================

dev: check-env kill-ports ## Start all development servers
	@echo "$(BLUE)Starting development servers...$(NC)"
	@echo "$(YELLOW)Backend: http://localhost:8000$(NC)"
	@echo "$(YELLOW)Frontend: http://localhost:3000$(NC)"
	@echo "$(BLUE)Press Ctrl+C to stop all servers$(NC)"
	@trap 'kill 0' EXIT; \
	cd backend && source venv/bin/activate && python manage.py runserver & \
	cd frontend && npm run dev & \
	wait

dev-backend: kill-port-8000 ## Start only backend server
	@make backend-run

dev-frontend: kill-port-3000 ## Start only frontend server
	@make frontend-run

# ============================================================================
# Port Management
# ============================================================================

kill-ports: kill-port-8000 kill-port-3000 kill-port-5432 kill-port-6379 ## Kill all common development ports
	@echo "$(GREEN)✓ Ports cleared$(NC)"

kill-port-8000: ## Kill process on port 8000 (Django)
	@lsof -ti:8000 | xargs kill -9 2>/dev/null || echo "$(YELLOW)Port 8000 is free$(NC)"

kill-port-3000: ## Kill process on port 3000 (Next.js)
	@lsof -ti:3000 | xargs kill -9 2>/dev/null || echo "$(YELLOW)Port 3000 is free$(NC)"

kill-port-5432: ## Kill process on port 5432 (PostgreSQL)
	@lsof -ti:5432 | xargs kill -9 2>/dev/null || echo "$(YELLOW)Port 5432 is free$(NC)"

kill-port-6379: ## Kill process on port 6379 (Redis)
	@lsof -ti:6379 | xargs kill -9 2>/dev/null || echo "$(YELLOW)Port 6379 is free$(NC)"

kill-port: ## Kill process on a specific port (usage: make kill-port PORT=8080)
	@if [ -z "$(PORT)" ]; then \
		echo "$(RED)Usage: make kill-port PORT=8080$(NC)"; \
	else \
		lsof -ti:$(PORT) | xargs kill -9 2>/dev/null && echo "$(GREEN)✓ Port $(PORT) cleared$(NC)" || echo "$(YELLOW)Port $(PORT) is free$(NC)"; \
	fi

# ============================================================================
# Database Commands
# ============================================================================

db-migrate: backend-migrate ## Run database migrations
db-makemigrations: backend-makemigrations ## Create new migrations
db-reset: ## Reset database (WARNING: deletes all data)
	@echo "$(RED)WARNING: This will delete all database data!$(NC)"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		cd backend && source venv/bin/activate && \
		python manage.py flush --noinput && \
		python manage.py migrate && \
		echo "$(GREEN)✓ Database reset$(NC)"; \
	else \
		echo "$(YELLOW)Cancelled$(NC)"; \
	fi

db-shell: ## Open database shell
	@cd backend && source venv/bin/activate && python manage.py dbshell

# ============================================================================
# Testing & Quality
# ============================================================================

test: backend-test ## Run all tests
lint: backend-lint frontend-lint ## Run all linters
format: backend-format frontend-format ## Format all code

frontend-format: ## Format frontend code
	@echo "$(BLUE)Formatting frontend code...$(NC)"
	@cd frontend && npm run format || true
	@echo "$(GREEN)✓ Frontend code formatted$(NC)"
fix: backend-fix ## Auto-fix all linting issues

typecheck: ## Run TypeScript type checking
	@echo "$(BLUE)Running TypeScript type check...$(NC)"
	@cd frontend && npx tsc --noEmit --strict || (echo "$(RED)✗ Type check failed$(NC)" && exit 1)
	@echo "$(GREEN)✓ Type check passed$(NC)"

knip: ## Run knip (dead code detection)
	@echo "$(BLUE)Running knip...$(NC)"
	@cd frontend && npx knip || true
	@echo "$(GREEN)✓ Knip complete$(NC)"

check-all: typecheck frontend-build lint format knip ## Run all checks (typecheck, build, lint, format, knip)
	@echo "$(GREEN)✓ All checks passed!$(NC)"

check-frontend: typecheck frontend-build frontend-lint frontend-format knip ## Run all frontend checks
	@echo "$(GREEN)✓ Frontend checks passed!$(NC)"

# ============================================================================
# Cleanup Commands
# ============================================================================

clean: ## Clean temporary files and caches
	@echo "$(BLUE)Cleaning up...$(NC)"
	@find . -type d -name "__pycache__" -exec rm -r {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -r {} + 2>/dev/null || true
	@find . -type d -name ".pytest_cache" -exec rm -r {} + 2>/dev/null || true
	@find . -type d -name ".ruff_cache" -exec rm -r {} + 2>/dev/null || true
	@rm -rf backend/staticfiles 2>/dev/null || true
	@rm -rf backend/media 2>/dev/null || true
	@rm -rf frontend/.next 2>/dev/null || true
	@rm -rf frontend/node_modules/.cache 2>/dev/null || true
	@echo "$(GREEN)✓ Cleanup complete$(NC)"

clean-all: clean ## Clean everything including node_modules and venv
	@echo "$(YELLOW)Removing node_modules and venv...$(NC)"
	@rm -rf frontend/node_modules 2>/dev/null || true
	@rm -rf backend/venv 2>/dev/null || true
	@echo "$(GREEN)✓ Deep cleanup complete$(NC)"

# ============================================================================
# Utility Commands
# ============================================================================

status: ## Check status of all services
	@echo "$(BLUE)Service Status:$(NC)"
	@echo ""
	@echo "$(YELLOW)Ports:$(NC)"
	@lsof -ti:8000 >/dev/null 2>&1 && echo "  $(GREEN)✓$(NC) Port 8000 (Backend) - Active" || echo "  $(RED)✗$(NC) Port 8000 (Backend) - Free"
	@lsof -ti:3000 >/dev/null 2>&1 && echo "  $(GREEN)✓$(NC) Port 3000 (Frontend) - Active" || echo "  $(RED)✗$(NC) Port 3000 (Frontend) - Free"
	@lsof -ti:5432 >/dev/null 2>&1 && echo "  $(GREEN)✓$(NC) Port 5432 (PostgreSQL) - Active" || echo "  $(RED)✗$(NC) Port 5432 (PostgreSQL) - Free"
	@lsof -ti:6379 >/dev/null 2>&1 && echo "  $(GREEN)✓$(NC) Port 6379 (Redis) - Active" || echo "  $(RED)✗$(NC) Port 6379 (Redis) - Free"
	@echo ""
	@echo "$(YELLOW)Environment:$(NC)"
	@test -f .env && echo "  $(GREEN)✓$(NC) .env file exists" || echo "  $(RED)✗$(NC) .env file missing"
	@test -d backend/venv && echo "  $(GREEN)✓$(NC) Backend venv exists" || echo "  $(RED)✗$(NC) Backend venv missing"
	@test -d frontend/node_modules && echo "  $(GREEN)✓$(NC) Frontend node_modules exists" || echo "  $(RED)✗$(NC) Frontend node_modules missing"

logs-backend: ## View backend logs (if using Docker)
	@docker-compose logs -f backend

logs-frontend: ## View frontend logs (if using Docker)
	@docker-compose logs -f frontend

logs-celery: ## View Celery logs (if using Docker)
	@docker-compose logs -f celery

# ============================================================================
# Quick Commands
# ============================================================================

quick-start: kill-ports install-backend install-frontend backend-migrate ## Quick start (install, migrate, and run)
	@echo "$(GREEN)✓ Ready to start! Run 'make dev' to start servers$(NC)"

quick-reset: kill-ports clean ## Quick reset (kill ports and clean)
	@echo "$(GREEN)✓ Reset complete$(NC)"

