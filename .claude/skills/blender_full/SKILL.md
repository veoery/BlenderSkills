---
name: blender-full
description: Read, create, edit, analyse, or interact with Blender files (.blend) using flexible multi-modal inputs (text, images, .blend files)
version: 1.0.0
---

# Blender Full Skill

A unified skill for all Blender interactions. Handles creation, editing, analysis, and rendering of 3D scenes through an iterative ReAct loop with visual self-correction.

**When to use**: Any request involving Blender files, 3D models, .blend files, or 3D visualization — whether creating, editing, inspecting, or rendering.

## Input Classification

Before doing anything, classify what the user provided. Do NOT presuppose intent — let the inputs determine the mode.

### Decision Tree

```
What did the user provide?
│
├── Text only (no .blend, no images)
│   └── MODE: CREATE — Generate a new 3D scene from scratch
│
├── .blend file only (no text, no images)
│   └── MODE: ANALYSE — Inspect structure + render the scene
│
├── .blend file + text
│   └── Does the text describe changes to make?
│       ├── YES → MODE: EDIT — Modify the existing scene
│       └── NO (question/analysis request) → MODE: ANALYSE with targeted query
│
├── Images only (no .blend, no text)
│   └── MODE: ANALYSE-IMAGE — Describe what's in the image(s)
│
├── Text + images (no .blend)
│   └── MODE: CREATE-WITH-REF — Generate scene using images as style/shape reference
│
├── .blend file + images
│   └── MODE: EDIT-TO-MATCH — Edit the scene to match reference images
│
├── .blend file + text + images
│   └── MODE: EDIT-WITH-REF — Edit scene using text instructions + image references
│
└── Multiple .blend files
    └── MODE: COMPARE or MERGE — Analyse differences or combine scenes
```

### Mode Summary

| Mode | Inputs | Action |
|------|--------|--------|
| CREATE | text | Build new scene from scratch |
| CREATE-WITH-REF | text + images | Build new scene, using images as reference |
| EDIT | .blend + text | Modify existing scene per instructions |
| EDIT-TO-MATCH | .blend + images | Edit scene to resemble reference images |
| EDIT-WITH-REF | .blend + text + images | Edit scene using both text and image guidance |
| ANALYSE | .blend (+ optional text) | Inspect structure, render views, answer questions |
| ANALYSE-IMAGE | images | Describe/discuss the provided images |
| COMPARE | multiple .blend | Compare scenes side-by-side |

---

## Mode: CREATE

**Inputs**: Text description only
**Goal**: Generate a new 3D scene from scratch

This follows the same ReAct loop as the `blender` skill.

### Workflow

#### Phase 1: Understand Request
1. Parse requirements: object type, style, materials, scale, details
2. Ask clarifications if vague (style? size? material?)
3. Plan approach: which primitives, modifiers, materials

#### Phase 2: Write Script
**Iteration 1**: Use Write tool to create `$session_dir/script.py`
**Iteration 2+**: Use Edit tool on the global script

Structure:
```python
import bpy
import math

# 1. Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# 2. Create objects
# 3. Apply materials
# 4. Add modifiers

# 5. ALWAYS save
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)
```

**Critical rules**:
- Clear scene first
- Use descriptive object names
- End with save operation
- Don't import bpy/math/os (auto-injected)

#### Phase 3: Execute
```bash
mkdir -p "$session_dir/iteration_XX"
cp "$session_dir/script.py" "$session_dir/iteration_XX/script.py"

BLENDER_PATH="/Applications/Blender.app/Contents/MacOS/Blender" \
python .claude/skills/blender_full/helpers/execute_blender.py \
    "$session_dir/iteration_XX/script.py" \
    "$session_dir/iteration_XX"
```

#### Phase 4: Critique
View ALL 4 renders using the Read tool. Score 0-10 using the evaluation rubric (see Critique section below).

#### Phase 5: Iterate or Present
- Score >= 8 OR iteration >= 5 → Present
- Otherwise → Edit script, re-execute, re-critique

---

## Mode: CREATE-WITH-REF

**Inputs**: Text description + reference images
**Goal**: Generate a new scene that matches the style/shape shown in images

### Workflow

