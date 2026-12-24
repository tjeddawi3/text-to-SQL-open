"""Embed each column of the schema and find the ones closest to a question."""
import json

import numpy as np

from . import config
from .database import get_columns
from .llm import client

# Qwen3-Embedding expects an instruction on the question, not on the documents.
# Change this if you use another embedding model.
QUERY_TEMPLATE = (
    "Instruct: Given a question about a database, retrieve the columns needed to answer it\n"
    "Query:{query}"
)


def embed(texts):
    response = client.embeddings.create(model=config.EMBED_MODEL, input=texts)
    vectors = np.array([item.embedding for item in response.data], dtype=float)
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


class VectorDB:
    def __init__(self, path=config.VECTOR_DB_PATH):
        self.path = path
        self.columns = get_columns()
        saved = json.loads(path.read_text()) if path.exists() else {}
        # Rebuild when the schema or the embedding model has changed.
        if saved.get("model") == config.EMBED_MODEL and saved.get("columns") == self.columns:
            self.embeddings = np.array(saved["embeddings"])
        else:
            self.build()

    def build(self):
        self.embeddings = embed(
            [f"Table: {c['table']}, Column: {c['column']}, Type: {c['type']}" for c in self.columns]
        )
        self.path.write_text(json.dumps({
            "model": config.EMBED_MODEL,
            "columns": self.columns,
            "embeddings": self.embeddings.tolist(),
        }))

    def search(self, query, k=5):
        scores = self.embeddings @ embed([QUERY_TEMPLATE.format(query=query)])[0]
        return [{**self.columns[i], "similarity": float(scores[i])} for i in np.argsort(-scores)[:k]]
