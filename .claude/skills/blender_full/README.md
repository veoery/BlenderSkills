# Blender Full Skill for Claude Code

A unified skill for all Blender interactions — create, edit, analyse, render, and compare 3D scenes. Handles any combination of inputs: text, images, and .blend files.

## Quick Start

### Setup (One Time)

1. **Install Blender**: Download from [blender.org](https://www.blender.org/download/) or `brew install blender` (macOS)

2. **Set environment variable**:
   ```bash
   export BLENDER_PATH="/Applications/Blender.app/Contents/MacOS/Blender"  # macOS
   # or
   export BLENDER_PATH="/usr/bin/blender"  # Linux
   ```

3. **Install dependencies**: `pip install pillow imageio`

### Usage

Just ask Claude naturally — the skill detects what you want from your inputs:

```
"Create a red cube"                           → Creates from scratch
"What's in this scene?" + file.blend          → Analyses the .blend
"Make the table blue" + file.blend            → Edits the scene
"Build something like this" + image.png       → Creates using image as reference
"Match this look" + file.blend + image.png    → Edits to match reference
```

## What Can It Do?

| You Provide | What Happens |
|-------------|-------------|
| Text only | Creates a new 3D scene from scratch |
| .blend file | Analyses structure + renders views |
| .blend + text | Edits the scene per your instructions |
| Images only | Describes what's in the images |
| Text + images | Creates scene using images as style reference |
| .blend + images | Edits scene to match reference images |
| .blend + text + images | Edits using both text and image guidance |
| Multiple .blend files | Compares scenes side-by-side |

## Features

- **Multi-modal input**: Text, images, .blend files — any combination
- **Auto mode detection**: No need to specify what you want — the skill figures it out
- **ReAct self-correction**: Iterates based on visual feedback (up to 5 times)
- **Scene inspection**: Full structural analysis of .blend files (objects, materials, lights, modifiers)
- **Flexible rendering**: 4-view default, scene cameras, or custom views
- **Session continuity**: Follow-up requests build on previous work
- **Full logging**: Every iteration tracked in prompt.txt and critique.log

## How It Works

### Creating (text → 3D)
```
You: "Create a modern coffee table"
  → Claude writes Blender Python script
  → Executes → 4-view renders (30-60s)
  → Self-critique (score 0-10)
  → If < 8/10: refines and repeats
  → Shows final result with score
```

### Editing (.blend + instructions → modified .blend)
```
You: "Make the chairs red" + room.blend
  → Claude inspects the .blend structure
  → Renders "before" state
  → Writes edit script targeting specific objects
  → Executes → renders "after" state
  → Compares to instructions, iterates if needed
```

### Analysing (.blend → report + renders)
```
You: "What's in this file?" + scene.blend
  → Claude inspects: objects, materials, lights, cameras
  → Renders 4-view or uses scene cameras
  → Shows renders + structural summary
```

## Output Structure

```
outputs/YYYYMMDD_HHMMSS/
├── prompt.txt              # All requests (initial + follow-ups)
├── critique.log            # Scores and feedback per iteration
├── script.py               # Global script (edited across iterations)
├── before/                 # (Edit modes) Original state renders
├── iteration_01/
│   ├── script.py           # Script snapshot
│   ├── model.blend
│   ├── blender.log
│   └── renders/
│       ├── grid_4view.png
│       └── turntable.gif
├── iteration_02/           # If refined
└── final/
    └── model.blend
```

## Helpers

| Script | Purpose |
|--------|---------|
| `execute_blender.py` | Create from scratch + render |
| `execute_blender_edit.py` | Edit existing .blend + render |
| `render_blend.py` | Render existing .blend (configurable) |
| `inspect_blend.py` | Scene structure report (JSON) |

## Limitations

- **Complexity**: Very complex models (100+ objects) may timeout
- **Textures**: Procedural materials only (no image textures)
- **Animation**: Static models only
- **Physics**: No simulation support

## Troubleshooting

**"Blender executable not found"** → Set `BLENDER_PATH` environment variable
**"No module named 'PIL'"** → `pip install pillow imageio`
**Timeout** → Simplify the request or reduce modifier complexity
**Object not found** → Check exact name from inspection output (case-sensitive)