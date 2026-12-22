"""Every module imports the way an installed lowerhouse does: from src/ only, not from the repo root.

pytest puts the repo root on sys.path, so an import like ``from src.lowerhouse...`` passes here but fails for every
project that installs lowerhouse (0.2.0 shipped one in mixins/extendable.py). This runs the imports in a separate,
isolated Python whose path holds src/ only.
"""
import subprocess
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / 'src'


def test_every_module_imports_from_src_only(tmp_path):
    modules = sorted('.'.join(p.relative_to(SRC).with_suffix('').parts).removesuffix('.__init__')
                     for p in (SRC / 'lowerhouse').rglob('*.py'))
    script = f'import sys; sys.path.insert(0, {str(SRC)!r})\n' + '\n'.join(f'import {m}' for m in modules)
    result = subprocess.run([sys.executable, '-I', '-c', script], cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
