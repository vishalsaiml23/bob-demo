"""
AST Analyzer - static analysis of Python source files.

Walks a directory tree, parses every .py file with Python's stdlib ast module,
and extracts SymbolNode records for every class, function, and method.
"""
from __future__ import annotations

import ast
import os
import textwrap
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class SymbolNode:
    """Represents a named code entity extracted from a Python source file."""
    file_path: str
    name: str
    qualified_name: str
    kind: str           # "class" | "function" | "method"
    line_number: int
    source_snippet: str


def _extract_source_snippet(source_lines: List[str], node: ast.AST, max_lines: int = 5) -> str:
    start = node.lineno - 1  # type: ignore[attr-defined]
    end = min(start + max_lines, len(source_lines))
    snippet = "".join(source_lines[start:end])
    return textwrap.dedent(snippet).strip()


class ASTAnalyzer:
    """Analyzes a Python project directory and returns a flat list of SymbolNodes."""

    def analyze(self, repo_path: str) -> List[SymbolNode]:
        """Walk all .py files under repo_path and extract symbol definitions."""
        repo_path = os.path.abspath(repo_path)
        symbols: List[SymbolNode] = []
        for dirpath, _dirnames, filenames in os.walk(repo_path):
            _dirnames[:] = [d for d in _dirnames if not d.startswith(".") and d != "__pycache__"]
            for filename in sorted(filenames):
                if not filename.endswith(".py"):
                    continue
                full_path = os.path.join(dirpath, filename)
                rel_path = os.path.relpath(full_path, repo_path).replace(os.sep, "/")
                symbols.extend(self._analyze_file(full_path, rel_path))
        symbols.sort(key=lambda s: (s.file_path, s.line_number))
        return symbols

    def _analyze_file(self, full_path: str, rel_path: str) -> List[SymbolNode]:
        try:
            with open(full_path, "r", encoding="utf-8", errors="replace") as fh:
                source = fh.read()
        except OSError:
            return []
        try:
            tree = ast.parse(source, filename=full_path)
        except SyntaxError:
            return []
        source_lines = source.splitlines(keepends=True)
        symbols: List[SymbolNode] = []
        self._visit_node(tree, rel_path, source_lines, parent_class=None, symbols=symbols)
        return symbols

    def _visit_node(self, node, file_path, source_lines, parent_class, symbols):
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.ClassDef):
                symbols.append(SymbolNode(
                    file_path=file_path, name=child.name, qualified_name=child.name,
                    kind="class", line_number=child.lineno,
                    source_snippet=_extract_source_snippet(source_lines, child),
                ))
                self._visit_node(child, file_path, source_lines, parent_class=child.name, symbols=symbols)
            elif isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef)):
                kind = "method" if parent_class else "function"
                qualified = f"{parent_class}.{child.name}" if parent_class else child.name
                symbols.append(SymbolNode(
                    file_path=file_path, name=child.name, qualified_name=qualified,
                    kind=kind, line_number=child.lineno,
                    source_snippet=_extract_source_snippet(source_lines, child),
                ))
                self._visit_node(child, file_path, source_lines, parent_class=parent_class, symbols=symbols)
