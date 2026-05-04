# Project Documentation

## Overview

This repository contains a BIS Standards Recommendation Engine for building-material product descriptions. It loads BIS standards from JSONL, retrieves likely matching standards for each query, writes JSON predictions, and evaluates those predictions against a gold test set.

## Clean Folder Structure

```text
BIS/
|-- inference.py
|-- eval_script.py
|-- requirements.txt
|-- README.md
|-- data/
|-- src/
|-- scripts/
|-- docs/
|-- materials/
|-- outputs/
```

## Folder Purpose

| Path | Purpose |
| --- | --- |
| `src/` | Core application code for loading data, retrieving standards, and generating rationales. |
| `data/` | Runtime datasets used by inference and evaluation. |
| `scripts/` | Utility scripts for importing hackathon files, extracting standards, enriching keywords, and debugging retrieval results. |
| `docs/` | Human-readable project notes, implementation details, quickstart instructions, and performance reports. |
| `materials/` | Original hackathon documents and source files kept for reference. |
| `outputs/` | Current retained prediction output. Older failed/experimental outputs are intentionally removed. |

## Root Files

| File | Purpose |
| --- | --- |
| `inference.py` | Main command-line entry point for generating predictions. |
| `eval_script.py` | Evaluation script for Hit Rate @3, MRR @5, and average latency. |
| `requirements.txt` | Python dependency list. |
| `README.md` | Short project overview and common commands. |

## Data Files

| File | Purpose |
| --- | --- |
| `data/bis_standards_real.jsonl` | Primary catalog extracted from the official PDF. |
| `data/bis_standards.jsonl` | Smaller curated catalog useful for quick experiments. |
| `data/public_test_set.json` | Official public evaluation set. |
| `data/public_test_queries.json` | Smaller development query set. |

## Source Modules

| File | Purpose |
| --- | --- |
| `src/dataset.py` | Loads JSON and JSONL data files. |
| `src/retriever.py` | TF-IDF retriever. |
| `src/vector_retriever.py` | SentenceTransformer embedding retriever. |
| `src/hybrid_retriever.py` | Combines embedding and TF-IDF scores with lightweight re-ranking. |
| `src/llm.py` | Builds concise explanations from retrieved standards. |

## Cleanup Performed

The repository was reorganized to keep the root focused on runnable project files. Generated and machine-local files were removed:

- `.venv/`
- `__pycache__/`
- `src/__pycache__/`
- `.vscode/`
- PowerShell analysis cache generated during cleanup

Files were reorganized rather than deleted when they might be useful:

- Root result JSON files moved to `outputs/`.
- Documentation files moved to `docs/`.
- Official hackathon source material moved to `materials/`.

Later output cleanup kept only `outputs/results.json`, using the best public-test prediction run, and removed failed or duplicate experiment files.

## Recreate Local Environment

Because `.venv/` was removed as generated local state, recreate it when needed:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Common Commands

Run inference:

```powershell
python inference.py --input data/public_test_set.json --output outputs/results.json --top_k 5 --strategy hybrid --model_name all-MiniLM-L6-v2 --explain
```

Evaluate predictions:

```powershell
python eval_script.py --output outputs/results.json --gold data/public_test_set.json --top_k 5
```

Import the official public test set again if needed:

```powershell
python scripts/import_hackathon_materials.py --source materials/official_hackathon
```

## File Placement Rules

- Put source changes in `src/`.
- Put reusable datasets in `data/`.
- Put generated prediction files in `outputs/`.
- Put notes and reports in `docs/`.
- Put original external documents in `materials/`.
- Avoid storing virtual environments, bytecode caches, or editor-local settings in the project.
