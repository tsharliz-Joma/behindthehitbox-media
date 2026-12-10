#!/usr/bin/env bash
# Sets up the narration tools in ~/cbx (Python 3.11, Chatterbox voice cloning,
# a speech checker). Needs Hugging Face (huggingface.co and *.hf.co) allowed
# in the account's network settings; the models download on first use.
set -euo pipefail
command -v uv >/dev/null || pip install -q --break-system-packages uv
[ -x "$HOME/cbx/bin/python" ] || uv venv -q -p 3.11 "$HOME/cbx"
VIRTUAL_ENV="$HOME/cbx" uv pip install -q chatterbox-tts "setuptools<81" faster-whisper librosa soundfile
"$HOME/cbx/bin/python" -c "import chatterbox, faster_whisper; print('Voice tools ready')"
