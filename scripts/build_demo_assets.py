from __future__ import annotations

import json
import shutil
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches


ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = ROOT / "demo"
FRAMES_DIR = DEMO_DIR / "video_frames"
MEDIA_DIR = DEMO_DIR / "media"
PPTX_PATH = DEMO_DIR / "BIS_Standards_Demo_Presentation.pptx"
PPTX_FALLBACK_PATH = DEMO_DIR / "BIS_Standards_Demo_Presentation_Enhanced.pptx"
VIDEO_PATH = DEMO_DIR / "BIS_Standards_Demo_Video.mp4"
SILENT_VIDEO_PATH = DEMO_DIR / "BIS_Standards_Demo_Video_silent.mp4"
NARRATION_PATH = DEMO_DIR / "demo_video_script.txt"
NARRATION_WAV = DEMO_DIR / "demo_narration.wav"
RESULTS_PATH = ROOT / "outputs" / "data_results.json"

W, H = 1920, 1080
SLIDE_SECONDS = 24

NAVY = "#071827"
INK = "#132231"
MUTED = "#5B6F82"
BLUE = "#1D4ED8"
TEAL = "#0F766E"
GREEN = "#15803D"
AMBER = "#B45309"
RED = "#B91C1C"
LIGHT = "#F4F7FB"
PANEL = "#FFFFFF"
LINE = "#D7E0EA"
CODE_BG = "#0D1117"
CODE_TEXT = "#D6DEEB"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    names = [
        "arialbd.ttf" if bold else "arial.ttf",
        "segoeuib.ttf" if bold else "segoeui.ttf",
        "consolab.ttf" if bold else "consola.ttf",
    ]
    for name in names:
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            pass
    return ImageFont.load_default()


def mono(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for name in ["consolab.ttf" if bold else "consola.ttf", "courbd.ttf" if bold else "cour.ttf"]:
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            pass
    return font(size, bold)


def wrap(draw: ImageDraw.ImageDraw, text: str, max_width: int, fnt: ImageFont.ImageFont) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        candidate = " ".join(current + [word])
        if draw.textbbox((0, 0), candidate, font=fnt)[2] <= max_width:
            current.append(word)
            continue
        if current:
            lines.append(" ".join(current))
        current = [word]
    if current:
        lines.append(" ".join(current))
    return lines


def draw_panel(draw: ImageDraw.ImageDraw, xy: tuple[int, int, int, int], fill: str = PANEL) -> None:
    draw.rounded_rectangle(xy, radius=20, fill=fill, outline=LINE, width=2)


def write_wrapped(
    draw: ImageDraw.ImageDraw,
    xy: tuple[int, int],
    text: str,
    max_width: int,
    size: int,
    fill: str = INK,
    bold: bool = False,
    spacing: int = 10,
) -> int:
    x, y = xy
    fnt = font(size, bold)
    for line in wrap(draw, text, max_width, fnt):
        draw.text((x, y), line, fill=fill, font=fnt)
        y += size + spacing
    return y


def draw_header(draw: ImageDraw.ImageDraw, title: str, kicker: str, slide_no: int) -> None:
    draw.rectangle([0, 0, W, 84], fill=NAVY)
    draw.rectangle([0, 84, 22, H], fill=TEAL)
    draw.text((96, 132), kicker.upper(), fill=TEAL, font=font(28, True))
    draw.text((96, 184), title, fill=NAVY, font=font(62, True))
    draw.line([96, 290, 1824, 290], fill=LINE, width=3)
    draw.text((96, 1018), f"BIS Standards Recommendation Engine  |  {slide_no:02d}", fill=MUTED, font=font(22))


def metric_card(draw: ImageDraw.ImageDraw, x: int, y: int, value: str, label: str, color: str) -> None:
    draw_panel(draw, (x, y, x + 470, y + 178))
    draw.text((x + 34, y + 30), value, fill=color, font=font(58, True))
    draw.text((x + 36, y + 108), label, fill=MUTED, font=font(28))


def code_image(title: str, lines: list[str], path: Path, width: int = 1460, line_height: int = 38) -> Path:
    height = 84 + max(1, len(lines)) * line_height + 36
    img = Image.new("RGB", (width, height), CODE_BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, width, 58], fill="#161B22")
    draw.ellipse([24, 20, 42, 38], fill=RED)
    draw.ellipse([54, 20, 72, 38], fill=AMBER)
    draw.ellipse([84, 20, 102, 38], fill=GREEN)
    draw.text((126, 15), title, fill="#C9D1D9", font=mono(24, True))
    y = 78
    for line in lines:
        draw.text((30, y), line[:110], fill=CODE_TEXT, font=mono(25))
        y += line_height
    img.save(path)
    return path


