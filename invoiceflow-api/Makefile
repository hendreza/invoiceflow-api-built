install:
	pip install -r requirements.txt

run:
	uvicorn app.main:app --reload

test:
	pytest

lint:
	ruff check .

format:
	black .

docker-up:
	docker compose up --build

docker-down:
	docker compose down

seed:
	python scripts/seed_demo_data.py

clean-files:
	python scripts/clean_generated_files.py
