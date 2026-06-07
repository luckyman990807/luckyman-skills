# Flowchart Skill

Reusable Codex flowchart skill package. The installable skill lives under `skills/flowchart` and can be installed into `~/.codex/skills`.

## Quick Start

```bash
git clone <repo-url> luckyman-skills
cd luckyman-skills/flowchart
./scripts/install.sh
```

The installer copies the packaged skill into `${CODEX_HOME:-$HOME/.codex}/skills`.

For the `flowchart` skill, it also checks `python3` and installs Mermaid CLI locally under:

```text
${CODEX_HOME:-$HOME/.codex}/tools/mermaid-cli
```

The copied `flowchart` renderer can find that local Mermaid CLI automatically, so users do not need a global `mmdc` install.

## Options

```bash
./scripts/install.sh --skill flowchart
./scripts/install.sh --skip-deps
./scripts/install.sh --no-verify
CODEX_HOME=/custom/codex/home ./scripts/install.sh
```

After installing, restart Codex or start a new session so it reloads available skills.

## Package Layout

This directory is one top-level package in the `luckyman-skills` repository. Future skill packages can live beside it:

```text
luckyman-skills/
├── flowchart/
│   ├── README.md
│   ├── scripts/install.sh
│   └── skills/flowchart/
└── another-skill/
```
