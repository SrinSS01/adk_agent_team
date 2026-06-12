---
name: a2ui-json-creator
description: Generates valid A2UI v0.8 JSON payloads for streaming agent-to-UI communication. Guides the agent through constructing well-formed surfaceUpdate, dataModelUpdate, beginRendering, and deleteSurface messages using the standard catalog component library and proper data-binding patterns.
metadata:
  additional-tools:
    - unflatten-json
---

# A2UI Surface Update JSON Creator

When asked to create or update a UI surface using A2UI, follow this methodology to produce valid, renderable JSONL
output.

## Core Concepts

A2UI streams UI definitions from an agent to a client as newline-delimited JSON (JSONL). Each line is one message object
containing **exactly one** of these keys:

| Key               | Purpose                                           |
|-------------------|---------------------------------------------------|
| `surfaceUpdate`   | Define or replace components on a surface         |
| `dataModelUpdate` | Push dynamic data the components bind to          |
| `beginRendering`  | Signal the client to render from a root component |
| `deleteSurface`   | Remove a surface entirely                         |

A `surfaceId` string ties all messages for the same region together. Use a stable, descriptive ID (e.g.,
`"results_panel"`, `"chat_bubble_42"`).

---

## Phase 1: Plan the UI

Before writing JSON, answer:

1. **What is the surface?** Name it with a snake_case `surfaceId`.
2. **What components are needed?** Map content to the component list in Phase 3.
3. **What data is dynamic?** Identify fields that come from the data model vs. static literals.
4. **Are there user interactions?** If so, identify which components need `action` blocks.

---

## Phase 2: Message Ordering

Always emit messages in this order so the client can buffer correctly:

```
1. dataModelUpdate   ← (if dynamic data exists) populate data model first
2. surfaceUpdate     ← define all components as a flat adjacency list
3. beginRendering    ← signal the client to render from the root component
```

Only one `beginRendering` per surface per render cycle. Send additional `surfaceUpdate` or `dataModelUpdate` messages at
any time to patch the live UI.

---

## Phase 3: surfaceUpdate — Component Reference

Each item in the `components` array has this shape:

```json
{
  "id": "unique-component-id",
  "component": {
    "ComponentTypeName": {
      ...properties...
    }
  }
}
```

**Rules:**

- `id` must be unique within the surface.
- `component` must have **exactly one** key (the component type name).
- Container components reference children by ID — never nest component objects.
- Only set `weight` on components that are direct children of a `Row` or `Column`.

### Standard Catalog Component Types

#### Layout Containers

**Column** — stack children vertically

```json
{
  "id": "col-root",
  "component": {
    "Column": {
      "children": {
        "explicitList": [
          "child-1",
          "child-2"
        ]
      },
      "crossAxisAlignment": "start",
      "mainAxisAlignment": "start"
    }
  }
}
```

`crossAxisAlignment`: `start` | `center` | `end` | `stretch`
`mainAxisAlignment`: `start` | `center` | `end` | `spaceBetween` | `spaceAround` | `spaceEvenly`

**Row** — arrange children horizontally (same alignment options as Column)

```json
{
  "id": "row-1",
  "component": {
    "Row": {
      "children": {
        "explicitList": [
          "icon-1",
          "label-1"
        ]
      }
    }
  }
}
```

**Card** — styled container with a single child

```json
{
  "id": "card-1",
  "component": {
    "Card": {
      "child": "inner-col"
    }
  }
}
```

**List** — render a scrollable list; use `template` for dynamic data

```json
{
  "id": "item-list",
  "component": {
    "List": {
      "direction": "vertical",
      "children": {
        "template": {
          "dataBinding": "/items",
          "componentId": "list-item-template"
        }
      }
    }
  }
}
```

Static list: use `"explicitList"` instead of `"template"`.
`direction`: `vertical` | `horizontal`

**Tabs** — tabbed layout

```json
{
  "id": "tabs-1",
  "component": {
    "Tabs": {
      "tabs": [
        {
          "title": "Overview",
          "componentId": "tab-overview"
        },
        {
          "title": "Details",
          "componentId": "tab-details"
        }
      ]
    }
  }
}
```

**Modal** — overlay dialog

```json
{
  "id": "modal-1",
  "component": {
    "Modal": {
      "entryPoint": "open-btn",
      "content": "modal-body"
    }
  }
}
```

**Divider**

```json
{
  "id": "div-1",
  "component": {
    "Divider": {
      "direction": "horizontal"
    }
  }
}
```

`direction`: `horizontal` | `vertical`

---

#### Display Components

**Text** — primary text display; supports Markdown

