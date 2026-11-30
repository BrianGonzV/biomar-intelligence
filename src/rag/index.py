"""Construcción de un índice Chroma persistente desde chunks versionados."""

import argparse
import json
from pathlib import Path

from src.rag.embeddings import ChromaStore, SentenceTransformerEmbedder


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--chunks", default="data/corpus_chunks/chunks_500.jsonl")
    parser.add_argument(
        "--model", default="bge-m3", choices=["bge-m3", "multilingual-e5"]
    )
    parser.add_argument("--db", default="data/vectorstore/chroma")
    parser.add_argument("--batch-size", type=int, default=32)
    args = parser.parse_args()
    rows = [
        json.loads(line)
        for line in Path(args.chunks).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    embedder = SentenceTransformerEmbedder(args.model)
    store = ChromaStore(args.db)
    for start in range(0, len(rows), args.batch_size):
        batch = rows[start : start + args.batch_size]
        store.add(batch, embedder.encode([r["content"] for r in batch]))
    print(
        json.dumps(
            {
                "chunks_indexed": len(rows),
                "model": embedder.model_name,
                "database": args.db,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