Same as CREATE, but:
1. **Phase 1**: View reference images with Read tool before planning. Note style, colors, proportions, details
2. **Phase 2**: Write script informed by what you see in the references
3. **Phase 4**: Critique against BOTH the text description AND the reference images

**Key**: Reference images are guidance, not exact targets. The text description takes priority for what to build; images inform how it should look.

---

## Mode: EDIT

**Inputs**: .blend file + text instructions
**Goal**: Modify an existing scene according to instructions

### Workflow

#### Phase 1: Inspect the Scene
Run the inspector to understand what's in the scene:
```bash
BLENDER_PATH="/Applications/Blender.app/Contents/MacOS/Blender" \
python .claude/skills/blender_full/helpers/inspect_blend.py \
    "/path/to/input.blend"
```

Then render the current state:
```bash
BLENDER_PATH="/Applications/Blender.app/Contents/MacOS/Blender" \
python .claude/skills/blender_full/helpers/render_blend.py \
    "/path/to/input.blend" \
    "$session_dir/before"
```

View the renders to understand the starting state.

#### Phase 2: Plan Edits
Based on the inspection report and renders:
- What objects need to change?
- What needs to be added/removed?
- What materials/lighting need adjustment?
- Map user instructions to specific Blender operations

#### Phase 3: Write Edit Script
**Iteration 1**: Write to `$session_dir/script.py`
**Iteration 2+**: Edit the global script

Structure:
```python
import bpy
import math

# Load existing scene (BLEND_FILE_PATH is auto-injected)
bpy.ops.wm.open_mainfile(filepath=BLEND_FILE_PATH)

# === YOUR EDITS HERE ===
# Modify objects, materials, lighting, etc.
# Use exact object names from the inspection report

# === END EDITS ===

# Save modified scene (OUTPUT_BLEND_PATH is auto-injected)
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)
```

