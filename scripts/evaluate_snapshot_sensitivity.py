#!/usr/bin/env python3
"""Run holistic evaluation with an explicit dated generator snapshot label."""

import os
import runpy
import sys
from pathlib import Path

TARGET = Path(__file__).resolve().parent / "evaluate_holistic_gt_master.py"

if __name__ == "__main__":
    os.environ.setdefault("OPENCODE_MODEL_SNAPSHOT", "1214")
    sys.argv[0] = str(TARGET)
    runpy.run_path(str(TARGET), run_name="__main__")
