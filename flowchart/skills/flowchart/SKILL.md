---
name: flowchart
description: Create and render polished Mermaid flowchart/process diagrams with a default visual style using Mermaid CLI rather than MCP. Use when users ask Codex to draw, refine, export, or style a general flowchart, workflow, registration/login flow, decision process, success/error path, retry loop, or Chinese product/process diagram, defaulting to SVG unless another format is requested, with a consistent light-blue background, navy title/start nodes, white rounded process nodes, orange decision diamonds, green success states, red error states, gray orthogonal arrows, and dashed retry paths.
---

# Flowchart

## Overview

Create Mermaid flowcharts with the house style inspired by the user's reference image, then render with `mmdc` / Mermaid CLI. Do not require the `claude-mermaid` MCP server for this workflow.

## Workflow

1. Draft the diagram as Mermaid `flowchart TB` unless the user asks for another direction.
2. Read `references/default-style.md` before generating non-trivial diagrams; use its template, class names, spacing, colors, and label conventions.
3. Save source `.mmd` files in `work/` for scratch or the current project/user-requested `outputs/` directory for final deliverables.
4. Render and deliver SVG by default. Do not generate PNG files for normal flowchart work, including previews, unless the user explicitly asks for PNG or another bitmap format.

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/flowchart/scripts/render_flowchart.py" \
  input.mmd \
  output.svg
```

5. Prefer `svg` for crisp docs, editing, scaling, and embedding. If visual QA is needed, preview the SVG directly in a browser or with an SVG-capable viewer instead of writing a PNG deliverable.
6. Inspect rendered output when possible; fix syntax, label overflow, arrow routing, and inconsistent classes before finishing.

## Style Rules

- Use a pale blue canvas (`#eaf0f8`) and no decorative gradients.
- Use a strong navy title and start/end terminal nodes.
- Use Mermaid rounded process nodes (`Node("...")`) with muted blue-gray borders.
- Use orange diamond decision nodes for yes/no checks.
- Use green success nodes and red/pink error nodes.
- Use medium-gray orthogonal arrows, thicker than Mermaid defaults.
- Use dashed arrows only for retry/backtrack paths.
- Use Chinese-friendly typography: `PingFang SC`, `Noto Sans CJK SC`, `Microsoft YaHei`, `Arial`, sans-serif.
- Use HTML labels with `<b>` for the main label and `<small>` for the subtitle. Partial Mermaid snippets must use `text` fences so Markdown previewers do not try to render them as diagrams:

```text
Step("<b>填写注册信息</b><br/><small>用户名、邮箱、密码</small>")
```

## Mermaid Conventions

- Name nodes semantically: `Start`, `FillInfo`, `ValidateInfo`, `ShowError`, `Success`.
- Assign every visible node to a class: `start`, `process`, `decision`, `success`, `error`, or `terminal`.
- Use `Node("...")` for process/success/error boxes so the corners stay rounded; reserve `Node["..."]` only when a sharp-corner box is explicitly desired.
- Keep labels short. Move details into `<small>...</small>`.
- Put branch labels directly on edges: `ValidateInfo -->|是| Success`, `ValidateInfo -->|否| ShowError`.
- Use `linkStyle` for dashed retry loops when Mermaid's edge-level syntax is insufficient.
- When Mermaid layout becomes awkward, adjust graph direction, split the flow into sections, or add invisible/neutral connector nodes rather than forcing long labels.

## Layout Priorities

- Identify the business main chain first, then declare that chain continuously and in order so it stays visually dominant.
- Keep the main chain on the center axis for vertical business workflows. Put validation failures, retry loops, lockouts, exceptions, and secondary verification paths to the left or right.
- Default to orthogonal, horizontal/vertical connectors. Use curved connectors only when the user asks for curves or a softer diagram style.
- For diamond decision nodes, route the main flow through the top and bottom vertices, and route side branches from the left and right vertices.
- Make the final segment before a node perpendicular to the edge it intersects: vertical into top/bottom edges, horizontal into left/right edges.
- Keep the main flow on the visual center axis. Place secondary branches on both sides and keep long return lines outside the node columns so they do not cross through nodes.
- Remove small meaningless jogs. If a branch must return a long distance, route it around the outside and rejoin cleanly.
- When multiple lines enter the same node, usually merge them into one shared trunk before the target node. Adjust the target-node spacing and merge point so the single inbound arrow has enough room and does not look crowded.
- Do not let automatic layout obscure the main process. If Mermaid auto-layout still pushes the main chain off-axis after edge ordering, subgraphs, spacing, or invisible constraints, create a fixed-coordinate SVG using the same visual style instead of accepting a confusing render.
- Do not use ELK as a blanket default. Prefer dagre with `curve: "stepBefore"` for stable orthogonal Mermaid output; try ELK only when testing shows it improves the specific diagram.

## Rendering

Use the bundled renderer first. It supplies the standard Mermaid config and CSS automatically:

```bash
python3 "${CODEX_HOME:-$HOME/.codex}/skills/flowchart/scripts/render_flowchart.py" \
  /path/to/source.mmd \
  /path/to/output.svg \
  --width 1024 \
  --height 1600 \
  --scale 2
```

The renderer requires `mmdc` on `PATH`. This machine has `/opt/homebrew/bin/mmdc`; if a future environment lacks it, install or expose Mermaid CLI before rendering. The renderer also auto-detects common Chrome/Chromium app paths for Mermaid CLI's Puppeteer dependency; pass `--chrome-executable` only when auto-detection fails. In a sandboxed Codex run, rendering may need approval because Mermaid CLI launches Chrome/Chromium. Keep final flowchart artifacts as SVG unless the user explicitly requests another format.