**Critical rules**:
- ALWAYS start with `bpy.ops.wm.open_mainfile(filepath=BLEND_FILE_PATH)`
- DO NOT clear the scene (you're editing, not creating)
- Use exact object names from inspection (case-sensitive)
- ALWAYS end with save
- Use radians for rotation (`math.radians(degrees)`)

#### Phase 4: Execute
```bash
mkdir -p "$session_dir/iteration_XX"
cp "$session_dir/script.py" "$session_dir/iteration_XX/script.py"

BLENDER_PATH="/Applications/Blender.app/Contents/MacOS/Blender" \
python .claude/skills/blender_full/helpers/execute_blender_edit.py \
    "$session_dir/iteration_XX/script.py" \
    "/path/to/input.blend" \
    "$session_dir/iteration_XX"
```

#### Phase 5: Critique
View renders. Compare to:
1. The "before" renders (did the edit work?)
2. The user's text instructions (does it match what they asked?)
Score 0-10.

#### Phase 6: Iterate or Present
Same decision tree as CREATE.

---

## Mode: EDIT-TO-MATCH

**Inputs**: .blend file + reference images (no text)
**Goal**: Edit the scene to visually match the reference images

### Workflow

1. **Inspect** the .blend (structure + render)
2. **View** reference images
3. **Compare**: What's different between current state and reference?
4. **Plan** specific edits to close the gap
5. **Write + Execute + Critique** (compare renders to reference images)
6. **Iterate** until renders closely match references

**Critique focus**: Visual similarity to reference images. Compare camera angle, object positions, colors, lighting, proportions.

---

## Mode: EDIT-WITH-REF

**Inputs**: .blend file + text instructions + reference images
**Goal**: Edit scene using both text instructions and image guidance

### Workflow

Combines EDIT and EDIT-TO-MATCH:
1. **Inspect** the .blend
2. **View** reference images
3. **Plan** edits from text instructions, informed by image references
4. **Write + Execute + Critique** against both text and images
5. **Iterate**

---

## Mode: ANALYSE

**Inputs**: .blend file (+ optional text question)
**Goal**: Understand and describe the scene; render it for the user

### Workflow

#### Step 1: Inspect Structure
```bash
BLENDER_PATH="/Applications/Blender.app/Contents/MacOS/Blender" \
python .claude/skills/blender_full/helpers/inspect_blend.py \
    "/path/to/file.blend"
```

This outputs a JSON report with:
- Scene settings (render engine, resolution, frame range)
- Object counts by type
- Full object details (location, rotation, scale, mesh stats, materials, modifiers, shape keys)
- Material properties (base color, metallic, roughness, etc.)
- Collection hierarchy

#### Step 2: Render Views
**Default rendering** (4-view: front/top/side/iso):
```bash
BLENDER_PATH="/Applications/Blender.app/Contents/MacOS/Blender" \
python .claude/skills/blender_full/helpers/render_blend.py \
    "/path/to/file.blend" \
    "$session_dir/renders"
```

**Using scene's own cameras**:
```bash
python .claude/skills/blender_full/helpers/render_blend.py \
    "/path/to/file.blend" \
    "$session_dir/renders" \
    --mode cameras
```

**Specific cameras**:
```bash
python .claude/skills/blender_full/helpers/render_blend.py \
    "/path/to/file.blend" \
    "$session_dir/renders" \
    --mode cameras --cameras "Camera1,Camera2"
```

**With turntable GIF**:
```bash
python .claude/skills/blender_full/helpers/render_blend.py \
    "/path/to/file.blend" \
    "$session_dir/renders" \
    --turntable
```

#### Step 3: Present
1. Show the rendered views (use Read tool)
2. Summarize the scene structure from the inspection report
3. If user asked a specific question, answer it based on the data

**Respond with**:
- Scene overview (object count, types, complexity)
- Key objects and their properties
- Materials used
- Lighting setup
- Any notable features (modifiers, constraints, shape keys)

---

## Mode: ANALYSE-IMAGE

**Inputs**: Images only (no .blend)
**Goal**: Describe or discuss the images

Simply view the images with the Read tool and describe what you see. If the user seems to want a 3D model based on the image, ask whether they'd like you to create one (→ switches to CREATE-WITH-REF).

---

## Mode: COMPARE

**Inputs**: Multiple .blend files
**Goal**: Compare scenes side-by-side

### Workflow

1. **Inspect** each .blend file
2. **Render** each with the same camera setup
3. **Compare**: List differences in objects, materials, lighting, structure
4. **Present** side-by-side renders and a diff report

---

## Session Management

### New Session
```bash
timestamp=$(date +%Y%m%d_%H%M%S)
session_dir="outputs/${timestamp}"
mkdir -p "$session_dir"
touch "$session_dir/prompt.txt" "$session_dir/critique.log"
echo "User prompt: [full user request]" > "$session_dir/prompt.txt"
echo "Mode: [CREATE|EDIT|ANALYSE|...]" >> "$session_dir/prompt.txt"
echo "Inputs: [list of input files]" >> "$session_dir/prompt.txt"
```

### Continue Existing Session
When user adds follow-up instructions in the same conversation:
```bash
# DO NOT create new session
echo "" >> "$session_dir/prompt.txt"
echo "Additional request: [new instruction]" >> "$session_dir/prompt.txt"
# Continue with next iteration number
```

### Session vs New Session
**Continue** when: user refines, adds to, or modifies the current work
**New session** when: user starts a completely unrelated model/task

### Output Structure
```
outputs/TIMESTAMP/
├── prompt.txt                 # All user requests
├── critique.log               # All scores and feedback
├── script.py                  # Global script (edited across iterations)
├── before/                    # (EDIT modes only) Renders of original state
│   └── renders/
│       ├── view_front.png
│       └── ...
├── iteration_01/
│   ├── script.py              # Snapshot at iteration 1
│   ├── model.blend
│   ├── full_script.py
│   ├── blender.log
│   └── renders/
│       ├── view_front.png
│       ├── view_top.png
│       ├── view_side.png
│       ├── view_iso.png
│       ├── grid_4view.png
│       └── turntable.gif
├── iteration_02/              # If refined
│   └── ...
└── final/
    └── model.blend            # If passed
```

---

## Critique Rubric

Use this rubric for ALL modes that involve generating/editing 3D content.

### Evaluation Criteria (score each 0-2)

**1. Accuracy (0-2)**: Does the result match the request/reference?
**2. Geometry & Proportions (0-2)**: Realistic dimensions, parts fit together?
**3. Materials & Appearance (0-2)**: Correct colors, surface finish?
**4. Completeness (0-2)**: All components present, nothing missing?
**5. Quality (0-2)**: Clean geometry, proper shading, no artifacts?

**Total: 0-10**

### Logging
```bash
cat >> "$session_dir/critique.log" << EOF

=== Iteration XX - Score: X/10 ===
Accuracy: X/2
Geometry: X/2
Materials: X/2
Completeness: X/2
Quality: X/2

Issues:
- [issue 1]
- [issue 2]

Action: [iterate/present]
EOF
```

### Decision
- **8-10**: Present to user
- **5-7 and iteration < 3**: Iterate (fix 1-2 issues)
- **5-7 and iteration >= 3**: Present (good enough)
- **0-4 and iteration < 5**: Iterate (significant fixes)
- **0-4 and iteration >= 5**: Present with limitations explained

---

## Blender Python API Essentials

### Scene Setup (CREATE mode)
```python
import bpy
import math

# Clear scene
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

# Save (OUTPUT_BLEND_PATH is auto-injected)
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)
```

### Loading Existing Scene (EDIT modes)
```python
import bpy
import math

# Load existing (BLEND_FILE_PATH is auto-injected)
bpy.ops.wm.open_mainfile(filepath=BLEND_FILE_PATH)

# DO NOT clear scene — you're editing

# Save modified (OUTPUT_BLEND_PATH is auto-injected)
bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)
```

### Primitives
```python
bpy.ops.mesh.primitive_cube_add(size=2.0, location=(0, 0, 0))
bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, location=(0, 0, 0))
bpy.ops.mesh.primitive_cylinder_add(radius=1.0, depth=2.0, location=(0, 0, 0))
bpy.ops.mesh.primitive_cone_add(radius1=1.0, depth=2.0, location=(0, 0, 0))
bpy.ops.mesh.primitive_torus_add(major_radius=1.0, minor_radius=0.25)
obj = bpy.context.active_object
obj.name = "MyObject"
```

### Transforms
```python
obj.location = (x, y, z)
obj.rotation_euler = (math.radians(45), 0, 0)  # radians!
obj.scale = (1.5, 1.0, 2.0)
```

### Materials
```python
mat = bpy.data.materials.new(name="MyMat")
mat.use_nodes = True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.8, 0.2, 0.1, 1.0)  # RGBA
bsdf.inputs["Metallic"].default_value = 0.9
bsdf.inputs["Roughness"].default_value = 0.2
obj.data.materials.append(mat)
```

### Modifiers
```python
# Subdivision
mod = obj.modifiers.new(name="Subsurf", type='SUBSURF')
mod.levels = 2

# Bevel
mod = obj.modifiers.new(name="Bevel", type='BEVEL')
mod.width = 0.1
mod.segments = 4

# Boolean
mod = base.modifiers.new(name="Boolean", type='BOOLEAN')
mod.operation = 'DIFFERENCE'
mod.object = cutter
```

### Accessing Existing Objects (EDIT modes)
```python
# By name (from inspection report)
obj = bpy.data.objects["ObjectName"]

# All objects of a type
cameras = [o for o in bpy.data.objects if o.type == 'CAMERA']
lights = [o for o in bpy.data.objects if o.type == 'LIGHT']
meshes = [o for o in bpy.data.objects if o.type == 'MESH']

# Shape keys
if obj.data.shape_keys:
    key = obj.data.shape_keys
    key.key_blocks["ShapeKeyName"].value = 5.0
```

### Scale Guidelines
Blender units = meters:
- Small (cup, book): 0.1-0.5
- Medium (chair, table): 0.5-2.0
- Large (car, door): 2.0-5.0

---

## Common Edit Patterns

### Moving Objects
```python
obj = bpy.data.objects["Table"]
obj.location = (2.0, 0.0, 0.0)
```

### Changing Materials
```python
obj = bpy.data.objects["Chair"]
mat = obj.data.materials[0]
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value = (0.3, 0.15, 0.05, 1.0)  # Dark wood
```

### Adjusting Lighting
```python
light = bpy.data.objects["PointLight"]
light.data.energy = 500
light.data.color = (1.0, 0.9, 0.8)
light.location = (3.0, -2.0, 4.0)
```

### Adding Objects to Existing Scene
```python
bpy.ops.wm.open_mainfile(filepath=BLEND_FILE_PATH)

# Add new object — DO NOT clear existing ones
bpy.ops.mesh.primitive_cube_add(size=1, location=(2, 0, 0))
new_obj = bpy.context.active_object
new_obj.name = "NewShelf"

bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)
```

### Deleting Specific Objects
```python
obj = bpy.data.objects["OldObject"]
bpy.data.objects.remove(obj, do_unlink=True)
```

### Duplicating Objects
```python
src = bpy.data.objects["Chair"]
new_obj = src.copy()
new_obj.data = src.data.copy()
bpy.context.collection.objects.link(new_obj)
new_obj.name = "Chair.Copy"
new_obj.location = (3, 0, 0)
```

---

## Troubleshooting

**"Blender executable not found"**
- Set BLENDER_PATH: `export BLENDER_PATH="/Applications/Blender.app/Contents/MacOS/Blender"`

**"Script had errors" + Traceback**
- Read the traceback, fix the error, re-execute

**"Blender execution timed out"**
- Simplify: reduce subdivisions, fewer objects, simpler operations

**"No renders generated"**
- Missing save operation — add `bpy.ops.wm.save_as_mainfile(filepath=OUTPUT_BLEND_PATH)`

**"Object 'X' not found"** (EDIT modes)
- Check exact name (case-sensitive) from inspection report
- Debug: add `print([obj.name for obj in bpy.data.objects])` to script

**Renders look wrong but no errors**
- Materials not applied: check `obj.data.materials.append(mat)`
- Objects misplaced: verify coordinates
- Scale issues: check dimensions

---

## Iteration Strategy

**Iteration 1**: Basic structure with rough proportions
- Focus: Get overall form right
- Materials: Simple colors

**Iteration 2**: Refine proportions and add details
- Focus: Fix scale issues, add missing parts
- Materials: Adjust metallic/roughness

**Iteration 3**: Polish and finalize
- Focus: Fine-tune, add modifiers
- Materials: Final adjustments

**Iterations 4-5**: Edge cases only

---

## Tips

1. **Start simple**: Basic primitives first, detail in iterations
2. **Inspect before editing**: Always run inspect_blend.py + render_blend.py before writing edit scripts
3. **One material per object**: Don't reuse materials
4. **Check all views**: Front may look good, top may reveal issues
5. **Name everything**: `obj.name = "TableTop"` helps debugging
6. **Use exact names**: In EDIT modes, use names from the inspection report
7. **Don't over-engineer**: Match what the user asked, nothing more
8. **Trust the renders**: Visual feedback > code intuition
9. **Log everything**: Prompt, critique, iterations
10. **Remember the session**: User might add follow-ups!

---

## Helper Reference

| Helper | Purpose | Used in modes |
|--------|---------|---------------|
| `execute_blender.py` | Create from scratch + 4-view render | CREATE, CREATE-WITH-REF |
| `execute_blender_edit.py` | Edit .blend + auto render | EDIT, EDIT-TO-MATCH, EDIT-WITH-REF |
| `render_blend.py` | Render existing .blend (configurable) | ANALYSE, COMPARE |
| `inspect_blend.py` | Scene structure report (JSON) | ANALYSE, EDIT*, COMPARE |
| `renderer.py` | Post-processing (grid, GIF) | (used internally) |
| `render_template.py` | Render code injected into scripts | (used internally) |

---

## Examples

See the `examples/` directory:
- `create_table.py` — CREATE mode: furniture from scratch
- `edit_scene.py` — EDIT mode: modify an existing scene
- `inspect_and_render.sh` — ANALYSE mode: inspect + render a .blend

---

Remember: This skill handles ANY Blender interaction. Classify the user's inputs first, pick the right mode, then follow the corresponding workflow. The ReAct loop (write → execute → critique → iterate) applies to all generation/editing modes. For analysis modes, inspect + render + present.