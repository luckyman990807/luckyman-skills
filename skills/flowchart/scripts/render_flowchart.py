#!/usr/bin/env python3
"""Render a styled Mermaid flowchart with Mermaid CLI."""

from __future__ import annotations

import argparse
import os
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


DEFAULT_BACKGROUND = "#eaf0f8"
CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
]


def build_config() -> dict:
    return {
        "theme": "base",
        "themeVariables": {
            "background": DEFAULT_BACKGROUND,
            "fontFamily": "PingFang SC, Noto Sans CJK SC, Microsoft YaHei, Arial, sans-serif",
            "fontSize": "22px",
            "primaryColor": "#ffffff",
            "primaryTextColor": "#263248",
            "primaryBorderColor": "#9bb1bd",
            "lineColor": "#5f7080",
            "secondaryColor": "#edf8ee",
            "tertiaryColor": "#fff0f3",
        },
        "flowchart": {
            "htmlLabels": True,
            "curve": "stepBefore",
            "nodeSpacing": 78,
            "rankSpacing": 86,
            "diagramPadding": 24,
        },
    }


def build_css() -> str:
    return """
body {
  margin: 0;
  background: #eaf0f8;
}
.mermaid, svg {
  background: #eaf0f8 !important;
  font-family: "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", Arial, sans-serif !important;
  letter-spacing: 0 !important;
}
.title, .flowchartTitleText {
  fill: #173b6b !important;
  color: #173b6b !important;
  font-size: 34px !important;
  font-weight: 800 !important;
}
.nodeLabel, .edgeLabel, text {
  font-family: "PingFang SC", "Noto Sans CJK SC", "Microsoft YaHei", Arial, sans-serif !important;
  letter-spacing: 0 !important;
}
.nodeLabel b {
  font-weight: 800;
  line-height: 1.2;
}
.nodeLabel small {
  color: #a5a8ad;
  font-weight: 700;
  line-height: 1.25;
}
.edgeLabel {
  background: #eaf0f8 !important;
  color: #606b76 !important;
  font-size: 18px !important;
  font-weight: 700 !important;
}
.edgePath .path {
  stroke: #5f7080 !important;
  stroke-width: 4px !important;
}
.marker {
  fill: #5f7080 !important;
  stroke: #5f7080 !important;
}
""".strip()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render a Mermaid flowchart with the default Codex style.")
    parser.add_argument("input", type=Path, help="Input .mmd Mermaid file")
    parser.add_argument("output", type=Path, help="Output .svg, .png, or .pdf file")
    parser.add_argument("--width", type=int, default=1024, help="Page width passed to mmdc")
    parser.add_argument("--height", type=int, default=1600, help="Page height passed to mmdc")
    parser.add_argument("--scale", type=float, default=2.0, help="Puppeteer scale factor")
    parser.add_argument("--background", default=DEFAULT_BACKGROUND, help="Background color for svg/png")
    parser.add_argument("--mmdc", default=None, help="Path to mmdc; defaults to PATH lookup")
    parser.add_argument(
        "--chrome-executable",
        default=None,
        help="Chrome/Chromium executable path for Puppeteer; auto-detected when omitted",
    )
    return parser.parse_args()


def find_mmdc(explicit: str | None) -> str | None:
    if explicit:
        return explicit

    found = shutil.which("mmdc")
    if found:
        return found

    codex_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
    candidates = [
        codex_home / "bin" / "mmdc",
        codex_home / "tools" / "mermaid-cli" / "node_modules" / ".bin" / "mmdc",
    ]
    for candidate in candidates:
        if candidate.exists() and os.access(candidate, os.X_OK):
            return str(candidate)
    return None


def find_chrome(explicit: str | None) -> str | None:
    if explicit:
        return explicit
    env_path = os.environ.get("PUPPETEER_EXECUTABLE_PATH")
    if env_path and Path(env_path).exists():
        return env_path
    for candidate in CHROME_CANDIDATES:
        if Path(candidate).exists():
            return candidate
    return None


def main() -> int:
    args = parse_args()
    mmdc = find_mmdc(args.mmdc)
    if not mmdc:
        print(
            "mmdc not found. Run scripts/install.sh from the codex-skills repo, "
            "install Mermaid CLI on PATH, or pass --mmdc /path/to/mmdc.",
            file=sys.stderr,
        )
        return 127

    if not args.input.exists():
        print(f"Input file not found: {args.input}", file=sys.stderr)
        return 2

    args.output.parent.mkdir(parents=True, exist_ok=True)
    chrome = find_chrome(args.chrome_executable)

    with tempfile.TemporaryDirectory(prefix="flowchart-") as tmp:
        config_path = Path(tmp) / "config.json"
        css_path = Path(tmp) / "style.css"
        puppeteer_path = Path(tmp) / "puppeteer.json"
        config_path.write_text(json.dumps(build_config(), ensure_ascii=False, indent=2), encoding="utf-8")
        css_path.write_text(build_css(), encoding="utf-8")
        if chrome:
            puppeteer_path.write_text(
                json.dumps(
                    {
                        "executablePath": chrome,
                        "args": ["--no-sandbox", "--disable-setuid-sandbox"],
                    },
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )

        cmd = [
            mmdc,
            "--input",
            str(args.input),
            "--output",
            str(args.output),
            "--backgroundColor",
            args.background,
            "--width",
            str(args.width),
            "--height",
            str(args.height),
            "--scale",
            str(args.scale),
            "--configFile",
            str(config_path),
            "--cssFile",
            str(css_path),
        ]
        if chrome:
            cmd.extend(["--puppeteerConfigFile", str(puppeteer_path)])
        result = subprocess.run(cmd, text=True)
        return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
