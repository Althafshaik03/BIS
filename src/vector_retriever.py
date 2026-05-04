from __future__ import annotations

import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity


class EmbedRetriever:
    def __init__(self, standards: list[dict], model_name: str = "all-MiniLM-L6-v2"):
        self.standards = standards
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.documents = [self._build_document_text(std) for std in standards]
        self.document_embeddings = self.model.encode(self.documents, convert_to_numpy=True, show_progress_bar=False)

    def _build_document_text(self, standard: dict) -> str:
        fields = [standard.get("code", ""), standard.get("title", ""), standard.get("description", ""), " ".join(standard.get("keywords", []))]
        return " ".join(fields)

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:
        if not query.strip():
            return []

        query_embedding = self.model.encode([query], convert_to_numpy=True, show_progress_bar=False)
        scores = cosine_similarity(query_embedding, self.document_embeddings).flatten()
        ranking = np.argsort(scores)[::-1]

        hits: list[dict] = []
        for rank_position, document_index in enumerate(ranking[:top_k], start=1):
            hits.append(
                {
                    "rank": rank_position,
                    "code": self.standards[document_index]["code"],
                    "title": self.standards[document_index]["title"],
                    "description": self.standards[document_index]["description"],
                    "score": float(scores[document_index]),
                    "keywords": self.standards[document_index].get("keywords", []),
                }
            )

        return hits
