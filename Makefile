.PHONY: help install dev test run docker clean


help:
	@echo "Gender Predictor API - Available Commands"
	@echo "=========================================="
	@echo "make install    - Install dependencies"
	@echo "make dev        - Run in development mode"
	@echo "make test       - Run tests"
	@echo "make validate   - Validate datasets"
	@echo "make run        - Run in production mode"
	@echo "make docker     - Build and run with Docker"
	@echo "make clean      - Clean temporary files"
	@echo "make lint       - Run linters"
	@echo "make format     - Format code"


install:
	pip install --upgrade pip
	pip install -r requirements.txt


dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000


test:
	pytest tests/ -v --cov=app --cov-report=term-missing


validate:
	python3 scripts/prepare_datasets.py


run:
	gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000


docker:
	docker build -t gender-predictor .
	docker run -d -p 8000:8000 --name gender-predictor gender-predictor


docker-compose:
	docker-compose up -d


docker-down:
	docker-compose down


clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name '*.pyc' -delete
	find . -type f -name '*.pyo' -delete
	find . -type d -name '*.egg-info' -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name '.pytest_cache' -exec rm -rf {} + 2>/dev/null || true
	find . -type d -name '.coverage' -exec rm -rf {} + 2>/dev/null || true
	rm -rf htmlcov/


lint:
	flake8 app/ --max-line-length=100 --ignore=E501,W503 || true
	pylint app/ --disable=C0111,C0103,R0913 || true


format:
	black app/ --line-length=100
	isort app/


venv:
	python3 -m venv venv
	@echo "Virtual environment created. Activate with: source venv/bin/activate"


setup: venv install validate
	@echo "Setup complete! Run 'make dev' to start the server."

