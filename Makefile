.PHONY: index-rag test-rag

index-rag:
	uv run python -m src.rag.index

test-rag:
	uv run pytest tests/test_rag.py -q
