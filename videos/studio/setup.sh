#!/bin/bash
# Installs what make.py needs in a fresh workspace. Safe to run again.
set -e; cd "$(dirname "$0")"; mkdir -p model
pip install --break-system-packages -q "sherpa-onnx==1.12.40" "sherpa-onnx-core==1.12.40" soundfile numpy playwright
R=https://github.com/k2-fsa/sherpa-onnx/releases/download
[ -d model/kokoro-multi-lang-v1_0 ] || curl -fsSL --retry 3 $R/tts-models/kokoro-multi-lang-v1_0.tar.bz2 | tar xj -C model
ls -d model/sherpa-onnx-whisper* >/dev/null 2>&1 || curl -fsSL --retry 3 $R/asr-models/sherpa-onnx-whisper-base.en.tar.bz2 | tar xj -C model
command -v google-chrome >/dev/null || echo "WARNING: google-chrome is missing"; command -v ffmpeg >/dev/null || echo "WARNING: ffmpeg is missing"
fc-list | grep -qi "Inter Display" || echo "WARNING: the Inter fonts are missing; text will look different"
echo ready
