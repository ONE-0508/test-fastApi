
.PHONY: dev debug db-migrate db-upgrade db-downgrade test test-unit test-integration test-e2e test-smoke

dev:
	export PYTHONDONTWRITEBYTECODE=1; \
	uv run --package web-service fastapi dev apps/web-service/apps/main.py --port 8080


debug:
	export PYTHONDONTWRITEBYTECODE=1; \
	uv run --package web-service python -m debugpy --listen 0.0.0.0:5678 --wait-for-client -m fastapi dev apps/web-service/apps/main.py --port 8000

db-migrate:
	uv run --package web-service alembic -c apps/web-service/alembic.ini revision --autogenerate -m "$(message)"

db-upgrade:
	uv run --package web-service alembic -c apps/web-service/alembic.ini upgrade head

db-downgrade:
	uv run --package web-service alembic -c apps/web-service/alembic.ini downgrade $(version)

test:
	uv run --package web-service pytest apps/web-service/test/unit/ apps/web-service/test/integration/ -q --cov=apps --cov-report=term-missing --cov-fail-under=80

test-unit:
	uv run --package web-service pytest apps/web-service/test/unit/ -q

test-integration:
	uv run --package web-service pytest apps/web-service/test/integration/ -q

test-e2e:
	uv run --package web-service pytest apps/web-service/test/e2e/ -q

test-smoke:
	uv run --package web-service pytest apps/web-service/test/unit/ apps/web-service/test/integration/ apps/web-service/test/e2e/ -q -m smoke
