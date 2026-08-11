"""Check required local dependencies for the standalone video Skill."""

from __future__ import annotations

import importlib.util
import json
import os
import shutil
import urllib.error
import urllib.request
from pathlib import Path


def check_voicebox() -> tuple[bool, bool]:
    base_url = os.environ.get("VOICEBOX_URL", "http://127.0.0.1:17493").rstrip("/")
    try:
        with urllib.request.urlopen(f"{base_url}/health", timeout=1.0) as response:
            health = json.load(response)
        with urllib.request.urlopen(f"{base_url}/profiles", timeout=1.0) as response:
            profiles = json.load(response)
    except (OSError, urllib.error.URLError, json.JSONDecodeError):
        return False, False

    service_ready = health.get("status") == "healthy"
    chinese_profile = any(
        profile.get("language") == "zh"
        and profile.get("voice_type") == "cloned"
        and profile.get("sample_count", 0) >= 1
        for profile in profiles
    )
    return service_ready, chinese_profile


def main() -> int:
    scripts_dir = Path(__file__).resolve().parent
    checks = {
        "ffmpeg": shutil.which("ffmpeg") is not None,
        "ffprobe": shutil.which("ffprobe") is not None,
        "numpy": importlib.util.find_spec("numpy") is not None,
        "pillow": importlib.util.find_spec("PIL") is not None,
        "bundled_whiteboard_renderer": (
            scripts_dir / "vendor" / "whiteboard_skill" / "cli.py"
        ).is_file(),
    }
    voicebox_service, voicebox_chinese_profile = check_voicebox()
    optional = {
        "mlx_whisper": (
            shutil.which("mlx_whisper") is not None
            or importlib.util.find_spec("mlx_whisper") is not None
        ),
        "voicebox_service": voicebox_service,
        "voicebox_chinese_profile": voicebox_chinese_profile,
    }
    payload = {
        "ready": all(checks.values()),
        "required": checks,
        "optional": optional,
    }
    print(json.dumps(payload, ensure_ascii=False, indent=2))
    return 0 if payload["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
