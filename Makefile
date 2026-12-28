BACKEND_DIR := backend
FRONTEND_DIR := frontend
UV_CACHE_DIR := /tmp/uv-cache
BACKEND_HOST := 127.0.0.1
BACKEND_PORT := 8000
FRONTEND_HOST := 127.0.0.1
FRONTEND_PORT := 5173

PYTEST_CMD := cd $(BACKEND_DIR) && UV_CACHE_DIR=$(UV_CACHE_DIR) uv run pytest
FRONTEND_LINT_CMD := cd $(FRONTEND_DIR) && npm run lint
FRONTEND_BUILD_CMD := cd $(FRONTEND_DIR) && npm run build
BACKEND_SERVE_CMD := cd $(BACKEND_DIR) && UV_CACHE_DIR=$(UV_CACHE_DIR) uv run uvicorn api.main:app --reload --host $(BACKEND_HOST) --port $(BACKEND_PORT)
FRONTEND_DEV_CMD := cd $(FRONTEND_DIR) && npm run dev -- --host $(FRONTEND_HOST) --port $(FRONTEND_PORT)

.PHONY: all check install backend-test frontend-lint frontend-build backend-serve frontend-dev dev help

help:
	@echo "Targets:"
	@echo "  make install        Install backend and frontend dependencies."
	@echo "  make all           Run backend tests, frontend lint and frontend build."
	@echo "  make check         Alias for make all."
	@echo "  make backend-test  Run backend pytest."
	@echo "  make frontend-lint Run frontend lint."
	@echo "  make frontend-build Run frontend build."
	@echo "  make backend-serve Run the FastAPI development server."
	@echo "  make frontend-dev  Run the Vite development server."
	@echo "  make dev           Run backend and frontend together."

install:
	@echo "Installing backend dependencies..."
	cd $(BACKEND_DIR) && uv sync
	@echo "Installing frontend dependencies..."
	cd $(FRONTEND_DIR) && npm install

all: check

check: backend-test frontend-lint frontend-build
	@echo "Validação completa concluída."

backend-test:
	@echo "Executando testes do backend..."
	$(PYTEST_CMD)

frontend-lint:
	@echo "Executando lint do frontend..."
	$(FRONTEND_LINT_CMD)

frontend-build:
	@echo "Construindo frontend..."
	$(FRONTEND_BUILD_CMD)

backend-serve:
	$(BACKEND_SERVE_CMD)

frontend-dev:
	$(FRONTEND_DEV_CMD)

dev:
	@echo "Subindo backend e frontend juntos..."
	@$(BACKEND_SERVE_CMD) & \
	BACKEND_PID=$$!; \
	$(FRONTEND_DEV_CMD) & \
	FRONTEND_PID=$$!; \
	trap 'kill $$BACKEND_PID $$FRONTEND_PID 2>/dev/null' INT TERM; \
	wait
