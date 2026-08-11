#!/usr/bin/env python3
"""Add narration, an optional cover, and burned Chinese subtitles to a video."""

from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, replace
from fractions import Fraction
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw, ImageFont


@dataclass(frozen=True)
class Cue:
    start: float
    end: float
    lines: tuple[str, ...]


@dataclass(frozen=True)
class VideoInfo:
    width: int
    height: int
    fps: float
    duration: float
    has_audio: bool


def timestamp_seconds(value: str) -> float:
    hours, minutes, rest = value.strip().split(":")
    seconds, milliseconds = re.split(r"[,.]", rest)
    return (
        int(hours) * 3600
        + int(minutes) * 60
        + int(seconds)
        + int(milliseconds.ljust(3, "0")[:3]) / 1000
    )


def parse_srt(path: Path) -> list[Cue]:
    content = path.read_text(encoding="utf-8-sig").strip()
    if not content:
        return []
    cues: list[Cue] = []
    for block in re.split(r"\r?\n\s*\r?\n", content):
        rows = block.splitlines()
        timing_index = next(
            (index for index, row in enumerate(rows) if " --> " in row),
            None,
        )
        if timing_index is None or timing_index + 1 >= len(rows):
            continue
        start_text, end_text = rows[timing_index].split(" --> ", maxsplit=1)
        cues.append(
            Cue(
                start=timestamp_seconds(start_text),
                end=timestamp_seconds(end_text),
                lines=tuple(row.strip() for row in rows[timing_index + 1 :] if row.strip()),
            )
        )
    return cues


def shift_cues(cues: list[Cue], seconds: float) -> list[Cue]:
    return [
        replace(cue, start=cue.start + seconds, end=cue.end + seconds)
        for cue in cues
    ]


def cue_at(cues: list[Cue], timestamp: float) -> Cue | None:
    return next(
        (cue for cue in cues if cue.start <= timestamp < cue.end),
        None,
    )


def wrap_line(
    text: str,
    max_width: int,
    measure: Callable[[str], int],
) -> tuple[str, ...]:
    lines: list[str] = []
    current = ""
    for character in text:
        candidate = current + character
        if current and measure(candidate) > max_width:
            lines.append(current)
            current = character
        else:
            current = candidate
    if current:
        lines.append(current)
    return tuple(lines)


def probe_video(path: Path) -> VideoInfo:
    command = [
        "ffprobe",
        "-v",
        "error",
        "-show_entries",
        "stream=index,codec_type,width,height,r_frame_rate:format=duration",
        "-of",
        "json",
        str(path),
    ]
    payload = json.loads(subprocess.check_output(command, text=True))
    video_stream = next(
        stream for stream in payload["streams"] if stream["codec_type"] == "video"
    )
    return VideoInfo(
        width=int(video_stream["width"]),
        height=int(video_stream["height"]),
        fps=float(Fraction(video_stream["r_frame_rate"])),
        duration=float(payload["format"]["duration"]),
        has_audio=any(
            stream["codec_type"] == "audio" for stream in payload["streams"]
        ),
    )


def default_font() -> Path:
    candidates = [
        Path("/System/Library/Fonts/STHeiti Medium.ttc"),
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"),
    ]
    match = next((path for path in candidates if path.is_file()), None)
    if match is None:
        raise FileNotFoundError("No Chinese font found; pass --font explicitly.")
    return match


def render_cue(
    cue: Cue,
    *,
    width: int,
    height: int,
    font: ImageFont.FreeTypeFont,
    bottom_margin: int,
) -> bytes:
    image = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    max_text_width = round(width * 0.78)
    lines = tuple(
        wrapped
        for source_line in cue.lines
        for wrapped in wrap_line(
            source_line,
            max_text_width,
            lambda value: draw.textlength(value, font=font),
        )
    )
    boxes = [draw.textbbox((0, 0), line, font=font) for line in lines]
    widths = [right - left for left, _, right, _ in boxes]
    heights = [bottom - top for _, top, _, bottom in boxes]
    line_spacing = max(5, round(font.size * 0.22))
    padding_x = max(18, round(font.size * 0.75))
    padding_y = max(10, round(font.size * 0.4))
    text_width = max(widths)
    text_height = sum(heights) + line_spacing * (len(cue.lines) - 1)
    box_width = text_width + padding_x * 2
    box_height = text_height + padding_y * 2
    box_left = (width - box_width) // 2
    box_top = height - bottom_margin - box_height
    draw.rounded_rectangle(
        (box_left, box_top, box_left + box_width, box_top + box_height),
        radius=max(8, round(font.size * 0.35)),
        fill=(0, 0, 0, 176),
    )
    y = box_top + padding_y
    for line, bbox, line_width, line_height in zip(lines, boxes, widths, heights):
        left, top, _, _ = bbox
        x = (width - line_width) / 2 - left
        draw.text((x, y - top), line, font=font, fill=(255, 255, 255, 255))
        y += line_height + line_spacing
    return image.tobytes()


