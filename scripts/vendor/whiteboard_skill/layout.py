"""Internal layout plans for ordered, multi-object whiteboard scenes."""

from __future__ import annotations

import json
import math
import statistics
from pathlib import Path

from PIL import Image, ImageDraw
from pydantic import BaseModel, Field, field_validator

from .preprocess import Stroke, order_strokes

NormalizedBBox = tuple[float, float, float, float]


class LayoutRegion(BaseModel):
    """One drawable object or small scene inside a flattened illustration."""

    id: str
    label: str
    bbox: NormalizedBBox
    hold_seconds: float = Field(default=0.15, ge=0.0, le=10.0)

    @field_validator("bbox")
    @classmethod
    def validate_bbox(cls, value: NormalizedBBox) -> NormalizedBBox:
        x0, y0, x1, y1 = value
        if not all(0.0 <= coordinate <= 1.0 for coordinate in value):
            raise ValueError("bbox coordinates must be normalized between 0 and 1")
        if x0 >= x1 or y0 >= y1:
            raise ValueError("bbox must satisfy x0 < x1 and y0 < y1")
        return value


class LayoutPlan(BaseModel):
    """Codex-generated internal plan; users should not author this directly."""

    source: str
    width: int = Field(gt=1)
    height: int = Field(gt=1)
    background: str = "#f5f0e3"
    regions: list[LayoutRegion] = Field(min_length=1)
    page_hold_seconds: float = Field(default=0.8, ge=0.0, le=30.0)


def parse_region_spec(spec: str, index: int) -> LayoutRegion:
    """Parse ``label:x0,y0,x1,y1`` from a Codex-generated CLI argument."""

    try:
        label, coordinates = spec.split(":", 1)
        bbox = tuple(float(item.strip()) for item in coordinates.split(","))
    except (TypeError, ValueError) as exc:
        raise ValueError("region must use label:x0,y0,x1,y1") from exc
    if not label.strip() or len(bbox) != 4:
        raise ValueError("region must use label:x0,y0,x1,y1")
    return LayoutRegion(
        id=f"region-{index:02d}",
        label=label.strip(),
        bbox=bbox,
    )


def save_layout_plan(plan: LayoutPlan, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(plan.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def load_layout_plan(path: Path) -> LayoutPlan:
    return LayoutPlan.model_validate_json(path.read_text(encoding="utf-8"))


def create_layout_preview(source: Path, plan: LayoutPlan, output: Path) -> None:
    """Draw numbered region boxes for natural-language user confirmation."""

    image = Image.open(source).convert("RGB")
    draw = ImageDraw.Draw(image)
    width, height = image.size
    line_width = max(2, round(min(width, height) * 0.006))
    badge_radius = max(11, round(min(width, height) * 0.025))

    for number, region in enumerate(plan.regions, start=1):
        x0, y0, x1, y1 = _pixel_bbox(region.bbox, (width, height))
        color = (255, 112, 55)
        draw.rectangle((x0, y0, x1, y1), outline=color, width=line_width)
        cx = max(badge_radius, x0 + badge_radius)
        cy = max(badge_radius, y0 + badge_radius)
        draw.ellipse(
            (cx - badge_radius, cy - badge_radius, cx + badge_radius, cy + badge_radius),
            fill=color,
        )
        number_text = str(number)
        text_box = draw.textbbox((0, 0), number_text)
        text_width = text_box[2] - text_box[0]
        text_height = text_box[3] - text_box[1]
        draw.text(
            (cx - text_width / 2, cy - text_height / 2 - text_box[1]),
            number_text,
            fill="white",
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    image.save(output)


def infer_background_color(source: Path) -> str:
    """Estimate a stable canvas color from small patches in all four corners."""

    image = Image.open(source).convert("RGB")
    patch = max(1, min(image.size) // 24)
    boxes = (
        (0, 0, patch, patch),
        (image.width - patch, 0, image.width, patch),
        (0, image.height - patch, patch, image.height),
        (image.width - patch, image.height - patch, image.width, image.height),
    )
    pixels: list[tuple[int, int, int]] = []
    for box in boxes:
        pixels.extend(image.crop(box).get_flattened_data())
    channels = tuple(
        round(statistics.median(pixel[channel] for pixel in pixels))
        for channel in range(3)
    )
    return "#" + "".join(f"{value:02x}" for value in channels)


def group_strokes_by_region(
    strokes: list[Stroke],
    plan: LayoutPlan,
    resolution: tuple[int, int],
) -> list[list[Stroke]]:
    """Assign every stroke to the nearest declared region, preserving region order."""

    pixel_boxes = [_pixel_bbox(region.bbox, resolution) for region in plan.regions]
    groups: list[list[Stroke]] = [[] for _ in plan.regions]
    for stroke in strokes:
        center = _stroke_center(stroke)
        containing = [
            index
            for index, box in enumerate(pixel_boxes)
            if box[0] <= center[0] <= box[2] and box[1] <= center[1] <= box[3]
        ]
        if containing:
            target = min(containing, key=lambda index: _box_area(pixel_boxes[index]))
        else:
            target = min(
                range(len(pixel_boxes)),
                key=lambda index: _distance_to_box(center, pixel_boxes[index]),
            )
        groups[target].append(stroke)
    return [order_strokes(group, resolution) for group in groups]


def _pixel_bbox(
    bbox: NormalizedBBox,
    resolution: tuple[int, int],
) -> tuple[float, float, float, float]:
    width, height = resolution
    x0, y0, x1, y1 = bbox
    return (x0 * width, y0 * height, x1 * width, y1 * height)


def _stroke_center(stroke: Stroke) -> tuple[float, float]:
    xs = [point[0] for point in stroke.points]
    ys = [point[1] for point in stroke.points]
    return ((min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0)


def _box_area(box: tuple[float, float, float, float]) -> float:
    return max(0.0, box[2] - box[0]) * max(0.0, box[3] - box[1])


def _distance_to_box(
    point: tuple[float, float],
    box: tuple[float, float, float, float],
) -> float:
    x, y = point
    x0, y0, x1, y1 = box
    dx = max(x0 - x, 0.0, x - x1)
    dy = max(y0 - y, 0.0, y - y1)
    return math.hypot(dx, dy)
