.PHONY: setup vision-setup test lint index-rag test-rag vision-template eval-ml eval-rag eval-rag-dense eval-rag-answers calibrate-rag-threshold eval-vision eval-all demo-offline

index-rag:
	uv run --locked --extra rag python -m src.rag.index

test-rag:
	uv run --locked --extra rag --group dev pytest tests/test_rag.py -q

setup:
	uv sync --locked --extra rag --extra corpus --extra vision --group dev

vision-setup:
	uv sync --locked --extra vision --group dev

test:
	uv run --locked --extra rag --extra vision --group dev pytest -q

lint:
	uv run --locked --group dev ruff check

vision-template:
	uv run --locked --group dev python -m src.vision.prepare --crear-plantilla

eval-ml:
	uv run --locked --group dev python -m src.ml.evidencia

eval-rag:
	uv run --locked --extra rag python -m src.rag.benchmark

eval-rag-dense:
	uv run --locked --extra rag python -m src.rag.benchmark --dense

eval-rag-answers:
	uv run --locked --extra rag python -m src.rag.answer_benchmark

calibrate-rag-threshold:
	uv run --locked --extra rag python -m src.rag.calibration

eval-vision:
	uv run --locked --extra vision python -m src.vision.prepare
	uv run --locked --extra vision python -m src.vision.evaluation

eval-all: eval-ml eval-rag eval-vision

demo-offline:
	uv run --locked --env-file .env.demo streamlit run app.py --server.address 127.0.0.1 --server.headless true
