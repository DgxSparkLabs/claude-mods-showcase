#!/bin/sh
# Hidden helper of the recording: edits the mod's source file, as a person would in an editor.
D=$(ps -eo args | grep -o -- '--plugin-dir [^ ]*18-memory-timers/mod' | head -1 | cut -d' ' -f2)
sed -i "s/^const COLOR = 'cyan'/const COLOR = 'magenta'/" "$D/hooks/register.tsx"
