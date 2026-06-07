#!/usr/bin/env bash
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CODEX_HOME="${CODEX_HOME:-$HOME/.codex}"
SKILLS_SRC="$REPO_ROOT/skills"
SKILLS_DEST="$CODEX_HOME/skills"
TOOLS_DIR="$CODEX_HOME/tools"
BIN_DIR="$CODEX_HOME/bin"
DEFAULT_PUPPETEER_DOWNLOAD_BASE_URL="https://npmmirror.com/mirrors/chrome-for-testing"

INSTALL_DEPS=1
VERIFY=1
SKILL_FILTER=""

usage() {
  cat <<'USAGE'
Usage: ./scripts/install.sh [options]

Options:
  --skill NAME   Install only one skill from skills/NAME.
  --skip-deps    Copy skills without installing CLI dependencies.
  --no-verify    Skip render verification after dependency install.
  -h, --help     Show this help.
USAGE
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --skill)
      SKILL_FILTER="${2:-}"
      if [[ -z "$SKILL_FILTER" ]]; then
        echo "Missing value for --skill" >&2
        exit 2
      fi
      shift 2
      ;;
    --skip-deps)
      INSTALL_DEPS=0
      shift
      ;;
    --no-verify)
      VERIFY=0
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

require_command() {
  local name="$1"
  if ! command -v "$name" >/dev/null 2>&1; then
    echo "Required command not found: $name" >&2
    return 1
  fi
}

install_skill() {
  local skill_name="$1"
  local src="$SKILLS_SRC/$skill_name"
  local dest="$SKILLS_DEST/$skill_name"
  local tmp="$SKILLS_DEST/.$skill_name.tmp.$$"

  if [[ ! -f "$src/SKILL.md" ]]; then
    echo "Skipping $skill_name: missing SKILL.md" >&2
    return 0
  fi

  mkdir -p "$SKILLS_DEST"
  rm -rf "$tmp"
  cp -R "$src" "$tmp"

  if [[ -e "$dest" ]]; then
    local backup="$dest.backup.$(date +%Y%m%d%H%M%S)"
    mv "$dest" "$backup"
    echo "Backed up existing $skill_name skill to $backup"
  fi

  mv "$tmp" "$dest"
  echo "Installed skill: $skill_name -> $dest"
}

find_mmdc() {
  if command -v mmdc >/dev/null 2>&1; then
    command -v mmdc
    return 0
  fi

  local local_mmdc="$TOOLS_DIR/mermaid-cli/node_modules/.bin/mmdc"
  if [[ -x "$local_mmdc" ]]; then
    printf '%s\n' "$local_mmdc"
    return 0
  fi

  local shim="$BIN_DIR/mmdc"
  if [[ -x "$shim" ]]; then
    printf '%s\n' "$shim"
    return 0
  fi

  return 1
}

install_flowchart_deps() {
  echo "Checking flowchart dependencies..."
  require_command python3

  local mmdc_path=""
  if mmdc_path="$(find_mmdc)"; then
    echo "Mermaid CLI found: $mmdc_path"
  else
    require_command npm
    echo "Installing Mermaid CLI locally under $TOOLS_DIR/mermaid-cli"
    mkdir -p "$TOOLS_DIR/mermaid-cli"
    export PUPPETEER_DOWNLOAD_BASE_URL="${PUPPETEER_DOWNLOAD_BASE_URL:-$DEFAULT_PUPPETEER_DOWNLOAD_BASE_URL}"
    echo "Using PUPPETEER_DOWNLOAD_BASE_URL=$PUPPETEER_DOWNLOAD_BASE_URL"
    npm install --prefix "$TOOLS_DIR/mermaid-cli" @mermaid-js/mermaid-cli
    mmdc_path="$TOOLS_DIR/mermaid-cli/node_modules/.bin/mmdc"
  fi

  mkdir -p "$BIN_DIR"
  if [[ -x "$mmdc_path" ]]; then
    ln -sf "$mmdc_path" "$BIN_DIR/mmdc"
  fi

  if [[ "$VERIFY" -eq 1 ]]; then
    verify_flowchart_render "$mmdc_path"
  fi
}

verify_flowchart_render() {
  local mmdc_path="$1"
  local test_dir
  test_dir="$(mktemp -d "${TMPDIR:-/tmp}/flowchart-install.XXXXXX")"
  local input="$test_dir/test.mmd"
  local output="$test_dir/test.svg"

  cat > "$input" <<'MMD'
flowchart TB
    Start(["<b>开始</b>"])
    Step("<b>生成流程图</b><br/><small>SVG 输出</small>")
    Done(["<b>完成</b>"])
    Start --> Step --> Done
MMD

  python3 "$SKILLS_DEST/flowchart/scripts/render_flowchart.py" "$input" "$output" --mmdc "$mmdc_path" --width 640 --height 480 --scale 1

  if [[ ! -s "$output" ]]; then
    echo "Flowchart verification failed: SVG was not created" >&2
    exit 1
  fi

  echo "Flowchart render verified."
}

if [[ ! -d "$SKILLS_SRC" ]]; then
  echo "Missing skills directory: $SKILLS_SRC" >&2
  exit 1
fi

if [[ -n "$SKILL_FILTER" ]]; then
  install_skill "$SKILL_FILTER"
else
  for skill_path in "$SKILLS_SRC"/*; do
    [[ -d "$skill_path" ]] || continue
    install_skill "$(basename "$skill_path")"
  done
fi

if [[ "$INSTALL_DEPS" -eq 1 ]]; then
  if [[ -z "$SKILL_FILTER" || "$SKILL_FILTER" == "flowchart" ]]; then
    install_flowchart_deps
  fi
fi

echo "Done. Restart Codex or start a new session to load installed skills."
