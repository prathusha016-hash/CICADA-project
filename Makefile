.PHONY: dev-backend dev-collector dev-frontend test reset-demo help

help:
	@echo "CICADA Automation Targets:"
	@echo "  dev-backend    : Start FastAPI SaaS backend on port 8000"
	@echo "  dev-collector  : Start local collector agent & egress API on port 9100"
	@echo "  dev-frontend   : Start React Vite development server on port 5173"
	@echo "  test           : Run all automated tests (pytest + unit tests)"
	@echo "  reset-demo     : Reseed database and reset simulator to normal baseline"

dev-backend:
	cd backend && uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

dev-collector:
	cd collector && python main.py

dev-frontend:
	cd frontend && npm run dev

test:
	pytest tests/

reset-demo:
	python scripts/demo_reset.py
