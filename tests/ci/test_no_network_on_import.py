import ast
from pathlib import Path
import pytest


def test_no_network_on_import():
    """Verify that no module in packages/ calls network functions or socket methods at top level."""
    root_dir = Path(__file__).resolve().parents[2]
    packages_dir = root_dir / "packages"

    py_files = list(packages_dir.rglob("*.py"))
    assert len(py_files) > 0, "No python files found in packages/"

    # Target specific network libraries and methods rather than generic dictionary .get()
    forbidden_calls = {"requests.get", "requests.post", "urllib.request.urlopen", "socket.socket"}
    violations = []

    for py_file in py_files:
        try:
            tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        except Exception as e:
            violations.append(f"Failed to parse {py_file}: {e}")
            continue

        # Check top-level statements (outside function or class definitions)
        for stmt in tree.body:
            if isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                continue  # Skip functions and classes; we check top-level code execution
            for node in ast.walk(stmt):
                if isinstance(node, ast.Call):
                    func_name = ""
                    if isinstance(node.func, ast.Name):
                        func_name = node.func.id
                    elif isinstance(node.func, ast.Attribute):
                        if isinstance(node.func.value, ast.Name):
                            func_name = f"{node.func.value.id}.{node.func.attr}"
                    
                    if func_name in forbidden_calls:
                        violations.append(f"{py_file}:{node.lineno} calls '{func_name}' at top-level")

    assert not violations, "Top-level network call violation(s) found:\n" + "\n".join(violations)
