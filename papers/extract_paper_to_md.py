#!/usr/bin/env python3
"""PDF -> Markdown entry point for the papers/ workflow.

The canonical extractor lives in scripts/extract_paper_to_md.py so runtime
dependencies and tests stay in one place. This wrapper keeps the papers/
workflow self-contained for future agents.
"""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from scripts.extract_paper_to_md import main  # noqa: E402

if __name__ == "__main__":
    main()