```json
{
  "id": "title-1",
  "component": {
    "Text": {
      "content": {
        "literalString": "Hello, world!"
      },
      "usageHint": "h2",
      "enableMarkdown": true
    }
  }
}
```

`usageHint`: `h1` | `h2` | `h3` | `h4` | `h5` | `body` | `caption`

**Image**

```json
{
  "id": "img-1",
  "component": {
    "Image": {
      "url": {
        "literalString": "https://example.com/photo.jpg"
      },
      "altText": {
        "literalString": "A scenic view"
      },
      "fit": "cover",
      "sizeHint": "mediumFeature"
    }
  }
}
```

`fit`: `contain` | `cover` | `fill` | `none` | `scale-down`
`sizeHint`: `icon` | `avatar` | `smallFeature` | `mediumFeature` | `largeFeature` | `header`

**Icon** — Material Design icon

```json
{
  "id": "icon-check",
  "component": {
    "Icon": {
      "name": "check"
    }
  }
}
```

Common icon names: `check`, `close`, `search`, `settings`, `edit`, `delete`, `add`, `arrow_forward`, `home`, `star`,
`favorite`, `share`, `download`, `upload`, `refresh`, `info`, `warning`, `error`

**Video**

```json
{
  "id": "vid-1",
  "component": {
    "Video": {
      "url": {
        "literalString": "https://example.com/clip.mp4"
      }
    }
  }
}
```

**AudioPlayer**

```json
{
  "id": "audio-1",
  "component": {
    "AudioPlayer": {
      "url": {
        "literalString": "https://example.com/track.mp3"
      },
      "description": {
        "literalString": "Interview excerpt"
      }
    }
  }
}
```

---

#### Interactive Components

**Button**

```json
{
  "id": "submit-btn",
  "component": {
    "Button": {
      "label": {
        "literalString": "Submit"
      },
      "isPrimary": true,
      "action": {
        "name": "form_submitted",
        "context": {
          "userId": {
            "path": "/user/id"
          }
        }
      }
    }
  }
}
```

**TextField**

```json
{
  "id": "name-field",
  "component": {
    "TextField": {
      "label": {
        "literalString": "Full name"
      },
      "value": {
        "path": "/form/name"
      },
      "type": "shortText",
      "validationRegex": "^.{2,}$"
    }
  }
}
```

`type`: `shortText` | `longText` | `number` | `date` | `obscured`

**CheckBox**

```json
{
  "id": "agree-box",
  "component": {
    "CheckBox": {
      "label": {
        "literalString": "I agree to the terms"
      },
      "checked": {
        "path": "/form/agreed"
      }
    }
  }
}
```

**MultipleChoice**

```json
{
  "id": "color-picker",
  "component": {
    "MultipleChoice": {
      "label": {
        "literalString": "Favorite color"
      },
      "options": [
        {
          "label": "Red",
          "value": "red"
        },
        {
          "label": "Blue",
          "value": "blue"
        }
      ],
      "selectedValues": {
        "path": "/form/colors"
      },
      "variant": "chip",
      "filterable": false
    }
  }
}
```

`variant`: `checkbox` | `chip`

**Slider**

```json
{
  "id": "volume-slider",
  "component": {
    "Slider": {
      "label": {
        "literalString": "Volume"
      },
      "value": {
        "path": "/settings/volume"
      },
      "min": 0,
      "max": 100
    }
  }
}
```

**DateTimeInput**

```json
{
  "id": "dob-input",
  "component": {
    "DateTimeInput": {
      "label": {
        "literalString": "Date of birth"
      },
      "value": {
        "path": "/form/dob"
      },
      "enableDate": true,
      "enableTime": false
    }
  }
}
```

---

## Phase 4: Data Binding (BoundValue)

Every component property that accepts a `BoundValue` can be set in three ways:

| Pattern        | When to use                      | Example                                              |
|----------------|----------------------------------|------------------------------------------------------|
| Literal only   | Static, never changes            | `{ "literalString": "Hello" }`                       |
| Path only      | Fully dynamic from data model    | `{ "path": "/user/name" }`                           |
| Path + literal | Dynamic but has a useful default | `{ "path": "/user/name", "literalString": "Guest" }` |

Use `literalString`, `literalNumber`, or `literalBoolean` depending on the property's type.

---

## Phase 5: dataModelUpdate

Use when component properties reference data model paths:

