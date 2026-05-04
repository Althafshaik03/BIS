from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches

import build_demo_assets as demo_assets


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "demo" / "BIS_Standards_8_Slide_Presentation.pptx"

SELECTED_TITLES = {
    "BIS Standards Recommendation Engine",
    "Why This Matters",
    "Data Foundation",
    "Inference Entry Point",
    "Hybrid Retrieval",
    "Command-Line Demo",
    "Evaluation Screenshot",
    "Ready for Submission",
}


def main() -> None:
    demo_assets.DEMO_DIR.mkdir(exist_ok=True)
    demo_assets.FRAMES_DIR.mkdir(parents=True, exist_ok=True)
    media = demo_assets.create_media()

    selected = [slide for slide in demo_assets.SLIDES if slide["title"] in SELECTED_TITLES]
    if len(selected) != 8:
        raise RuntimeError(f"Expected 8 slides, found {len(selected)}")

    original_slides = demo_assets.SLIDES
    demo_assets.SLIDES = selected
    try:
        frames = [demo_assets.draw_image_slide(item, idx, media) for idx, item in enumerate(selected)]
    finally:
        demo_assets.SLIDES = original_slides

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    for frame in frames:
        slide = prs.slides.add_slide(blank)
        slide.shapes.add_picture(str(frame), 0, 0, width=prs.slide_width, height=prs.slide_height)

    prs.save(OUTPUT)
    demo_assets.cleanup_intermediate()
    print(f"Wrote {OUTPUT}")


if __name__ == "__main__":
    main()
