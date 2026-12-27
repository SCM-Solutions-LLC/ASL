#!/usr/bin/env bash
# Separate venv for the Qwen3-TTS channel voice, so the pinned Kokoro venv (.venv) is left untouched.
# qwen-tts 0.1.1 is Apache-2.0; the Qwen3-TTS-12Hz-1.7B-Base weights (Apache-2.0) download from
# huggingface.co on the first `npm run tts:qwen`.
set -euo pipefail
cd "$(dirname "$0")/.."
python3.12 -m venv .venv-qwen
.venv-qwen/bin/pip install --quiet "qwen-tts==0.1.1" numpy
.venv-qwen/bin/python -I tools/tts.py --self-test
echo "setup:qwen ok"
