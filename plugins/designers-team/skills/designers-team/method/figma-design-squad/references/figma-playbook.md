# Figma playbook for the squad

The `figma:figma-use` skill is the authority on `use_figma`. Load it before the first
call; this file only covers the patterns the squad uses most. If the skill and this file
disagree, follow the skill.

## File setup (Director, step 3a)
1. Load `figma:figma-create-new-file`, then `create_new_file` named `<Project> — Design Squad`.
   If Swatantra gave a file link, use that file instead.
2. Create pages in this order:
   `📋 Cover`, `🧭 Flows & Wireframes`, `🎨 Foundations`, `🧩 Components`,
   one `📱 <Area>` page per screen group, `🗂 Archive`.
3. Put the file URL in brief.md so every agent has it.

## Useful tools
| Need | Tool |
|---|---|
| Write or read anything in the file | `use_figma` (JavaScript in the plugin context) |
| See what you built | `get_screenshot` |
| File structure / node ids | `get_metadata` |
| Existing library components | `search_design_system`, `get_libraries` |
| Variable definitions | `get_variable_defs` |
| Illustrations and photos | `generate_image`, `generate_vector_illustration` |
| Flow diagram | `generate_diagram` (load its skill first) |

## Patterns

Fonts must be loaded before any text is created or edited:
```js
await figma.loadFontAsync({ family: "Inter", style: "Regular" });
```

Variables with light and dark modes:
```js
const col = figma.variables.createVariableCollection("Color");
const light = col.modes[0].modeId; col.renameMode(light, "Light");
const dark = col.addMode("Dark");
const v = figma.variables.createVariable("bg/default", col, "COLOR");
v.setValueForMode(light, { r: 1, g: 1, b: 1, a: 1 });
v.setValueForMode(dark,  { r: 0.07, g: 0.07, b: 0.09, a: 1 });
// bind a fill to it
const fill = figma.variables.setBoundVariableForPaint(
  { type: "SOLID", color: { r: 1, g: 1, b: 1 } }, "color", v);
frame.fills = [fill];
```

Auto-layout frame:
```js
const f = figma.createFrame();
f.layoutMode = "VERTICAL"; f.itemSpacing = 16;
f.paddingTop = f.paddingBottom = 24; f.paddingLeft = f.paddingRight = 20;
f.primaryAxisSizingMode = "AUTO"; f.counterAxisSizingMode = "FIXED";
```

Prototype connection (navigate with smart animate):
```js
await button.setReactionsAsync([{
  trigger: { type: "ON_CLICK" },
  actions: [{
    type: "NODE", destinationId: target.id, navigation: "NAVIGATE",
    transition: { type: "SMART_ANIMATE", easing: { type: "EASE_OUT" }, duration: 0.3 },
    preserveScrollPosition: false
  }]
}]);
```
Use `navigation: "OVERLAY"` for modals and sheets, `{ type: "BACK" }` for back,
and `trigger: { type: "AFTER_TIMEOUT", timeout: 1.2 }` for splash/loading screens.

Flow starting points:
```js
page.flowStartingPoints = [{ nodeId: firstScreen.id, name: "Flow 1 — Onboarding" }];
```

Prototype link: build it from the file URL by changing `/design/` to `/proto/` and adding
`?node-id=<start-node-id>&starting-point-node-id=<start-node-id>`
(node id with `:` written as `-`).

## Working rules
- Keep each `use_figma` script small (one component set or one to three screens).
  Big scripts fail and are hard to debug.
- Return node ids from every script and record them in screens.md.
- After every batch, `get_screenshot` and look at it before moving on.
- One writer per page at a time (see SKILL.md).
