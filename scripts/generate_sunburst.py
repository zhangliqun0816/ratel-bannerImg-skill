#!/usr/bin/env python3
"""Generate exactly one image with Ideogram's GPT Image 2.5 Sunburst endpoint."""

from __future__ import annotations

import argparse
import json
import os
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
import re


ENDPOINT = "https://api.ideogram.ai/v2/image/generate/gpt-image-2-5-sunburst"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt-file", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--resolution", default="768x1024")
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args()


def read_prompt(path: Path) -> str:
    prompt = path.read_text(encoding="utf-8").strip()
    if not prompt:
        raise ValueError("prompt file is empty")
    if len(prompt) > 10_000:
        raise ValueError("prompt exceeds the 10,000 character API limit")
    return prompt


def validate_resolution(value: str) -> str:
    match = re.fullmatch(r"(\d+)x(\d+)", value)
    if not match:
        raise ValueError("resolution must use WIDTHxHEIGHT, for example 768x1024")
    width, height = (int(part) for part in match.groups())
    if width % 16 or height % 16:
        raise ValueError("resolution width and height must be multiples of 16")
    pixels = width * height
    if not 655_360 <= pixels <= 4_194_304:
        raise ValueError("resolution must contain between 655,360 and 4,194,304 pixels")
    ratio = width / height
    if not 0.25 <= ratio <= 4:
        raise ValueError("resolution aspect ratio must be between 1:4 and 4:1")
    return value


def request_json(prompt: str, resolution: str, api_key: str, dry_run: bool) -> dict:
    url = ENDPOINT + ("?dry_run=true" if dry_run else "")
    body = json.dumps(
        {
            "prompt": prompt,
            "resolution": resolution,
            "quality": "high",
            "num_images": 1,
        },
        ensure_ascii=False,
    ).encode("utf-8")
    request = urllib.request.Request(
        url,
        data=body,
        headers={
            "Api-Key": api_key,
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        detail = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Ideogram API returned HTTP {error.code}: {detail}") from error


def download_image(url: str, output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(url, timeout=120) as response:
        with tempfile.NamedTemporaryFile(
            mode="wb", delete=False, dir=output.parent, suffix=".tmp"
        ) as temporary:
            temporary.write(response.read())
            temporary_path = Path(temporary.name)
    temporary_path.replace(output)


def main() -> int:
    args = parse_args()
    api_key = os.environ.get("IDEOGRAM_API_KEY")
    if not api_key:
        print("IDEOGRAM_API_KEY is not set in this workspace.", file=sys.stderr)
        return 2

    try:
        prompt = read_prompt(args.prompt_file)
        resolution = validate_resolution(args.resolution)
        result = request_json(prompt, resolution, api_key, args.dry_run)
        if args.dry_run:
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 0

        data = result.get("data") or []
        if not data or not data[0].get("url"):
            raise RuntimeError("Ideogram response did not contain an image URL")
        download_image(data[0]["url"], args.output)
        print(str(args.output.resolve()))
        return 0
    except (OSError, ValueError, RuntimeError, urllib.error.URLError) as error:
        print(str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
