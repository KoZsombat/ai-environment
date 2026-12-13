#!/bin/sh
set -eu
PYTHON=${PYTHON:-python}
"$PYTHON" -m unittest -q
