run:
	uvicorn app.main:app --reload

seed:
	python -m scripts.seed_data

test:
	pytest -q
