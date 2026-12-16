.PHONY: backend ollama health

backend:
	uv run --env-file .env uvicorn src.api.server:app --host 0.0.0.0 --port 8000 --reload

ollama:
	ollama serve

health:
	curl -s http://127.0.0.1:8000/api/v1/health
