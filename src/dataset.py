import json
from pathlib import Path
from typing import Any, Dict, List


def load_standard_catalog(path: str) -> List[Dict[str, Any]]:
    catalog_path = Path(path)
    if not catalog_path.exists():
        raise FileNotFoundError(f"Standard catalog not found: {path}")

    standards: List[Dict[str, Any]] = []
    for line in catalog_path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        standards.append(json.loads(line))

    if not standards:
        raise ValueError(f"No standards loaded from: {path}")

    return standards


def load_queries(path: str) -> List[Dict[str, Any]]:
    query_path = Path(path)
    if not query_path.exists():
        raise FileNotFoundError(f"Query file not found: {path}")

    return json.loads(query_path.read_text(encoding="utf-8"))
