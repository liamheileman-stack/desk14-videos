#!/bin/bash
# Installs the voice model. Then: ./make.sh ep04
set -e; cd "$(dirname "$0")"; mkdir -p build model
[ -d v ] || { python3 -m venv v; v/bin/pip -q install kokoro-onnx==0.4.9 soundfile numpy; }
for f in kokoro-v1.0.onnx voices-v1.0.bin; do [ -s model/$f ] || { curl -fsSL -o model/$f.part https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f; mv model/$f.part model/$f; }; done
