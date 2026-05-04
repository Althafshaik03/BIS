# BIS Standards Recommendation Engine

A Retrieval-Augmented Generation prototype for recommending relevant BIS standards to Indian Micro and Small Enterprises in the building materials domain.

## Essential Structure

```text
BIS/
|-- inference.py          # Main prediction CLI
|-- eval_script.py        # Evaluation CLI
|-- requirements.txt      # Python dependencies
|-- data/                 # Runtime datasets
|-- src/                  # Application code
|-- scripts/              # Dataset/import/debug utilities
|-- docs/                 # Project documentation
|-- materials/            # Original hackathon source files
|-- outputs/results.json  # Current kept prediction output
```

## Install

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run Inference

```powershell
python inference.py --input data/public_test_set.json --output outputs/results.json --top_k 5 --strategy hybrid --model_name all-MiniLM-L6-v2 --explain
```

## Evaluate

```powershell
python eval_script.py --output outputs/results.json --gold data/public_test_set.json --top_k 5
```

## Key Files

- `data/bis_standards_real.jsonl`: primary BIS standards catalog used by default.
- `data/public_test_set.json`: official public test set.
- `src/hybrid_retriever.py`: default hybrid retrieval implementation.
- `src/vector_retriever.py`: embedding-based retrieval.
- `src/retriever.py`: TF-IDF retrieval baseline.
- `src/llm.py`: explanation/rationale generation.
- `outputs/results.json`: the only retained prediction output after cleanup.

## Notes

- Old failed/experimental result files were removed from `outputs/`.
- Recreate `.venv/` locally when needed; it is intentionally not kept in the project.
- See `docs/PROJECT_DOCUMENTATION.md` for a fuller file-by-file guide.
