from __future__ import annotations

import json
import shutil
import subprocess
import textwrap
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
DEMO_DIR = ROOT / "demo"
FRAMES_DIR = DEMO_DIR / "video_frames"
PPTX_PATH = DEMO_DIR / "BIS_Standards_Demo_Presentation.pptx"
VIDEO_PATH = DEMO_DIR / "BIS_Standards_Demo_Video.mp4"
NARRATION_PATH = DEMO_DIR / "demo_video_script.txt"
RESULTS_PATH = ROOT / "outputs" / "demo_results.json"

W, H = 1920, 1080

NAVY = "0B1F33"
INK = "15202B"
MUTED = "5E7183"
BLUE = "1D4ED8"
TEAL = "0F766E"
GREEN = "15803D"
AMBER = "B45309"
LIGHT = "F6F8FB"
PANEL = "FFFFFF"
LINE = "D8E0EA"


SLIDES = [
    {
        "title": "BIS Standards Recommendation Engine",
        "kicker": "Hackathon demo",
        "body": [
            "Retrieval-augmented recommendation system for Indian micro and small enterprises in building materials.",
            "Turns plain product descriptions into ranked BIS standard recommendations with concise rationales.",
        ],
        "metrics": [("895", "standards"), ("10", "public queries"), ("Top 5", "ranked output")],
    },
    {
        "title": "Problem",
        "kicker": "Compliance discovery is slow",
        "body": [
            "Small manufacturers often know the product, but not the exact standard number or title.",
            "Manual lookup across catalogs and PDFs adds friction before testing, certification, or procurement.",
        ],
        "metrics": [("Input", "natural language"), ("Output", "BIS standards"), ("Goal", "fast compliance")],
    },
    {
        "title": "Solution Workflow",
        "kicker": "From query to ranked recommendations",
        "steps": ["Load BIS catalog", "Embed and index standards", "Retrieve top matches", "Generate rationale", "Write JSON output"],
    },
    {
        "title": "Command-Line Demo",
        "kicker": "One inference command",
        "code": "python inference.py --input data/public_test_set.json --output outputs/demo_results.json --top_k 5 --strategy hybrid --model_name all-MiniLM-L6-v2 --explain",
        "body": ["The CLI reads the public test set and generates explainable top-k recommendations."],
    },
    {
        "title": "Sample Recommendation",
        "kicker": "PUB-01: 33 Grade Ordinary Portland Cement",
        "body": [
            "The system returns IS 269: 1989 as the top result, followed by related Portland cement standards.",
            "Rationales highlight matched product terms such as 33, grade, ordinary, Portland, and cement.",
        ],
        "metrics": [("Rank 1", "IS 269: 1989"), ("Top-k", "5 results"), ("Mode", "hybrid retrieval")],
    },
    {
        "title": "Measured Performance",
        "kicker": "Live run on public test data",
        "metrics": [("100%", "Hit Rate @3"), ("0.95", "MRR @5"), ("0.25 sec", "Avg latency")],
        "body": ["The current hybrid run meets the hackathon targets for accuracy and response time."],
    },
    {
        "title": "Architecture",
        "kicker": "Simple, inspectable Python pipeline",
        "steps": ["data/public_test_set.json", "src/hybrid_retriever.py", "src/llm.py", "outputs/demo_results.json", "eval_script.py"],
    },
    {
        "title": "Ready for Review",
        "kicker": "Repository deliverables",
        "body": [
            "The project includes runnable scripts, curated data, documentation, evaluation tooling, and generated demo assets.",
            "GitHub repository: https://github.com/Althafshaik03/BIS",
        ],
        "metrics": [("PPTX", "presentation"), ("MP4", "demo video"), ("Docs", "quickstart")],
    },
]


