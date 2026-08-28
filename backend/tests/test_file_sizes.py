"""The file-size ceiling, enforced.

Good intentions do not hold a codebase small - a neighbouring project's
main.py reached 2652 lines one reasonable commit at a time.  A failing test
does hold it, so this is a test rather than a style note.

Comments and blank lines are not counted.  Long explanatory comments are the
point of this codebase; a rule that punished them would be gamed.
"""

import ast
from pathlib import Path

import pytest

from tests.conftest import BACKEND_ROOT

APP = BACKEND_ROOT / "app"

# Most specific prefix wins.
CEILINGS: dict[str, int] = {
    "app/models": 180,
    "app/routers": 150,
    "app/addons/builtin": 220,
    "app": 200,
}

EXEMPT_MARKER = "size-exempt:"
MAX_EXEMPTIONS = 3


def _code_lines(path: Path) -> int:
    """Lines that are neither blank, nor a comment, nor a bare docstring."""
    text = path.read_text(encoding="utf-8")
    docstring_lines: set[int] = set()
    try:
        tree = ast.parse(text)
    except SyntaxError:  # pragma: no cover - a parse failure is its own bug
        tree = None
    if tree is not None:
        for node in ast.walk(tree):
            if not isinstance(node, ast.Expr) or not isinstance(node.value, ast.Constant):
                continue
            if isinstance(node.value.value, str) and node.end_lineno:
                docstring_lines.update(range(node.lineno, node.end_lineno + 1))
    count = 0
    for number, line in enumerate(text.splitlines(), start=1):
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or number in docstring_lines:
            continue
        count += 1
    return count


def _ceiling(relative: str) -> int:
    match = max(
        (prefix for prefix in CEILINGS if relative.startswith(prefix)), key=len, default="app"
    )
    return CEILINGS[match]


def _python_files() -> list[Path]:
    return sorted(p for p in APP.rglob("*.py") if "__pycache__" not in p.parts)


@pytest.mark.parametrize("path", _python_files(), ids=lambda p: str(p.relative_to(BACKEND_ROOT)))
def test_file_is_under_its_ceiling(path: Path):
    relative = str(path.relative_to(BACKEND_ROOT))
    if EXEMPT_MARKER in path.read_text(encoding="utf-8")[:400]:
        pytest.skip(f"{relative} carries a size-exempt marker")
    limit = _ceiling(relative)
    actual = _code_lines(path)
    assert actual <= limit, (
        f"{relative} has {actual} code lines, ceiling is {limit}. "
        "Split it, or add a `# size-exempt: <reason>` marker near the top."
    )


def test_exemptions_have_not_accumulated():
    """An escape hatch nobody counts stops being an escape hatch."""
    exempt = [
        str(p.relative_to(BACKEND_ROOT))
        for p in _python_files()
        if EXEMPT_MARKER in p.read_text(encoding="utf-8")[:400]
    ]
    assert len(exempt) <= MAX_EXEMPTIONS, f"too many size exemptions: {exempt}"
