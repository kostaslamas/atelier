"""Tenant scoping must be structurally impossible to forget.

Every query is built in app/repositories/, where one base method applies the
tenant filter.  If a `select()` appears in a router or a service, there is a
code path that *can* forget - so the build fails here rather than leaking a
row in production.

The check parses the AST rather than grepping, so a `select()` mentioned in a
docstring or a comment is not a violation: this file exists to catch queries,
not sentences about queries.
"""

import ast
from pathlib import Path

from tests.conftest import BACKEND_ROOT

GUARDED = ("app/routers", "app/services", "app/addons")
HOME = "app/repositories"
QUERY_BUILDERS = frozenset({"select", "insert", "update", "delete", "text"})
ESCAPE = "raw-select-ok"


def _called_name(node: ast.Call) -> str | None:
    func = node.func
    if isinstance(func, ast.Name):
        return func.id
    if isinstance(func, ast.Attribute):
        return func.attr
    return None


def _offenders_in(path: Path) -> list[str]:
    source = path.read_text(encoding="utf-8")
    lines = source.splitlines()
    tree = ast.parse(source, filename=str(path))
    hits = []
    for node in ast.walk(tree):
        if not isinstance(node, ast.Call):
            continue
        name = _called_name(node)
        if name not in QUERY_BUILDERS:
            continue
        # A per-line opt-out, so a genuine exception is visible in review.
        if ESCAPE in lines[node.lineno - 1]:
            continue
        hits.append(f"{path.relative_to(BACKEND_ROOT)}:{node.lineno} -> {name}()")
    return hits


def test_queries_live_only_in_repositories():
    offenders: list[str] = []
    for prefix in GUARDED:
        root = BACKEND_ROOT / prefix
        if not root.exists():
            continue
        for path in sorted(root.rglob("*.py")):
            if "__pycache__" not in path.parts:
                offenders += _offenders_in(path)
    assert not offenders, (
        "query built outside " + HOME + "/: " + ", ".join(offenders) + ". Move it into "
        f"{HOME}/, where the tenant filter is applied, or mark the line `# {ESCAPE}`."
    )