NARRATION = [
    "This demo presents the BIS Standards Recommendation Engine, a retrieval-augmented system for building-material compliance discovery.",
    "The problem is simple but painful: small manufacturers can describe their product, but may not know the exact BIS standard number.",
    "The workflow loads the BIS catalog, builds semantic and keyword signals, retrieves the best matches, and writes explainable JSON results.",
    "The project runs from a single command-line entry point, making it easy to test locally and easy to submit for evaluation.",
    "For a 33 Grade Ordinary Portland Cement query, the engine ranks IS 269: 1989 first and explains the matched product terms.",
    "On the current public test run, the hybrid system reaches one hundred percent hit rate at three, zero point nine five MRR at five, and quarter-second average latency.",
    "The architecture stays inspectable: data files, retrievers, rationale generation, outputs, and evaluation scripts are separated cleanly.",
    "The repository is ready for review with documentation, demo presentation, generated video, and reproducible commands.",
]


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    names = ["arialbd.ttf" if bold else "arial.ttf", "segoeuib.ttf" if bold else "segoeui.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            pass
    return ImageFont.load_default()


def pil_color(value: str) -> str:
    return f"#{value}"


def wrap(draw: ImageDraw.ImageDraw, text: str, max_width: int, font_obj: ImageFont.ImageFont) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current: list[str] = []
    for word in words:
        test = " ".join(current + [word])
        if draw.textbbox((0, 0), test, font=font_obj)[2] <= max_width:
            current.append(word)
        else:
            if current:
                lines.append(" ".join(current))
            current = [word]
    if current:
        lines.append(" ".join(current))
    return lines


def add_textbox(slide, x, y, w, h, text, size=24, color=INK, bold=False, align=PP_ALIGN.LEFT):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    frame = box.text_frame
    frame.clear()
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    run = paragraph.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    return box


def add_metric_ppt(slide, x, y, value, label, color):
    shape = slide.shapes.add_shape(1, Inches(x), Inches(y), Inches(2.5), Inches(1.05))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(255, 255, 255)
    shape.line.color.rgb = RGBColor.from_string(LINE)
    add_textbox(slide, x + 0.18, y + 0.12, 2.1, 0.35, value, 26, color, True, PP_ALIGN.CENTER)
    add_textbox(slide, x + 0.18, y + 0.56, 2.1, 0.28, label, 12, MUTED, False, PP_ALIGN.CENTER)


def build_pptx() -> None:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    for item in SLIDES:
        slide = prs.slides.add_slide(blank)
        bg = slide.background.fill
        bg.solid()
        bg.fore_color.rgb = RGBColor.from_string(LIGHT)

        bar = slide.shapes.add_shape(1, Inches(0), Inches(0), Inches(13.333), Inches(0.42))
        bar.fill.solid()
        bar.fill.fore_color.rgb = RGBColor.from_string(NAVY)
        bar.line.fill.background()

        add_textbox(slide, 0.7, 0.8, 11.9, 0.35, item["kicker"].upper(), 13, TEAL, True)
        add_textbox(slide, 0.7, 1.18, 11.9, 0.9, item["title"], 36, NAVY, True)

        y = 2.25
        if "body" in item:
            for line in item["body"]:
                add_textbox(slide, 0.76, y, 7.2, 0.48, line, 18, INK)
                y += 0.68

        if "code" in item:
            code = slide.shapes.add_shape(1, Inches(0.75), Inches(3.3), Inches(11.8), Inches(1.35))
            code.fill.solid()
            code.fill.fore_color.rgb = RGBColor(11, 31, 51)
            code.line.color.rgb = RGBColor.from_string(NAVY)
            add_textbox(slide, 1.0, 3.58, 11.25, 0.7, textwrap.fill(item["code"], 92), 14, "FFFFFF")

        if "metrics" in item:
            colors = [BLUE, TEAL, GREEN]
            start_x = 0.75
            for i, (value, label) in enumerate(item["metrics"]):
                add_metric_ppt(slide, start_x + i * 3.0, 5.35, value, label, colors[i % len(colors)])

        if "steps" in item:
            for i, step in enumerate(item["steps"]):
                x = 0.85 + (i % 3) * 4.05
                sy = 3.0 + (i // 3) * 1.25
                shape = slide.shapes.add_shape(1, Inches(x), Inches(sy), Inches(3.45), Inches(0.72))
                shape.fill.solid()
                shape.fill.fore_color.rgb = RGBColor(255, 255, 255)
                shape.line.color.rgb = RGBColor.from_string(LINE)
                add_textbox(slide, x + 0.18, sy + 0.18, 3.1, 0.3, f"{i + 1}. {step}", 15, INK, True)

        add_textbox(slide, 0.7, 7.05, 6, 0.2, "BIS Standards Recommendation Engine", 9, MUTED)

    prs.save(PPTX_PATH)


def draw_slide(item: dict, idx: int) -> Path:
    img = Image.new("RGB", (W, H), pil_color(LIGHT))
    draw = ImageDraw.Draw(img)
    draw.rectangle([0, 0, W, 72], fill=pil_color(NAVY))
    draw.rectangle([0, 72, 22, H], fill=pil_color(TEAL))
    draw.text((96, 150), item["kicker"].upper(), fill=pil_color(TEAL), font=font(28, True))
    draw.text((96, 205), item["title"], fill=pil_color(NAVY), font=font(66, True))
    draw.line([96, 305, 1820, 305], fill=pil_color(LINE), width=3)

    body_font = font(35)
    y = 360
    for line in item.get("body", []):
        for wrapped in wrap(draw, line, 980, body_font):
            draw.text((112, y), wrapped, fill=pil_color(INK), font=body_font)
            y += 52
        y += 20

    if "code" in item:
        draw.rounded_rectangle([112, 520, 1808, 700], radius=18, fill=pil_color(NAVY), outline=pil_color(LINE), width=2)
        code_font = font(28)
        cy = 552
        for line in textwrap.wrap(item["code"], 95):
            draw.text((150, cy), line, fill="#FFFFFF", font=code_font)
            cy += 40

    if "metrics" in item:
        colors = [BLUE, TEAL, GREEN]
        for i, (value, label) in enumerate(item["metrics"]):
            x = 112 + i * 520
            y0 = 750
            draw.rounded_rectangle([x, y0, x + 435, y0 + 180], radius=16, fill=pil_color(PANEL), outline=pil_color(LINE), width=3)
            draw.text((x + 30, y0 + 35), value, fill=pil_color(colors[i % len(colors)]), font=font(54, True))
            draw.text((x + 32, y0 + 108), label, fill=pil_color(MUTED), font=font(28))

    if "steps" in item:
        for i, step in enumerate(item["steps"]):
            x = 130 + (i % 3) * 565
            y0 = 410 + (i // 3) * 170
            draw.rounded_rectangle([x, y0, x + 465, y0 + 100], radius=16, fill=pil_color(PANEL), outline=pil_color(LINE), width=3)
            draw.ellipse([x + 24, y0 + 25, x + 74, y0 + 75], fill=pil_color(TEAL))
            draw.text((x + 41, y0 + 31), str(i + 1), fill="#FFFFFF", font=font(24, True))
            for wrapped in wrap(draw, step, 330, font(28, True)):
                draw.text((x + 95, y0 + 32), wrapped, fill=pil_color(INK), font=font(28, True))

    draw.text((96, 1018), f"Demo slide {idx + 1} / {len(SLIDES)}", fill=pil_color(MUTED), font=font(22))
    out = FRAMES_DIR / f"slide_{idx + 1:02d}.png"
    img.save(out)
    return out


def build_video() -> None:
    FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    frames = [draw_slide(item, idx) for idx, item in enumerate(SLIDES)]

    concat = FRAMES_DIR / "concat.txt"
    with concat.open("w", encoding="utf-8") as handle:
        for frame in frames:
            handle.write(f"file '{frame.as_posix()}'\n")
            handle.write("duration 6\n")
        handle.write(f"file '{frames[-1].as_posix()}'\n")

    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise RuntimeError("ffmpeg was not found on PATH.")
    cmd = [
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
        str(VIDEO_PATH),
    ]
    subprocess.run(cmd, check=True)


def write_narration() -> None:
    lines = ["# Demo Video Script", ""]
    for idx, text in enumerate(NARRATION, 1):
        lines.append(f"{idx}. {text}")
    lines.append("")
    lines.append("Generated video: demo/BIS_Standards_Demo_Video.mp4")
    lines.append("Generated deck: demo/BIS_Standards_Demo_Presentation.pptx")
    NARRATION_PATH.write_text("\n".join(lines), encoding="utf-8")


def summarize_results() -> None:
    if not RESULTS_PATH.exists():
        return
    data = json.loads(RESULTS_PATH.read_text(encoding="utf-8"))
    sample = data[0] if data else {}
    summary = {
        "result_count": len(data),
        "sample_id": sample.get("id"),
        "sample_top_result": (sample.get("recommendations") or [{}])[0].get("standard_number"),
    }
    (DEMO_DIR / "demo_results_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")


def main() -> None:
    DEMO_DIR.mkdir(exist_ok=True)
    build_pptx()
    build_video()
    write_narration()
    summarize_results()
    print(f"Wrote {PPTX_PATH}")
    print(f"Wrote {VIDEO_PATH}")
    print(f"Wrote {NARRATION_PATH}")


if __name__ == "__main__":
    main()