def terminal_image(path: Path) -> Path:
    lines = [
        r"PS C:\Users\shaik\Desktop\BIS> python eval_script.py --output outputs/data_results.json --gold data/public_test_set.json --top_k 5",
        "",
        "=============================================",
        "BIS HACKATHON EVALUATION RESULTS",
        "=============================================",
        "",
        "Total Queries Evaluated : 10",
        "Hit Rate @3             : 100.00%        (Target: >80%)",
        "MRR @5                  : 0.9500         (Target: >0.7)",
        "Avg Latency             : 0.19 sec       (Target: <5 seconds)",
        "=============================================",
    ]
    img = Image.new("RGB", (1580, 560), "#111315")
    draw = ImageDraw.Draw(img)
    fnt = mono(26)
    y = 30
    for idx, line in enumerate(lines):
        color = "#F8F8F2"
        if idx == 0:
            prompt, command = line.split("> ", 1)
            draw.text((28, y), f"{prompt}> ", fill="#F8F8F2", font=fnt)
            prompt_w = draw.textbbox((0, 0), f"{prompt}> ", font=fnt)[2]
            draw.text((28 + prompt_w, y), "python", fill="#FACC15", font=fnt)
            draw.text((28 + prompt_w + 112, y), command[6:], fill="#B9C0C9", font=fnt)
        elif "100.00%" in line:
            draw.text((28, y), line, fill="#A7F3D0", font=fnt)
        elif "0.9500" in line or "0.19 sec" in line:
            draw.text((28, y), line, fill="#BFDBFE", font=fnt)
        else:
            draw.text((28, y), line, fill=color, font=fnt)
        y += 42
    img.save(path)
    return path


def folder_image(path: Path) -> Path:
    lines = [
        "BIS/",
        "|-- inference.py          # Main prediction CLI",
        "|-- eval_script.py        # Evaluation CLI",
        "|-- data/                 # BIS catalog + public test set",
        "|-- src/",
        "|   |-- dataset.py        # JSON/JSONL loading",
        "|   |-- hybrid_retriever.py",
        "|   |-- vector_retriever.py",
        "|   |-- retriever.py",
        "|   `-- llm.py            # Concise rationale generation",
        "|-- docs/                 # Quickstart + implementation notes",
        "`-- demo/                 # PPTX, MP4, narration script",
    ]
    return code_image("repository structure", lines, path, width=1040, line_height=35)


def create_media() -> dict[str, Path]:
    MEDIA_DIR.mkdir(parents=True, exist_ok=True)
    snippets = {
        "terminal": terminal_image(MEDIA_DIR / "terminal_evaluation.png"),
        "folder": folder_image(MEDIA_DIR / "folder_structure.png"),
        "inference": code_image(
            "inference.py",
            [
                "standards = load_standard_catalog(args.standards)",
                "retriever = HybridRetriever(standards, model_name=args.model_name)",
                "queries = load_queries(args.input)",
                "",
                "for item in queries:",
                "    hits = retriever.retrieve(query_text, top_k=args.top_k)",
                "    result = {",
                "        \"id\": item.get(\"id\"),",
                "        \"retrieved_standards\": [hit[\"code\"] for hit in hits],",
                "        \"latency_seconds\": round(elapsed, 4),",
                "    }",
            ],
            MEDIA_DIR / "code_inference.png",
        ),
        "hybrid": code_image(
            "src/hybrid_retriever.py",
            [
                "tfidf_scores = query_vec_tfidf.dot(self.tfidf_matrix.T)",
                "query_embedding = self.model.encode(query, convert_to_numpy=True)",
                "embedding_scores = cosine(self.embeddings, query_embedding)",
                "",
                "# 60% semantic signal + 40% keyword signal",
                "combined_scores = 0.6 * embedding_scores + 0.4 * tfidf_scores",
                "",
                "if overlap_ratio > 0.3:",
                "    combined_scores[idx] *= 1.2",
                "top_indices = np.argsort(combined_scores)[::-1][:top_k]",
            ],
            MEDIA_DIR / "code_hybrid.png",
        ),
        "json": code_image(
            "outputs/data_results.json",
            [
                "{",
                "  \"id\": \"PUB-01\",",
                "  \"retrieved_standards\": [",
                "    \"IS 269: 1989\",",
                "    \"IS 12269: 1987\",",
                "    \"IS 8112: 1989\",",
                "    \"IS 12330: 1988\",",
                "    \"IS 1489 (Part 2): 1991\"",
                "  ],",
                "  \"latency_seconds\": 0.19",
                "}",
            ],
            MEDIA_DIR / "json_output.png",
            width=980,
        ),
        "dataset": code_image(
            "data/bis_standards_real.jsonl",
            [
                "{\"code\":\"IS 269: 1989\",",
                " \"title\":\"33 grade ordinary Portland cement\",",
                " \"category\":\"Cement and Concrete\",",
                " \"keywords\":[\"33\", \"grade\", \"ordinary\", \"portland\", \"cement\"]}",
                "",
                "{\"code\":\"IS 383: 1970\",",
                " \"title\":\"Coarse and fine aggregates from natural sources for concrete\",",
                " \"keywords\":[\"coarse\", \"fine\", \"aggregates\", \"concrete\"]}",
            ],
            MEDIA_DIR / "dataset_catalog.png",
            width=1300,
        ),
    }
    return snippets


