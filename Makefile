UV ?= uv

.PHONY: setup test eval-all eval-ml eval-vision eval-rag-bm25 index-rag test-rag eval-rag

setup:
	$(UV) sync --locked --all-extras

test:
	$(UV) run pytest -q

eval-all: eval-ml eval-vision eval-rag-bm25

eval-ml:
	$(UV) run python -m src.ml.evidencia

eval-vision:
	$(UV) run python -m src.vision.evaluation

eval-rag-bm25:
	$(UV) run python -m src.rag.benchmark --bm25-only --output eval/rag_retrieval_offline.json

index-rag:
	$(UV) run python -m src.rag.index

test-rag:
	$(UV) run pytest tests/test_rag.py -q

eval-rag:
	$(UV) run python -m src.rag.benchmark
