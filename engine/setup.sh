#!/usr/bin/env bash
# Installs what the weekly run needs on a fresh cloud machine. Safe to run again.
set -e
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
VENV=${TTS_VENV:-$HOME/cbx}
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
"$VENV/bin/python" -c "import chatterbox" 2>/dev/null || "$VENV/bin/pip" install -q chatterbox-tts "setuptools<81" Pillow
python3 -c "import PIL" 2>/dev/null || pip install -q Pillow
npx -y hyperframes@0.10.46 --version
echo "setup ok"
