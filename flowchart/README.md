# Luckyman Skills

Reusable Codex skills. Each skill lives under `skills/<skill-name>` and can be installed into `~/.codex/skills`.

## Quick Start

```bash
git clone <repo-url> luckyman-skills
cd luckyman-skills
./scripts/install.sh
```

The installer copies all skills into `${CODEX_HOME:-$HOME/.codex}/skills`.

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

## Add More Skills

Add each skill as a self-contained directory:

```text
skills/
└── skill-name/
    ├── SKILL.md
    ├── agents/openai.yaml
    ├── references/
    └── scripts/
```