```json
{
  "dataModelUpdate": {
    "surfaceId": "results_panel",
    "path": "/",
    "contents": [
      {
        "key": "userName",
        "valueString": "Alice"
      },
      {
        "key": "score",
        "valueNumber": 42
      },
      {
        "key": "isVerified",
        "valueBoolean": true
      },
      {
        "key": "address",
        "valueMap": [
          {
            "key": "city",
            "valueString": "London"
          },
          {
            "key": "zip",
            "valueString": "EC1A"
          }
        ]
      }
    ]
  }
}
```

- Set `"path": "/"` to replace the whole model; set a sub-path (e.g., `"/user"`) to patch only that branch.
- Each entry has exactly one `value*` field: `valueString`, `valueNumber`, `valueBoolean`, or `valueMap`.

---

## Phase 6: beginRendering

Emit this **after** all `surfaceUpdate` and `dataModelUpdate` messages:

```json
{
  "beginRendering": {
    "surfaceId": "results_panel",
    "root": "col-root",
    "catalogId": "https://a2ui.org/specification/v0_8/standard_catalog_definition.json"
  }
}
```

- `root` must match an `id` from the preceding `surfaceUpdate`.
- Omit `catalogId` to let the client default to the standard catalog.
- Optionally include `"styles": { "primaryColor": "#0057FF", "font": "Roboto" }`.

---

## Phase 7: Complete Example

A results card with a dynamic title, image, and action button.

First, design the three logical A2UI messages as you normally would:

1. `dataModelUpdate` — seed `title`, `imageUrl`, `itemId`
2. `surfaceUpdate` — define `root-col`, `hero-img`, `title-text`, `action-row`, `learn-btn`
3. `beginRendering` — point to `root-col`

Then flatten **each message independently** using `flatten_json` (separator `_`) and pass the resulting flat
dict to the tool call. Example flat dict for the `dataModelUpdate` message:

{"dataModelUpdate_surfaceId": "result_card",
"dataModelUpdate_path": "/",
"dataModelUpdate_contents_0_key": "title",
"dataModelUpdate_contents_0_valueString": "Eiffel Tower",
"dataModelUpdate_contents_1_key": "imageUrl",
"dataModelUpdate_contents_1_valueString": "https://example.com/eiffel.jpg",
"dataModelUpdate_contents_2_key": "itemId",
"dataModelUpdate_contents_2_valueString": "place-001"}

---

## Output Format

**Do not return raw JSONL or nested JSON directly.** Instead:

1. Produce a **flat key-value dictionary** for each A2UI message using the same flattening rules as the
   `flatten_json` Python package (default separator `_`).
2. Pass each flat dictionary individually to the downstream `tool_call` that reconstructs the full JSON.
3. **Return the final JSON produced by the tool call** — not the flat dict. The flat dict is only an
   intermediate input to the tool; the tool's output (the reconstructed JSON) is what you surface to the user.

Rules for building the flat dict:

- Flatten **one A2UI message per tool call** — do not merge multiple messages into a single flat dict.
- Use `_` as the separator between nesting levels (e.g., `surfaceUpdate_surfaceId`).
- Array elements are indexed numerically starting at `0`
  (e.g., `surfaceUpdate_components_0_id`, `surfaceUpdate_components_1_id`).
- All values must be scalars — strings, numbers, or booleans. No nested objects or arrays as values.
- Emit the tool calls in the correct A2UI message order:
    1. `dataModelUpdate` (if dynamic data exists)
    2. `surfaceUpdate`
    3. `beginRendering`

Example flat dict passed **into** the tool for a minimal `beginRendering`:

{"beginRendering_surfaceId": "result_card",
"beginRendering_root": "root-col"}

The tool reconstructs this back to `{"beginRendering": {"surfaceId": "result_card", "root": "root-col"}}`.
**That reconstructed JSON is what you return.**

---

## Quality Checklist

Before outputting the final JSONL, verify:

- [ ] Every `id` referenced in `children`, `child`, `root`, `entryPoint`, `content`, or `componentId` exists as a
  component `id` in the same `surfaceUpdate`.
- [ ] Each component object has **exactly one** type key inside `"component": {}`.
- [ ] `weight` is only set on direct children of `Row` or `Column`.
- [ ] Every data path used in a `BoundValue` (e.g., `"/user/name"`) is populated by a `dataModelUpdate` before
  `beginRendering`.
- [ ] `beginRendering` comes **last** in the JSONL stream for the initial render.
- [ ] Each JSONL line is a single, valid JSON object — no trailing commas, no multi-line JSON across lines.
- [ ] A new surface uses a `surfaceId` that has never been used before in the session.
- [ ] Interactive components (`Button`, `CheckBox`, `TextField`, etc.) have meaningful `action.name` strings that the
  server can route.
