#!/bin/sh
set -eu
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
"$PYTHON" -m py_compile app.py