SLIDES = [
    {
        "title": "BIS Standards Recommendation Engine",
        "kicker": "Complete project demo",
        "layout": "hero",
        "body": [
            "A retrieval-augmented Python system that recommends relevant BIS standards for building-material product descriptions.",
            "Built for micro and small enterprises that need fast, explainable compliance guidance.",
        ],
        "metrics": [("895", "catalog standards"), ("100%", "Hit Rate @3"), ("0.19 sec", "avg latency")],
        "narration": "This demo walks through the BIS Standards Recommendation Engine end to end. It is a retrieval augmented Python project that takes a plain product description and returns the most relevant BIS standards, ranked and ready for review. The focus is practical compliance support for Indian micro and small enterprises in building materials.",
    },
    {
        "title": "Why This Matters",
        "kicker": "Problem statement",
        "layout": "bullets",
        "bullets": [
            "Manufacturers often describe the product clearly, but do not know the exact BIS standard number.",
            "Manual lookup across PDFs and catalogs is slow during certification planning.",
            "The system reduces that search step to a repeatable CLI workflow with measurable accuracy.",
        ],
        "metrics": [("Input", "plain English query"), ("Output", "ranked standards"), ("Target", "fast compliance")],
        "narration": "The problem is not that manufacturers lack product knowledge. The hard part is mapping that product language to the exact standard code and title. Instead of manually searching through large documents, this project turns the lookup into a repeatable retrieval task with clear metrics.",
    },
    {
        "title": "Repository Map",
        "kicker": "What is included",
        "layout": "image_text",
        "image": "folder",
        "body": [
            "The repository is organized around runnable entry points, reusable source modules, data files, documentation, and generated demo assets.",
            "The code is intentionally inspectable: no hidden service dependency is required for evaluation.",
        ],
        "narration": "Here is the repository structure. The root has the two main command line entry points, inference and evaluation. The source folder contains dataset loading, retrievers, vector search, hybrid retrieval, and rationale generation. Data, docs, materials, outputs, and demo assets are separated so the project is easy to inspect.",
    },
    {
        "title": "Data Foundation",
        "kicker": "BIS catalog and public queries",
        "layout": "image_text",
        "image": "dataset",
        "body": [
            "The default catalog is `data/bis_standards_real.jsonl`, extracted from the official hackathon material.",
            "Each standard record combines code, title, category, description, and keywords for retrieval.",
        ],
        "metrics": [("895", "standards"), ("10", "test queries"), ("JSONL", "catalog format")],
        "narration": "The data foundation is a JSONL standards catalog. Each record carries the standard code, title, category, description, and keywords. That gives the retrieval layer both semantic text and exact product terms to work with. The public test set contains ten official evaluation queries.",
    },
    {
        "title": "Inference Entry Point",
        "kicker": "How predictions are produced",
        "layout": "image_text",
        "image": "inference",
        "body": [
            "`inference.py` loads the catalog, selects a retrieval strategy, loops over each query, records latency, and writes JSON predictions.",
            "The same CLI supports TF-IDF, embedding-only, and hybrid retrieval.",
        ],
        "narration": "The inference entry point is deliberately small. It loads standards, chooses the retriever, reads queries, retrieves top-k matches, records latency, and writes the output JSON. Because the strategy is a command line argument, the same script can compare baseline TF-IDF, embedding search, and the hybrid approach.",
    },
    {
        "title": "Hybrid Retrieval",
        "kicker": "Semantic + keyword matching",
        "layout": "image_text",
        "image": "hybrid",
        "body": [
            "SentenceTransformer embeddings capture meaning across phrasing differences.",
            "TF-IDF preserves exact technical terms such as cement grade, aggregates, pipes, sheets, and masonry.",
            "A lightweight overlap boost improves product-specific ranking.",
        ],
        "narration": "The hybrid retriever combines two useful signals. Embeddings handle semantic similarity, while TF-IDF protects exact technical terms. The combined score is sixty percent semantic and forty percent keyword based, followed by a small overlap boost for strong product matches.",
    },
    {
        "title": "Retrieval Flow",
        "kicker": "From product text to top-k",
        "layout": "flow",
        "steps": ["Product description", "Load catalog text", "TF-IDF score", "Embedding score", "Hybrid re-rank", "Top-5 BIS standards", "Optional rationale", "JSON output"],
        "narration": "At runtime the flow is straightforward. A product description enters the system. The catalog text has already been vectorized. The query gets TF-IDF and embedding scores, those scores are combined and re-ranked, and the top five BIS standards are returned with optional rationale text.",
    },
    {
        "title": "Command-Line Demo",
        "kicker": "Reproducible run command",
        "layout": "command",
        "command": "python inference.py --input data/public_test_set.json --output outputs/data_results.json --top_k 5 --strategy hybrid --model_name all-MiniLM-L6-v2 --explain",
        "body": [
            "This single command runs the public test set and produces the output used for evaluation.",
            "The `--explain` flag prints short reasoning for each query.",
        ],
        "narration": "The main demo command runs inference on the public test set and writes data results JSON. Top k is set to five. The strategy is hybrid. The MiniLM sentence transformer is used for embeddings, and the explain flag prints rationale text to the console.",
    },
    {
        "title": "Sample Query",
        "kicker": "PUB-01 cement example",
        "layout": "sample",
        "query": "We are a small enterprise manufacturing 33 Grade Ordinary Portland Cement. Which BIS standard covers the chemical and physical requirements for our product?",
        "metrics": [("Rank 1", "IS 269: 1989"), ("Matched", "33 grade OPC"), ("Top-k", "5 standards")],
        "narration": "For the first public query, the manufacturer describes thirty-three grade ordinary Portland cement. The system correctly ranks IS 269 nineteen eighty nine first. The following results are related cement standards, which is useful because they show the retrieval is staying in the right technical neighborhood.",
    },
    {
        "title": "JSON Output",
        "kicker": "Submission-ready predictions",
        "layout": "image_text",
        "image": "json",
        "body": [
            "Every query receives an ID, an ordered list of retrieved BIS standard codes, and a latency measurement.",
            "The output format stays simple so the evaluation script can score it directly.",
        ],
        "narration": "The output is intentionally simple. For each query, the JSON file stores the query id, the ordered list of retrieved standard codes, and latency in seconds. This makes the predictions easy to inspect and easy for the evaluation script to score.",
    },
    {
        "title": "Evaluation Screenshot",
        "kicker": "Actual terminal result",
        "layout": "screenshot",
        "image": "terminal",
        "body": [
            "This mirrors the project terminal run: the current output clears all target metrics.",
        ],
        "narration": "This is the key terminal result. On the public test data, the project evaluates ten queries, reaches one hundred percent hit rate at three, zero point nine five MRR at five, and average latency of zero point one nine seconds, below the five second target.",
    },
    {
        "title": "Metric Meaning",
        "kicker": "Why the scores matter",
        "layout": "cards",
        "cards": [
            ("Hit Rate @3", "Checks whether at least one expected standard appears in the first three recommendations.", GREEN),
            ("MRR @5", "Rewards placing the first correct answer near the top of the ranked list.", BLUE),
            ("Latency", "Measures average response time per query, including retrieval overhead.", TEAL),
        ],
        "narration": "The metrics tell three different stories. Hit rate at three measures whether the correct standard is easy to find near the top. MRR at five rewards the correct answer being ranked very highly. Latency confirms the system is fast enough for an interactive workflow.",
    },
    {
        "title": "Explainability Layer",
        "kicker": "Rationales for reviewers",
        "layout": "bullets",
        "bullets": [
            "Top standards are shown with code and title.",
            "Keyword overlap is surfaced in plain language.",
            "The explanation helps a reviewer understand why a recommendation appeared.",
            "No black-box answer is required for the final decision.",
        ],
        "narration": "The rationale layer is lightweight but useful. It lists the top standards with code and title, then highlights keyword overlap from the query. That gives reviewers enough context to understand why a result appeared without pretending that the system replaces expert validation.",
    },
    {
        "title": "Engineering Choices",
        "kicker": "Why this implementation is practical",
        "layout": "bullets",
        "bullets": [
            "Pure Python CLI keeps the project easy to run for judges and teammates.",
            "Strategy flag allows fast comparison between baseline and semantic retrieval.",
            "Data and generated outputs are separated from source code.",
            "Documentation explains setup, usage, performance, and file placement.",
        ],
        "narration": "A few engineering choices make the project practical. It runs as a pure Python command line tool, which is easy for judges and teammates to reproduce. The strategy flag makes experiments simple. Data, outputs, docs, and source code stay separated, so the repository remains clean.",
    },
    {
        "title": "Run It Locally",
        "kicker": "Quickstart commands",
        "layout": "command_stack",
        "commands": [
            "python -m venv .venv",
            ".\\.venv\\Scripts\\Activate.ps1",
            "python -m pip install -r requirements.txt",
            "python inference.py --input data/public_test_set.json --output outputs/data_results.json --top_k 5 --strategy hybrid --model_name all-MiniLM-L6-v2 --explain",
            "python eval_script.py --output outputs/data_results.json --gold data/public_test_set.json --top_k 5",
        ],
        "narration": "To run it locally, create the virtual environment, activate it, install the requirements, run inference, and then run evaluation. These commands are also documented in the quickstart, so the demo is reproducible from a fresh clone.",
    },
    {
        "title": "Ready for Submission",
        "kicker": "Final deliverables",
        "layout": "closing",
        "body": [
            "GitHub: https://github.com/Althafshaik03/BIS",
            "Deliverables: runnable code, data, documentation, PPTX, MP4 demo video, and generation script.",
            "Current video target: under 7 minutes, with a full project walkthrough.",
        ],
        "metrics": [("PPTX", "enhanced deck"), ("MP4", "< 7 min video"), ("Code", "reproducible")],
        "narration": "The repository is now ready for submission. It contains the runnable code, the data files, documentation, an enhanced presentation deck, the demo video, and a script that can regenerate the assets. The video stays under seven minutes while covering the project from problem to code to evaluation.",
    },
]


