# Quick Start Guide

## 🚀 Getting Started in 3 Steps

```bash
# 1. Setup everything
make setup

# 2. Start development servers
make dev

# 3. Open your browser
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
```

## 📋 Common Commands

### Daily Development

```bash
make dev              # Start everything
make status           # Check what's running
make kill-ports       # Free up ports if needed
```

### Database Operations

```bash
make migrate          # Apply migrations
make makemigrations   # Create new migrations
make superuser        # Create admin user
```

### Code Quality

```bash
make lint             # Check code quality
make format           # Format code
make fix              # Auto-fix issues
make test             # Run tests
```

### Troubleshooting

```bash
# Port already in use?
make kill-ports

# Need to reset?
make clean            # Clean temp files
make kill-ports       # Free ports

# Check what's running
make status

# View logs (Docker)
make docker-logs
```

## 🎯 Quick Reference

| Task | Command |
|------|---------|
| Start all servers | `make dev` |
| Install dependencies | `make setup` |
| Run migrations | `make migrate` |
| Create superuser | `make superuser` |
| Kill ports | `make kill-ports` |
| Check status | `make status` |
| Format code | `make format` |
| Run tests | `make test` |
| Clean up | `make clean` |

## 🔧 Port Management

If you get "port already in use" errors:

```bash
# Kill all common ports
make kill-ports

# Kill specific port
make kill-port PORT=8080

# Or individual ports
make kill-port-8000   # Django
make kill-port-3000   # Next.js
make kill-port-5432  # PostgreSQL
make kill-port-6379   # Redis
```

## 🐳 Docker Commands

```bash
make docker-up        # Start all services
make docker-down      # Stop all services
make docker-logs      # View logs
make docker-restart   # Restart services
```

## 📦 npm Scripts (Alternative)

All Makefile commands are also available as npm scripts:

```bash
npm run dev           # Start all servers
npm run migrate       # Run migrations
npm run lint          # Run linters
npm run kill:ports    # Kill ports
npm run status        # Check status
```

## 🆘 Need Help?

```bash
make help             # Show all available commands
```

## 💡 Pro Tips

1. **Always check status first**: `make status`
2. **Kill ports before starting**: `make kill-ports && make dev`
3. **Use Docker for isolation**: `make docker-up`
4. **Clean regularly**: `make clean` to free up space
5. **Check logs**: `make docker-logs` for debugging

