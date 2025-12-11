.PHONY: help services stop-services worker ui start stop logs-ui logs-worker

# Ensure logs directory exists
$(shell mkdir -p logs)

# --- Docker Services ---
services:
	@echo "🚀 Starting Docker Infrastructure (DB, Temporal, ClickHouse)..."
	docker-compose up -d
	@echo "✅ Docker Services Running."

stop-services:
	@echo "🛑 Stopping Docker Infrastructure..."
	docker-compose down
	@echo "✅ Docker Services Stopped."

# --- Local Processes ---
worker:
	@echo "👷 Starting Temporal Worker..."
	./start_temporal_worker.sh

ui:
	@echo "🖥️ Starting Web Dashboard..."
	./start_ui.sh

# --- Master Commands ---

# Start everything in the background
start: services
	@echo "🚀 Starting Local Worker & UI in background..."
	@nohup ./start_temporal_worker.sh > logs/worker.log 2>&1 & echo $$! > .worker.pid
	@nohup ./start_ui.sh > logs/ui.log 2>&1 & echo $$! > .ui.pid
	@echo "✅ All systems go!"
	@echo "   👉 Dashboard: http://localhost:8000"
	@echo "   👉 Temporal:  http://localhost:8233"
	@echo "   📄 Worker Log: logs/worker.log"
	@echo "   📄 UI Log:     logs/ui.log"

# Stop everything
stop:
	@echo "🛑 Shutting down everything..."
	@# Kill by PID file if exists
	@-if [ -f .worker.pid ]; then kill `cat .worker.pid` 2>/dev/null || true; rm .worker.pid; fi
	@-if [ -f .ui.pid ]; then kill `cat .ui.pid` 2>/dev/null || true; rm .ui.pid; fi
	@# Fail-safe pkill
	@-pkill -f "python.*temporal.worker" || true
	@-pkill -f "uvicorn.*app.main:app" || true
	@make stop-services
	@echo "✅ Shutdown complete."

# View Logs
tail-worker:
	tail -f logs/worker.log

tail-ui:
	tail -f logs/ui.log

# Help
help:
	@echo "Available commands:"
	@echo ""
	@echo "Docker Services:"
	@echo "  make services       - Start Docker Infrastructure (DB, Temporal, ClickHouse)"
	@echo "  make stop-services  - Stop Docker Infrastructure"
	@echo ""
	@echo "Local Processes:"
	@echo "  make worker         - Start Temporal Worker (foreground)"
	@echo "  make ui             - Start Web Dashboard (foreground)"
	@echo ""
	@echo "Master Commands (Background):"
	@echo "  make start          - Start services, worker, and UI in background"
	@echo "  make stop           - Stop everything"
	@echo ""
	@echo "Logs:"
	@echo "  make tail-worker    - Tail worker logs"
	@echo "  make tail-ui        - Tail UI logs"
