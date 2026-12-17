#!/usr/bin/env python3
"""Inventory public source definitions and explicit package exports without imports.

Python >=3.12 parses the library's PEP 695 type parameter syntax. This conservative
inventory includes public deep-module definitions, not only re-exported names.
It does not claim that every public-looking definition is a supported end-user API.
"""

import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess


def signature(node):
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
        params = getattr(node, "type_params", [])
        generics = "[" + ", ".join(ast.unparse(p) for p in params) + "]" if params else ""
        result = f"{node.name}{generics}({ast.unparse(node.args)})"
        return result + (f" -> {ast.unparse(node.returns)}" if node.returns else "")
    return node.name


def member(node):
    decorators = [ast.unparse(d) for d in node.decorator_list]
    kind = "method"
    for decorator in decorators:
        if decorator in {"property", "classmethod", "staticmethod"}:
            kind = decorator
        elif decorator.endswith(".setter"):
            kind = "property-setter"
        elif decorator.endswith(".deleter"):
            kind = "property-deleter"
    return {"name": node.name, "kind": kind, "signature": signature(node),
            "decorators": decorators}


def repository_revision(root):
    # Git searches parent directories: a venv inside another repository is not
    # a checkout of the library. Only label a package with its own root's HEAD.
    top = subprocess.run(["git", "-C", str(root), "rev-parse", "--show-toplevel"],
                         capture_output=True, text=True, check=False)
    if top.returncode or Path(top.stdout.strip()).resolve() != root.resolve():
        return None
    revision = subprocess.run(["git", "-C", str(root), "rev-parse", "HEAD"],
                              capture_output=True, text=True, check=False)
    return revision.stdout.strip() if revision.returncode == 0 else None


def inventory(root):
    package = root / "guppyalgos"
    if not package.is_dir():
        raise ValueError(f"No guppyalgos package under {root}")
    result = []
    exports = []
    digest = hashlib.sha256()
    for path in sorted(package.rglob("*.py")):
        relative = path.relative_to(root)
        source = path.read_text()
        digest.update(str(relative).encode() + b"\0" + source.encode())
        module = ".".join(relative.with_suffix("").parts)
        if module.endswith(".__init__"):
            module = module.removesuffix(".__init__")
        tree = ast.parse(source)
        for node in tree.body:
            if isinstance(node, ast.Assign):
                if any(isinstance(t, ast.Name) and t.id == "__all__" for t in node.targets):
                    for name in ast.literal_eval(node.value):
                        exports.append({"symbol": f"{module}.{name}", "source": str(relative)})
            if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue
            if node.name.startswith("_"):
                continue
            record = {"symbol": f"{module}.{node.name}", "source": str(relative),
                      "line": node.lineno, "kind": "class" if isinstance(node, ast.ClassDef) else "function",
                      "signature": signature(node)}
            if isinstance(node, ast.ClassDef):
                record["methods"] = [member(m) for m in node.body
                    if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))
                    and (not m.name.startswith("_") or m.name == "__init__")]
                record["fields"] = [ast.unparse(f) for f in node.body if isinstance(f, ast.AnnAssign)]
            result.append(record)
    return {"revision": repository_revision(root),
            "source_sha256": digest.hexdigest(), "scope": "public top-level definitions, public methods and fields, explicit __all__ exports",
            "definition_count": len(result), "export_count": len(exports),
            "definitions": result, "exports": exports}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repository", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    data = inventory(args.repository.resolve())
    rendered = json.dumps(data, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered)
        print(json.dumps({k: data[k] for k in ("revision", "definition_count", "export_count")}))
    else:
        print(rendered, end="")


if __name__ == "__main__":
    main()
