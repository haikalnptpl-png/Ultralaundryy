"""tests/conftest.py — memastikan root proyek ada di sys.path.

Dengan begitu ``import database`` dan ``import app`` tetap bekerja saat pytest
dijalankan dari root proyek maupun langsung ke file di dalam ``tests/``.
"""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