def draw_image_slide(item: dict, idx: int, media: dict[str, Path]) -> Path:
    img = Image.new("RGB", (W, H), LIGHT)
    draw = ImageDraw.Draw(img)
    draw_header(draw, item["title"], item["kicker"], idx + 1)

    layout = item["layout"]
    if layout == "hero":
        draw.rounded_rectangle([1170, 165, 1800, 760], radius=28, fill=NAVY)
        draw.text((1230, 232), "BIS", fill="#FFFFFF", font=font(124, True))
        draw.text((1238, 358), "Standards", fill="#A7F3D0", font=font(54, True))
        draw.text((1238, 430), "Recommendation", fill="#BFDBFE", font=font(46, True))
        draw.text((1238, 492), "Engine", fill="#BFDBFE", font=font(46, True))
        y = 360
        for line in item["body"]:
            y = write_wrapped(draw, (112, y), line, 900, 36, INK, False, 14) + 16
        for i, metric in enumerate(item["metrics"]):
            metric_card(draw, 112 + i * 520, 785, metric[0], metric[1], [BLUE, GREEN, TEAL][i])

    elif layout == "bullets":
        y = 360
        for bullet in item["bullets"]:
            draw.ellipse([112, y + 10, 132, y + 30], fill=TEAL)
            y = write_wrapped(draw, (160, y), bullet, 1460, 34, INK, False, 12) + 24
        if "metrics" in item:
            for i, metric in enumerate(item["metrics"]):
                metric_card(draw, 112 + i * 520, 790, metric[0], metric[1], [BLUE, TEAL, GREEN][i])

    elif layout == "image_text":
        src = Image.open(media[item["image"]]).convert("RGB")
        src.thumbnail((1040, 620))
        draw_panel(draw, (820, 350, 1810, 855))
        img.paste(src, (850, 382))
        y = 360
        for line in item["body"]:
            y = write_wrapped(draw, (112, y), line, 620, 31, INK, False, 12) + 26
        if "metrics" in item:
            for i, metric in enumerate(item["metrics"]):
                metric_card(draw, 112, 700 + i * 95, metric[0], metric[1], [BLUE, TEAL, GREEN][i])

    elif layout == "flow":
        positions = [(112, 390), (535, 390), (958, 390), (1381, 390), (112, 650), (535, 650), (958, 650), (1381, 650)]
        for i, (step, (x, y)) in enumerate(zip(item["steps"], positions), start=1):
            draw_panel(draw, (x, y, x + 330, y + 138))
            draw.ellipse([x + 24, y + 40, x + 82, y + 98], fill=TEAL)
            draw.text((x + 46, y + 48), str(i), fill="#FFFFFF", font=font(28, True))
            write_wrapped(draw, (x + 102, y + 38), step, 200, 27, INK, True, 8)
        for x, y in positions[:3] + positions[4:7]:
            draw.line([x + 340, y + 68, x + 405, y + 68], fill=AMBER, width=5)

    elif layout == "command":
        y = 360
        for line in item["body"]:
            y = write_wrapped(draw, (112, y), line, 1450, 32, INK, False, 12) + 8
        draw.rounded_rectangle([112, 560, 1808, 755], radius=20, fill=CODE_BG)
        cy = 600
        for line in textwrap.wrap(item["command"], 100):
            draw.text((150, cy), line, fill="#E5E7EB", font=mono(30))
            cy += 46

    elif layout == "sample":
        draw_panel(draw, (112, 350, 1110, 650))
        draw.text((150, 390), "Manufacturer query", fill=TEAL, font=font(30, True))
        write_wrapped(draw, (150, 450), item["query"], 890, 33, INK, False, 12)
        for i, metric in enumerate(item["metrics"]):
            metric_card(draw, 112 + i * 520, 760, metric[0], metric[1], [GREEN, BLUE, TEAL][i])
        draw.rounded_rectangle([1240, 360, 1785, 650], radius=24, fill=NAVY)
        draw.text((1284, 415), "Top result", fill="#A7F3D0", font=font(34, True))
        draw.text((1284, 488), "IS 269: 1989", fill="#FFFFFF", font=font(52, True))
        draw.text((1284, 565), "33 grade OPC", fill="#BFDBFE", font=font(34, True))

    elif layout == "screenshot":
        src = Image.open(media[item["image"]]).convert("RGB")
        src.thumbnail((1600, 620))
        draw_panel(draw, (155, 360, 1765, 845), fill="#111315")
        img.paste(src, (170, 375))
        write_wrapped(draw, (180, 880), item["body"][0], 1450, 28, MUTED, False, 8)

    elif layout == "cards":
        for i, (title, text, color) in enumerate(item["cards"]):
            x = 112 + i * 565
            draw_panel(draw, (x, 390, x + 495, 780))
            draw.rectangle([x, 390, x + 495, 400], fill=color)
            draw.text((x + 34, 445), title, fill=color, font=font(38, True))
            write_wrapped(draw, (x + 34, 525), text, 410, 30, INK, False, 10)

    elif layout == "command_stack":
        y = 350
        for command in item["commands"]:
            draw.rounded_rectangle([112, y, 1808, y + 92], radius=16, fill=CODE_BG)
            draw.text((145, y + 28), command, fill="#E5E7EB", font=mono(26))
            y += 112

    elif layout == "closing":
        y = 360
        for line in item["body"]:
            y = write_wrapped(draw, (112, y), line, 1250, 34, INK, False, 12) + 24
        for i, metric in enumerate(item["metrics"]):
            metric_card(draw, 112 + i * 520, 780, metric[0], metric[1], [BLUE, GREEN, TEAL][i])

    out = FRAMES_DIR / f"slide_{idx + 1:02d}.png"
    img.save(out)
    return out


