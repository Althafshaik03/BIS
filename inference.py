import argparse
import json
import sys
import time
from pathlib import Path

from src.dataset import load_queries, load_standard_catalog
from src.llm import generate_rag_response
from src.retriever import BisRetriever
from src.vector_retriever import EmbedRetriever
from src.hybrid_retriever import HybridRetriever


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="BIS Standards Recommendation Engine inference entry point."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to the input JSON file containing query objects.",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="Path to the output JSON file that will contain retrieved standard codes and latency.",
    )
    parser.add_argument(
        "--standards",
        default="data/bis_standards_real.jsonl",
        help="Path to the BIS standard catalog JSONL file.",
    )
    parser.add_argument(
        "--top_k",
        type=int,
        default=5,
        help="Number of standard recommendations to return per query.",
    )
    parser.add_argument(
        "--strategy",
        choices=["tfidf", "embed", "hybrid"],
        default="hybrid",
        help="Retrieval strategy: TF-IDF, embedding-based semantic retrieval, or hybrid (combined).",
    )
    parser.add_argument(
        "--model_name",
        default="all-MiniLM-L6-v2",
        help="SentenceTransformer model name used for embedding retrieval.",
    )
    parser.add_argument(
        "--explain",
        action="store_true",
        help="Print a short rationale for each query to the console.",
    )
    return parser.parse_args()


def build_output(results: list[dict], output_path: str) -> None:
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(results, indent=2), encoding="utf-8")


def run_inference(args: argparse.Namespace) -> list[dict]:
    standards = load_standard_catalog(args.standards)
    
    if args.strategy == "hybrid":
        retriever = HybridRetriever(standards, model_name=args.model_name)
    elif args.strategy == "embed":
        retriever = EmbedRetriever(standards, model_name=args.model_name)
    else:
        retriever = BisRetriever(standards)

    queries = load_queries(args.input)

    output_results: list[dict] = []
    for item in queries:
        query_text = item.get("query", "")
        if not query_text:
            print(f"Skipping empty query for id={item.get('id')}", file=sys.stderr)
            continue

        start_time = time.perf_counter()
        hits = retriever.retrieve(query_text, top_k=args.top_k)
        elapsed = time.perf_counter() - start_time

        result = {
            "id": item.get("id"),
            "retrieved_standards": [hit["code"] for hit in hits],
            "latency_seconds": round(elapsed, 4),
        }
        output_results.append(result)

        if args.explain:
            explanation = generate_rag_response(query_text, hits)
            print(f"\n=== Explanation for id={item.get('id')} ===")
            print(explanation)

    return output_results


def main() -> int:
    args = parse_args()
    output_results = run_inference(args)
    build_output(output_results, args.output)
    print(f"Generated {len(output_results)} inference results to {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
