"""Conformance rules: does the code obey decisions that were already accepted? (SPEC 5.6)

One rule type, as an illustration. In an accepted record's front matter:

    conformance_rules:
      - {id: model-not-view, type: forbidden_import, paths: "app/model/**", module: app.view}

Static Python imports only. Dynamic imports are not seen."""
import ast
from pathlib import Path

from .policy import glob_to_regex


def imported_modules(path: str, source: str) -> set:
    """Every module a Python file imports, with relative imports resolved from its path."""
    package = list(Path(path).parent.parts)
    found = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            found.update(a.name for a in node.names)
        elif isinstance(node, ast.ImportFrom):
            prefix = package[:len(package) - node.level + 1] if node.level else []
            base = ".".join(prefix + ([node.module] if node.module else []))
            found.add(base)
            found.update(f"{base}.{a.name}" if base else a.name for a in node.names)
    return found


def violations(root, records: list, files: list) -> dict:
    """Map each file to the accepted rules it breaks. A rule that cannot be checked counts as broken."""
    broken = {}
    rules = [(r.id, rule) for r in records if r.meta.get("status") == "accepted"
             for rule in r.meta.get("conformance_rules") or []]
    for path in files:
        f = Path(root) / path
        for rid, rule in rules:
            name = f"rule '{rule.get('id')}' (record {rid})"
            if not glob_to_regex(rule.get("paths", "**")).match(path) or not f.is_file():
                continue
            if rule.get("type") != "forbidden_import" or not rule.get("module"):
                broken.setdefault(path, []).append(f"cannot check {name}: unknown or incomplete rule")
                continue
            if f.suffix != ".py":
                continue
            try:
                modules = imported_modules(path, f.read_text(encoding="utf-8"))
            except (SyntaxError, ValueError) as e:
                broken.setdefault(path, []).append(f"cannot check {name}: {e}")
                continue
            banned = rule["module"]
            if any(m == banned or m.startswith(banned + ".") for m in modules):
                broken.setdefault(path, []).append(f"breaks {name}: must not import '{banned}'")
    return broken