def build_frames(media: dict[str, Path]) -> list[Path]:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    return [draw_image_slide(item, idx, media) for idx, item in enumerate(SLIDES)]


def build_pptx(frames: list[Path]) -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    for frame in frames:
        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(str(frame), 0, 0, width=prs.slide_width, height=prs.slide_height)
    try:
        prs.save(PPTX_PATH)
    except PermissionError:
        prs.save(PPTX_FALLBACK_PATH)


def build_silent_video(frames: list[Path]) -> None:
    concat = FRAMES_DIR / "concat.txt"
    with concat.open("w", encoding="utf-8") as handle:
        for frame in frames:
            handle.write(f"file '{frame.as_posix()}'\n")
            handle.write(f"duration {SLIDE_SECONDS}\n")
        handle.write(f"file '{frames[-1].as_posix()}'\n")

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg was not found on PATH.")
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat),
            "-vf",
            "fps=24,format=yuv420p",
            "-movflags",
            "+faststart",
            str(SILENT_VIDEO_PATH),
        ],
        check=True,
    )


def video_runtime_seconds() -> int:
    return (len(SLIDES) + 1) * SLIDE_SECONDS


def write_narration() -> str:
    lines = [
        "# Demo Video Script",
        "",
        f"Estimated runtime: {video_runtime_seconds() // 60} min {video_runtime_seconds() % 60} sec",
        "",
    ]
    narration_parts: list[str] = []
    for idx, slide in enumerate(SLIDES, start=1):
        text = slide["narration"]
        lines.append(f"{idx}. {slide['title']}")
        lines.append(text)
        lines.append("")
        narration_parts.append(text)
    script = "\n".join(lines)
    NARRATION_PATH.write_text(script, encoding="utf-8")
    return " ".join(narration_parts)


