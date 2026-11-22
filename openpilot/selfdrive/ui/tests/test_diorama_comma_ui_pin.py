"""
The Diorama app draws the comma 4's prediction as this display does, held to it by a parity test run against copies of
the display's renderer files (diorama_repo/sim/comma_ui_parity.py, its PINNED: each file's path here and sha256). When
one of these files changes, the app's drawing has to be ported again and the copies moved; this fails until they are.
"""
import ast
import hashlib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[4]
PARITY = ROOT / 'diorama_repo/sim/comma_ui_parity.py'


def pinned() -> dict[str, str]:
  # read, not imported: the script needs numpy and stubs out openpilot
  for node in ast.parse(PARITY.read_text()).body:
    if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'PINNED' for t in node.targets):
      return ast.literal_eval(node.value)
  raise AssertionError(f'{PARITY} has no PINNED')


@pytest.mark.skipif(not PARITY.exists(), reason='diorama_repo is not checked out')
def test_diorama_draws_the_display_as_it_is():
  files = pinned()
  assert files, 'PINNED is empty'
  moved = [path for path, sha in files.items() if hashlib.sha256((ROOT / path).read_bytes()).hexdigest() != sha]
  fix = 'port the drawing to the app and move the copies (diorama: sim/commasim/vendor/README.md), then bump diorama_repo'
  assert not moved, f'{moved} changed since diorama vendored them: {fix}'
