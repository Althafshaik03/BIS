import argparse
import json
from statistics import mean
from typing import Any, Dict, List


def load_json(path: str) -> Any:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def hit_rate_at_k(predictions: List[List[str]], references: List[List[str]], k: int = 3) -> float:
    hits = 0
    for pred, gold in zip(predictions, references):
        top_k = pred[:k]
        if any(code in gold for code in top_k):
            hits += 1
    return hits / len(predictions) if predictions else 0.0


def mrr_at_k(predictions: List[List[str]], references: List[List[str]], k: int = 5) -> float:
    reciprocal_ranks = []
    for pred, gold in zip(predictions, references):
        rr = 0.0
        for rank, code in enumerate(pred[:k], start=1):
            if code in gold:
                rr = 1.0 / rank
                break
        reciprocal_ranks.append(rr)
    return mean(reciprocal_ranks) if reciprocal_ranks else 0.0


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Evaluate BIS standards recommendations.")
    parser.add_argument("--output", required=True, help="Path to the model output JSON file.")
    parser.add_argument("--gold", required=True, help="Path to the gold standard JSON file.")
    parser.add_argument("--top_k", type=int, default=5, help="Top-K cutoff for MRR computation.")
    return parser.parse_args()


def build_ground_truth_map(gold_records: List[Dict[str, Any]]) -> Dict[str, List[str]]:
    mapping = {}
    for item in gold_records:
        mapping[item["id"]] = item.get("expected_standards", [])
    return mapping


def main() -> int:
    args = parse_args()
    output_data = load_json(args.output)
    gold_data = load_json(args.gold)

    ground_truth = build_ground_truth_map(gold_data)
    predictions = []
    references = []
    latencies = []

    for item in output_data:
        query_id = item.get("id")
        predictions.append(item.get("retrieved_standards", []))
        references.append(ground_truth.get(query_id, []))
        latencies.append(item.get("latency_seconds", 0.0))

    hit_rate = hit_rate_at_k(predictions, references, k=3)
    mrr = mrr_at_k(predictions, references, k=args.top_k)
    avg_latency = mean(latencies) if latencies else 0.0

    print("=" * 45)
    print("BIS HACKATHON EVALUATION RESULTS")
    print("=" * 45)
    print()
    print(f"Total Queries Evaluated : {len(output_data)}")
    print(f"Hit Rate @3             : {hit_rate * 100:.2f}%        (Target: >80%)")
    print(f"MRR @5                  : {mrr:.4f}         (Target: >0.7)")
    print(f"Avg Latency             : {avg_latency:.2f} sec       (Target: <5 seconds)")
    print("=" * 45)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