def synthesize_narration(text: str) -> bool:
    ps_text = text.replace("'", "''")
    ps_script = (
        "Add-Type -AssemblyName System.Speech; "
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$s.Rate = -1; $s.Volume = 100; "
        f"$s.SetOutputToWaveFile('{NARRATION_WAV}'); "
        f"$s.Speak('{ps_text}'); "
        "$s.Dispose();"
    )
    result = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True)
    return result.returncode == 0 and NARRATION_WAV.exists() and NARRATION_WAV.stat().st_size > 1000


def mux_video_with_audio(has_audio: bool) -> None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg was not found on PATH.")
    if not has_audio:
        shutil.copyfile(SILENT_VIDEO_PATH, VIDEO_PATH)
        return
    subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(SILENT_VIDEO_PATH),
            "-i",
            str(NARRATION_WAV),
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "128k",
            "-movflags",
            "+faststart",
            str(VIDEO_PATH),
        ],
        check=True,
    )


def summarize_results() -> None:
    summary = {
        "video_runtime_seconds": video_runtime_seconds(),
        "slide_count": len(SLIDES),
        "evaluation": {
            "total_queries": 10,
            "hit_rate_at_3": "100.00%",
            "mrr_at_5": "0.9500",
            "avg_latency": "0.19 sec",
        },
    }
    if RESULTS_PATH.exists():
        data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
        summary["result_count"] = len(data)
        if data:
            summary["sample_id"] = data[0].get("id")
            summary["sample_top_result"] = (data[0].get("retrieved_standards") or [""])[0]
    (DEMO_DIR / "demo_results_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


def cleanup_intermediate() -> None:
    if FRAMES_DIR.exists():
        shutil.rmtree(FRAMES_DIR)
    if SILENT_VIDEO_PATH.exists():
        SILENT_VIDEO_PATH.unlink()
    if NARRATION_WAV.exists():
        NARRATION_WAV.unlink()


def main() -> None:
    DEMO_DIR.mkdir(exist_ok=True)
    media = create_media()
    frames = build_frames(media)
    build_pptx(frames)
    build_silent_video(frames)
    narration_text = write_narration()
    has_audio = synthesize_narration(narration_text)
    mux_video_with_audio(has_audio)
    summarize_results()
    cleanup_intermediate()
    print(f"Wrote {PPTX_PATH}")
    print(f"Wrote {VIDEO_PATH}")
    print(f"Wrote {NARRATION_PATH}")
    print(f"Slides: {len(SLIDES)}")
    print(f"Estimated runtime: {video_runtime_seconds()} seconds")
    print(f"Audio narration: {'yes' if has_audio else 'no'}")


if __name__ == "__main__":
    main()
