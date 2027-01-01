#!/bin/sh
set -eu
PYTHON=${PYTHON:-$(command -v python3 || command -v python)}
"$PYTHON" -B -m unittest -q
