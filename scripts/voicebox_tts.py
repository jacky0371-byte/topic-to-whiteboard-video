#!/usr/bin/env python3
"""Generate local narration through the Voicebox REST API."""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


DEFAULT_BASE_URL = "http://127.0.0.1:17493"


class VoiceboxError(RuntimeError):
    """Raised when Voicebox cannot provide a usable narration."""


@dataclass(frozen=True)
class GenerationResult:
    profile_id: str
    profile_name: str
    model_size: str
    output: Path


def select_profile(
    profiles: list[dict[str, Any]], preferred_name: str | None = None
) -> dict[str, Any]:
    if preferred_name:
        matches = [profile for profile in profiles if profile.get("name") == preferred_name]
        if len(matches) != 1:
            raise VoiceboxError(f"找不到声音档案：{preferred_name}")
        selected = matches[0]
        if selected.get("sample_count", 1) < 1:
            raise VoiceboxError(f"声音档案没有有效样本：{preferred_name}")
        return selected

    compatible = [
        profile
        for profile in profiles
        if profile.get("language") == "zh"
        and profile.get("voice_type") == "cloned"
        and profile.get("sample_count", 1) >= 1
    ]
    if len(compatible) == 1:
        return compatible[0]
    if not compatible:
        raise VoiceboxError("没有可用的中文克隆声音，请先在 Voicebox 创建声音档案")
    names = "、".join(str(profile.get("name", profile.get("id"))) for profile in compatible)
    raise VoiceboxError(f"检测到多个中文克隆声音，请用 --profile-name 指定：{names}")


class VoiceboxClient:
    def __init__(self, base_url: str = DEFAULT_BASE_URL, timeout: float = 600.0):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def get_json(self, path: str) -> Any:
        request = urllib.request.Request(
            f"{self.base_url}{path}", headers={"Accept": "application/json"}
        )
        return self._open_json(request)

    def post_bytes(self, path: str, payload: dict[str, Any]) -> bytes:
        request = urllib.request.Request(
            f"{self.base_url}{path}",
            data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            headers={"Accept": "audio/wav", "Content-Type": "application/json"},
            method="POST",
        )
        return self._open_bytes(request)

    def _open_bytes(self, request: urllib.request.Request) -> bytes:
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return response.read()
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise VoiceboxError(f"Voicebox HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise VoiceboxError(f"无法连接 Voicebox：{exc.reason}") from exc

    def _open_json(self, request: urllib.request.Request) -> Any:
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                return json.load(response)
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise VoiceboxError(f"Voicebox HTTP {exc.code}: {detail}") from exc
        except urllib.error.URLError as exc:
            raise VoiceboxError(f"无法连接 Voicebox：{exc.reason}") from exc
        except json.JSONDecodeError as exc:
            raise VoiceboxError("Voicebox 返回了无效的 JSON") from exc


def generate_narration(
    *,
    text: str,
    output: Path,
    base_url: str = DEFAULT_BASE_URL,
    profile_name: str | None = None,
    model_size: str = "0.6B",
) -> GenerationResult:
    spoken_text = text.strip()
    if not spoken_text:
        raise VoiceboxError("口播文案不能为空")

    client = VoiceboxClient(base_url)
    health = client.get_json("/health")
    if health.get("status") != "healthy":
        raise VoiceboxError("Voicebox 本地服务未就绪")

    profile = select_profile(client.get_json("/profiles"), profile_name)
    payload = {
        "profile_id": profile["id"],
        "text": spoken_text,
        "language": "zh",
        "engine": "qwen",
        "model_size": model_size,
        "normalize": True,
    }
    audio = client.post_bytes("/generate/stream", payload)
    if len(audio) < 44 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
        raise VoiceboxError("Voicebox 返回的音频不是有效 WAV")

    output = output.expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=output.parent, suffix=".wav", delete=False) as temp:
        temp.write(audio)
        temp_path = Path(temp.name)
    temp_path.replace(output)

    return GenerationResult(
        profile_id=str(profile["id"]),
        profile_name=str(profile["name"]),
        model_size=model_size,
        output=output,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Use local Voicebox to generate a Chinese narration WAV."
    )
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--text", help="Narration text")
    source.add_argument("--text-file", type=Path, help="UTF-8 narration text file")
    parser.add_argument("-o", "--output", type=Path, required=True)
    parser.add_argument("--profile-name")
    parser.add_argument("--model-size", choices=("0.6B", "1.7B"), default="0.6B")
    parser.add_argument("--base-url", default=DEFAULT_BASE_URL)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    text = (
        args.text_file.read_text(encoding="utf-8")
        if args.text_file is not None
        else args.text
    )
    try:
        result = generate_narration(
            text=text,
            output=args.output,
            base_url=args.base_url,
            profile_name=args.profile_name,
            model_size=args.model_size,
        )
    except (OSError, VoiceboxError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(
        json.dumps(
            {
                "output": str(result.output),
                "profile_id": result.profile_id,
                "profile_name": result.profile_name,
                "model_size": result.model_size,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
