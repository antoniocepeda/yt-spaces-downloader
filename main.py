#!/usr/bin/env python3
"""Simple CLI for downloading X (Twitter) Spaces via yt-dlp."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Any, Dict

import yt_dlp


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Download recorded X/Twitter Spaces using yt-dlp."
    )
    parser.add_argument(
        "url",
        help="URL of the X Space (e.g., https://x.com/i/spaces/<space_id>).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="%(title)s.%(ext)s",
        help=(
            "Output template (yt-dlp style). Defaults to '%%(title)s.%%(ext)s'. "
            "Use an absolute path or template such as '~/Downloads/%%(title)s.%%(ext)s'."
        ),
    )
    parser.add_argument(
        "-f",
        "--format",
        default="bestaudio/best",
        help="yt-dlp format selector. Defaults to 'bestaudio/best'.",
    )
    parser.add_argument(
        "--cookies",
        type=Path,
        help="Path to a cookies.txt file if the Space requires authentication.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Resolve metadata without downloading (passes --simulate to yt-dlp).",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Show yt-dlp's detailed progress and debug output.",
    )
    return parser


def format_bytes(num: float) -> str:
    units = ["B", "KiB", "MiB", "GiB", "TiB"]
    for unit in units:
        if num < 1024 or unit == units[-1]:
            return f"{num:,.1f} {unit}"
        num /= 1024
    return f"{num:,.1f} {units[-1]}"


def progress_hook(status: Dict[str, Any]) -> None:
    if status.get("status") not in {"downloading", "finished"}:
        return

    downloaded = status.get("downloaded_bytes") or 0
    total = status.get("total_bytes") or status.get("total_bytes_estimate")
    speed = status.get("speed")
    eta = status.get("eta")
    progress = ""

    if total:
        percent = downloaded / total * 100 if total else 0
        progress += f"{percent:5.1f}% "
    progress += f"{format_bytes(float(downloaded))} downloaded"

    if speed:
        progress += f" at {format_bytes(float(speed))}/s"
    if eta:
        progress += f", ETA {int(eta)}s"

    if status.get("status") == "finished":
        progress += " (merging)"

    print(progress, flush=True)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    ydl_options: dict[str, object] = {
        "format": args.format,
        "outtmpl": args.output,
        # Force yt-dlp to treat the current working directory as the project home.
        "paths": {"home": str(Path.cwd())},
        "progress_hooks": [progress_hook],
    }

    if args.cookies:
        cookies_path = args.cookies.expanduser()
        if not cookies_path.exists():
            parser.error(f"Cookies file not found: {cookies_path}")
        ydl_options["cookiefile"] = str(cookies_path)

    if args.dry_run:
        ydl_options["simulate"] = True

    if args.verbose:
        ydl_options["verbose"] = True

    downloaded_paths: list[str] = []
    with yt_dlp.YoutubeDL(ydl_options) as ydl:
        info = ydl.extract_info(args.url, download=not args.dry_run)

        if not args.dry_run:
            requested = info.get("requested_downloads") if isinstance(info, dict) else None
            if requested:
                for item in requested:
                    path = item.get("filepath") or item.get("filename")
                    if path:
                        downloaded_paths.append(path)
            else:
                candidate = info.get("_filename") if isinstance(info, dict) else None
                if not candidate and isinstance(info, dict):
                    try:
                        candidate = ydl.prepare_filename(info)
                    except Exception:  # pragma: no cover - fallback only
                        candidate = None
                if candidate:
                    downloaded_paths.append(candidate)

    title = info.get("title") if isinstance(info, dict) else None
    if args.dry_run:
        print(f"Dry run successful. Title: {title or 'unknown'}")
    else:
        if downloaded_paths:
            for path in downloaded_paths:
                print(f"Download complete: {path}")
        else:
            print(f"Download complete. Saved as template: {args.output}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