def build_base_video(
    *,
    video: Path,
    output: Path,
    info: VideoInfo,
    audio: Path | None,
    cover: Path | None,
    cover_duration: float,
) -> None:
    command = ["ffmpeg", "-y"]
    if cover is not None:
        command += ["-loop", "1", "-t", str(cover_duration), "-i", str(cover)]
    command += ["-i", str(video)]
    if audio is not None:
        command += ["-i", str(audio)]

    cover_index = 0 if cover is not None else None
    video_index = 1 if cover is not None else 0
    audio_index = video_index + 1 if audio is not None else video_index
    scale = (
        f"scale={info.width}:{info.height}:force_original_aspect_ratio=decrease,"
        f"pad={info.width}:{info.height}:(ow-iw)/2:(oh-ih)/2,"
        f"fps={info.fps},format=yuv420p"
    )
    filters: list[str] = []
    if cover_index is not None:
        filters += [
            f"[{cover_index}:v]{scale},setpts=PTS-STARTPTS[cover]",
            f"[{video_index}:v]{scale},setpts=PTS-STARTPTS[body]",
            "[cover][body]concat=n=2:v=1:a=0[video]",
        ]
        video_map = "[video]"
    else:
        filters.append(f"[{video_index}:v]{scale},setpts=PTS-STARTPTS[video]")
        video_map = "[video]"

    audio_map: str | None = None
    if audio is not None:
        delay_ms = round(cover_duration * 1000) if cover is not None else 0
        filters.append(
            f"[{audio_index}:a]adelay={delay_ms}:all=1,aresample=48000[audio]"
        )
        audio_map = "[audio]"
    elif info.has_audio:
        delay_ms = round(cover_duration * 1000) if cover is not None else 0
        filters.append(
            f"[{video_index}:a]adelay={delay_ms}:all=1,aresample=48000[audio]"
        )
        audio_map = "[audio]"

    command += ["-filter_complex", ";".join(filters), "-map", video_map]
    if audio_map is not None:
        command += ["-map", audio_map, "-c:a", "aac", "-b:a", "192k"]
    command += [
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-preset",
        "medium",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        str(output),
    ]
    subprocess.run(command, check=True)


def burn_subtitles(
    *,
    video: Path,
    output: Path,
    cues: list[Cue],
    font_path: Path,
) -> None:
    info = probe_video(video)
    font_size = max(26, round(info.height * 0.044))
    bottom_margin = max(28, round(info.height * 0.047))
    font = ImageFont.truetype(str(font_path), font_size)
    rendered = {
        cue: render_cue(
            cue,
            width=info.width,
            height=info.height,
            font=font,
            bottom_margin=bottom_margin,
        )
        for cue in cues
    }
    transparent = bytes(info.width * info.height * 4)
    command = [
        "ffmpeg",
        "-y",
        "-i",
        str(video),
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgba",
        "-s",
        f"{info.width}x{info.height}",
        "-r",
        str(info.fps),
        "-i",
        "pipe:0",
        "-filter_complex",
        "[0:v][1:v]overlay=0:0:format=auto[v]",
        "-map",
        "[v]",
        "-map",
        "0:a?",
        "-c:v",
        "libx264",
        "-crf",
        "16",
        "-preset",
        "medium",
        "-c:a",
        "copy",
        "-pix_fmt",
        "yuv420p",
        "-movflags",
        "+faststart",
        "-shortest",
        str(output),
    ]
    process = subprocess.Popen(command, stdin=subprocess.PIPE)
    assert process.stdin is not None
    try:
        for frame_index in range(math.ceil(info.duration * info.fps)):
            timestamp = (frame_index + 0.5) / info.fps
            cue = cue_at(cues, timestamp)
            process.stdin.write(rendered[cue] if cue is not None else transparent)
    finally:
        process.stdin.close()
    if process.wait() != 0:
        raise subprocess.CalledProcessError(process.returncode, command)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Add narration, cover, and burned subtitles to a whiteboard video."
    )
    parser.add_argument("--video", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--audio", type=Path)
    parser.add_argument("--cover", type=Path)
    parser.add_argument("--cover-duration", type=float, default=3.0)
    parser.add_argument("--subtitles", type=Path)
    parser.add_argument("--font", type=Path)
    args = parser.parse_args(argv)

    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        parser.error("ffmpeg and ffprobe are required")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    body_info = probe_video(args.video)
    with tempfile.TemporaryDirectory(prefix="topic-whiteboard-") as temp_dir:
        base = Path(temp_dir) / "base.mp4"
        build_base_video(
            video=args.video,
            output=base,
            info=body_info,
            audio=args.audio,
            cover=args.cover,
            cover_duration=args.cover_duration,
        )
        if args.subtitles is None:
            shutil.copy2(base, args.output)
        else:
            cues = shift_cues(
                parse_srt(args.subtitles),
                args.cover_duration if args.cover is not None else 0.0,
            )
            burn_subtitles(
                video=base,
                output=args.output,
                cues=cues,
                font_path=args.font or default_font(),
            )
    print(args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
