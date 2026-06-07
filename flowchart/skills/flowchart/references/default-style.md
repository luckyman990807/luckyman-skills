# Default Flowchart Style

Use this reference for general workflow/process diagrams. The target look is a clean Chinese product-flow diagram: pale blue background, navy headline/start, white rounded process cards, orange decision diamonds, green success states, red error states, gray orthogonal arrows, and dashed retry loops.

Default to SVG output only. Do not generate PNG preview or delivery files unless the user explicitly asks for PNG/bitmap export; preview the SVG directly when visual inspection is needed.

## Base Template

```mermaid
---
title: 用户注册与登录流程
---
%%{init: {
  "theme": "base",
  "themeVariables": {
    "background": "#eaf0f8",
    "fontFamily": "PingFang SC, Noto Sans CJK SC, Microsoft YaHei, Arial, sans-serif",
    "fontSize": "22px",
    "primaryColor": "#ffffff",
    "primaryTextColor": "#263248",
    "primaryBorderColor": "#9bb1bd",
    "lineColor": "#5f7080",
    "secondaryColor": "#edf8ee",
    "tertiaryColor": "#fff0f3"
  },
  "flowchart": {
    "htmlLabels": true,
    "curve": "stepBefore",
    "nodeSpacing": 78,
    "rankSpacing": 86,
    "diagramPadding": 24
  }
}}%%
flowchart TB
    Start(["<b>&nbsp;&nbsp;开始&nbsp;&nbsp;</b>"])
    FillInfo("<b>填写注册信息</b><br/><small>用户名、邮箱、密码</small>")
    ValidateInfo{"<b>信息验证</b><br/><small>格式是否正确?</small>"}
    ShowError("<b>提示错误信息</b><br/><small>请重新填写</small>")
    RegisterOk("<b>注册成功</b><br/><small>账号已创建，请登录</small>")
    Login("<b>输入账号密码</b><br/><small>已注册的用户名和密码</small>")
    CheckAccount{"<b>账号验证</b><br/><small>账号密码是否正确?</small>"}
    LoginFail("<b>登录失败</b><br/><small>请重新输入</small>")
    Done(["<b>&nbsp;&nbsp;进入系统&nbsp;&nbsp;</b>"])

    Start --> FillInfo --> ValidateInfo
    ValidateInfo -->|是| RegisterOk --> Login --> CheckAccount
    ValidateInfo -->|否| ShowError -.-> FillInfo
    CheckAccount -->|是| Done
    CheckAccount -->|否| LoginFail -.-> Login

    class Start start
    class FillInfo,Login process
    class ValidateInfo,CheckAccount decision
    class ShowError,LoginFail error
    class RegisterOk success
    class Done terminal

    classDef start fill:#2d3a4e,stroke:#2d3a4e,color:#ffffff,stroke-width:0px,font-weight:800
    classDef terminal fill:#2d3a4e,stroke:#2d3a4e,color:#ffffff,stroke-width:0px,font-weight:800
    classDef process fill:#ffffff,stroke:#9bb1bd,color:#263248,stroke-width:3px
    classDef decision fill:#ffffff,stroke:#e87733,color:#e87733,stroke-width:4px
    classDef success fill:#edf8ee,stroke:#9bd2a5,color:#1f7a34,stroke-width:3px
    classDef error fill:#fff0f3,stroke:#ff9aaa,color:#df4a4f,stroke-width:2px

    linkStyle default stroke:#5f7080,stroke-width:4px
```

Keep YAML title frontmatter before the `%%{init}%%` directive. If a particular Mermaid version still rejects frontmatter, remove the `--- title: ... ---` block and render the title as surrounding document text or a separate heading in the final artifact.

## Label Pattern

Use two-line labels for readability. Use `text` fences for partial snippets; reserve `mermaid` fences for complete diagrams with `flowchart` declarations.

```text
Node("<b>主动作</b><br/><small>补充条件或输入</small>")
Decision{"<b>判断条件</b><br/><small>是否满足?</small>"}
```

Keep the first line under 12 Chinese characters when possible. Keep the second line descriptive but short.

## Class Meaning

- `start`: first state; dark navy pill/stadium.
- `terminal`: final state; dark navy pill/stadium.
- `process`: ordinary task/input/action; white rounded rectangle.
- `decision`: yes/no or validation check; orange diamond.
- `success`: positive state; pale green rectangle.
- `error`: negative state or retry prompt; pale red rectangle.

## Link Rules

- Use normal arrows for forward progress.
- Use `-.->` for retry/backtrack paths.
- Use `|是|` and `|否|` branch labels for Chinese binary decisions.
- Keep retry paths visually off the primary vertical flow when possible.
- Use orthogonal, horizontal/vertical connectors by default; use curved connectors only when requested.
- For decision diamonds, enter and leave the main path through the top and bottom vertices; use left and right vertices for branches.
- Make the last connector segment perpendicular to the target node edge it touches.
- Merge multiple inbound lines before the target node when possible, leaving one clear arrow into the node. Increase node spacing or move the merge point if the line bundle feels crowded.
- Clean up tiny jogs that do not clarify routing. Put long return lines outside the node columns so they never pass through node bodies.
- Declare the main business path as the first continuous chain. Declare side branches after the main chain so Mermaid's automatic layout is less likely to pull the primary flow off center.

## Main Chain Layout

- Before writing nodes, decide the single "happy path" or business-critical path.
- In `flowchart TB`, keep that path in the center: start, primary action, decision, next primary action, success/end.
- Place errors, retries, lockouts, and secondary checks on side branches. For retry loops, route back with dashed arrows.
- After rendering, inspect branch joins into shared targets such as success/end nodes. Prefer a single merged trunk and one final arrow into the target.
- If automatic layout still distorts the main chain after edge ordering, spacing, subgraphs, or invisible constraints, switch to a fixed-coordinate SVG using the same colors/classes rather than delivering a confusing Mermaid render.
- Prefer the default dagre renderer with `curve: "stepBefore"`. Test ELK only for the specific diagram; it can improve some orthogonal routing but may reorder the process and weaken the main chain.
