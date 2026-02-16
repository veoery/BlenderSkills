#!/bin/bash
# Example: ANALYSE mode — Inspect and render an existing .blend file.
#
# Demonstrates the analysis workflow:
# 1. Run inspect_blend.py to get scene structure (JSON)
# 2. Run render_blend.py to generate 4-view renders
#
# Usage:
#   chmod +x .claude/skills/blender_full/examples/inspect_and_render.sh
#   .claude/skills/blender_full/examples/inspect_and_render.sh /path/to/file.blend

set -e

if [ -z "$1" ]; then
    echo "Usage: $0 <blend_file_path>"
    exit 1
fi

BLEND_FILE="$1"
SKILL_DIR=".claude/skills/blender_full"
OUTPUT_DIR="outputs/analyse_$(date +%Y%m%d_%H%M%S)"

echo "=== Inspecting: $BLEND_FILE ==="
echo ""

# Step 1: Inspect scene structure
echo "--- Scene Structure ---"
python "$SKILL_DIR/helpers/inspect_blend.py" "$BLEND_FILE" --detail summary
echo ""

# Step 2: Render 4-view
echo "--- Rendering 4 views ---"
python "$SKILL_DIR/helpers/render_blend.py" "$BLEND_FILE" "$OUTPUT_DIR" --turntable
echo ""

echo "=== Done ==="
echo "Renders saved to: $OUTPUT_DIR/renders/"
echo "Grid: $OUTPUT_DIR/renders/grid_4view.png"
echo "GIF:  $OUTPUT_DIR/renders/turntable.gif"