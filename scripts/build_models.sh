#!/usr/bin/env bash
# Usage, from the project folder:  BLENDER="/path/to/blender" scripts/build_models.sh catedral tarascas …
# Landmarks modelled from photographs come from blender_landmarks.py, the rest (acueducto, stadiums…) from blender_base.py.
set -e
: "${BLENDER:=blender}"
OLD=" acueducto villalongin estadio_morelos estadio_vc planetario "
for k in "$@"; do
  s=blender_landmarks; [[ "$OLD" == *" $k "* ]] && s=blender_base
  "$BLENDER" -b --factory-startup -P "scripts/$s.py" -- "$k" 2>&1 | grep -E "tris|Error|line " | grep -v HIPEW
done
