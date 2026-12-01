import sys

from src.rag import benchmark


def test_cli_bm25_only_skips_dense_embedding_models(monkeypatch):
    observed = {}

    def fake_benchmark(*args, **kwargs):
        observed.update(kwargs)
        return {"bm25": {}}

    monkeypatch.setattr(benchmark, "ejecutar_benchmark", fake_benchmark)
    monkeypatch.setattr(sys, "argv", ["benchmark", "--bm25-only"])

    benchmark.main()

    assert observed["models"] == ()
