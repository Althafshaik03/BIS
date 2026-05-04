# Quick Start Guide

Run all commands from the project root.

## Install

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run Inference

Recommended hybrid retrieval:

```powershell
python inference.py --input data/public_test_set.json --output outputs/results.json --top_k 5 --strategy hybrid --model_name all-MiniLM-L6-v2 --explain
```

Embedding-only retrieval:

```powershell
python inference.py --input data/public_test_set.json --output outputs/data_results.json --top_k 5 --strategy embed --model_name all-MiniLM-L6-v2 --explain
```

Fast TF-IDF baseline:

```powershell
python inference.py --input data/public_test_set.json --output outputs/results.json --top_k 5 --strategy tfidf --explain
```

## Evaluate

```powershell
python eval_script.py --output outputs/results.json --gold data/public_test_set.json --top_k 5
```

## Useful Files

- `inference.py`: main inference entry point.
- `eval_script.py`: evaluation metrics script.
- `data/bis_standards_real.jsonl`: primary BIS standards catalog.
- `data/public_test_set.json`: official public test set.
- `outputs/`: generated prediction files.
- `docs/PROJECT_DOCUMENTATION.md`: full file and folder guide.
