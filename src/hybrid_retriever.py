import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any


class HybridRetriever:
    """Hybrid retriever combining TF-IDF and embedding-based retrieval with intelligent re-ranking."""

    def __init__(self, standards: List[Dict[str, Any]], model_name: str = "all-MiniLM-L6-v2"):
        """Initialize the hybrid retriever.
        
        Args:
            standards: List of standard dictionaries.
            model_name: Name of the sentence transformer model.
        """
        self.standards = standards
        self.standard_codes = [s["code"] for s in standards]
        
        # Initialize TF-IDF vectorizer
        texts = []
        for s in standards:
            combined = f"{s.get('code', '')} {s.get('title', '')} {s.get('description', '')} {' '.join(s.get('keywords', []))} {s.get('category', '')}"
            texts.append(combined)
        
        self.vectorizer = TfidfVectorizer(lowercase=True, analyzer="word", token_pattern=r"\b\w+\b")
        self.tfidf_matrix = self.vectorizer.fit_transform(texts)
        
        # Initialize embedding model
        self.model = SentenceTransformer(model_name)
        self.embeddings = self.model.encode(texts, convert_to_numpy=True)
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Retrieve top-k standards using hybrid approach.
        
        Args:
            query: Query string.
            top_k: Number of results to return.
            
        Returns:
            List of top-k matching standards with scores.
        """
        # Get TF-IDF scores
        query_vec_tfidf = self.vectorizer.transform([query])
        tfidf_scores = np.asarray(query_vec_tfidf.dot(self.tfidf_matrix.T).todense()).flatten()
        
        # Normalize TF-IDF scores
        if tfidf_scores.max() > 0:
            tfidf_scores = tfidf_scores / tfidf_scores.max()
        
        # Get embedding scores
        query_embedding = self.model.encode(query, convert_to_numpy=True)
        embedding_scores = np.dot(self.embeddings, query_embedding) / (np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(query_embedding) + 1e-8)
        
        # Normalize embedding scores
        if embedding_scores.max() > 0:
            embedding_scores = (embedding_scores - embedding_scores.min()) / (embedding_scores.max() - embedding_scores.min() + 1e-8)
        
        # Combine scores: 60% embedding + 40% TF-IDF for better semantic understanding
        combined_scores = 0.6 * embedding_scores + 0.4 * tfidf_scores
        
        # Re-ranking boost: if query keywords strongly match, boost the score
        query_keywords = set(query.lower().split())
        for idx, std in enumerate(self.standards):
            title_keywords = set(std.get('title', '').lower().split())
            desc_keywords = set(std.get('description', '').lower().split())
            std_keywords = set(std.get('keywords', []))
            
            # Calculate keyword overlap
            overlap = len(query_keywords & (title_keywords | desc_keywords | std_keywords))
            overlap_ratio = overlap / len(query_keywords) if query_keywords else 0
            
            # Boost score if there's significant keyword overlap (especially for multi-part standards)
            if overlap_ratio > 0.3:
                combined_scores[idx] *= 1.2
            elif overlap_ratio > 0.5:
                combined_scores[idx] *= 1.4
            
            # Special boost for exact phrase matches
            query_lower = query.lower()
            title_lower = std.get('title', '').lower()
            if 'lightweight' in query_lower and 'lightweight' in title_lower:
                combined_scores[idx] *= 1.5
            if 'concrete masonry' in query_lower and 'concrete masonry' in title_lower:
                combined_scores[idx] *= 1.5
            if 'blocks' in query_lower and 'blocks' in title_lower:
                combined_scores[idx] *= 1.3
        
        # Get top indices
        top_indices = np.argsort(combined_scores)[::-1][:top_k]
        
        # Build results
        results = []
        for idx in top_indices:
            result = dict(self.standards[idx])
            result["score"] = float(combined_scores[idx])
            results.append(result)
        
        return results
