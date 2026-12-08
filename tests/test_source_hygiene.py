"""The package source contains no stray control characters.

LaTeX in a docstring is easy to corrupt without noticing: in a non-raw string,
or when the text passes through a shell that interprets escapes, ``\\alpha``
becomes BEL + ``lpha``, ``\\frac`` becomes form feed + ``rac`` and ``\\text``
becomes a tab + ``ext``.  Python still imports the file and the doctests still
pass, because none of the affected lines are executed - the damage only shows
up as garbled maths in ``help()`` and rendered documentation.  Two docstrings
shipped that way, so this checks the bytes directly.
"""

from __future__ import annotations

import re
from pathlib import Path

import pytest

import hiv_drc

PACKAGE = Path(hiv_drc.__file__).parent

# Everything below 0x20 except newline and carriage return.  Tabs are included:
# the codebase indents with spaces, so a tab in a .py file is a corrupted "\t".
CONTROL = re.compile(rb"[\x00-\x09\x0b\x0c\x0e-\x1f\x7f]")


@pytest.mark.parametrize(
    "path", sorted(PACKAGE.glob("*.py")), ids=lambda path: path.name
)
def test_no_control_characters(path: Path) -> None:
    offending = [
        (number, line.decode("utf-8", "replace"))
        for number, line in enumerate(path.read_bytes().splitlines(), start=1)
        if CONTROL.search(line)
    ]
    assert not offending, f"control characters in {path.name}: {offending}"
