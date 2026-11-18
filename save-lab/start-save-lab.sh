#!/usr/bin/env sh
set -eu
cd "$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
exec python3 -c '
import os, sys
from pathlib import Path
from path_settings import load_paths
load_paths(Path.cwd(), os.environ)
python = os.environ.get("SAVE_LAB_PYTHON") or sys.executable
os.execvp(python, [python, "save_lab.py", "gui"])
'
