from __future__ import annotations

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel


class BisRetriever:
    def __init__(self, standards: list[dict], ngram_range=(1, 2)):
        self.standards = standards
        self.documents = [self._build_document_text(std) for std in standards]
        self.vectorizer = TfidfVectorizer(ngram_range=ngram_range, stop_words="english")
        self.document_matrix = self.vectorizer.fit_transform(self.documents)

    def _build_document_text(self, standard: dict) -> str:
        fields = [standard.get("code", ""), standard.get("title", ""), standard.get("description", ""), " ".join(standard.get("keywords", []))]
        return " ".join(fields)

    def retrieve(self, query: str, top_k: int = 5) -> list[dict]:
        if not query.strip():
            return []

        query_vector = self.vectorizer.transform([query])
        scores = linear_kernel(query_vector, self.document_matrix).flatten()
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
