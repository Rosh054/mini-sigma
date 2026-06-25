.PHONY: up down seed test test-local logs reset build clean

up:
	docker compose up -d --build

down:
	docker compose down

clean:
	docker compose down --remove-orphans
	-docker rm -f mini-sigma-redis-1 mini-sigma-postgres-1 mini-sigma-backend-1 mini-sigma-frontend-1

seed:
	docker compose exec backend python -m app.seed.seed_data

test:
	docker compose exec backend pytest tests/ -v

test-local:
	cd backend && pip install -q -r requirements.txt && PYTHONPATH=. pytest tests/test_sql_validator.py tests/test_pivot.py -v

logs:
	docker compose logs -f

reset:
	docker compose down -v
	docker compose up -d --build
	@echo "Waiting for services..."
	@sleep 10
	docker compose exec backend python -m app.seed.seed_data

build:
	docker compose build
