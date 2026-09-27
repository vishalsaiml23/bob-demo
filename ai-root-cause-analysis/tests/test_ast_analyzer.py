"""
Tests for ASTAnalyzer — verifies symbol extraction from Python source files.
"""
import os
import sys
import pytest

# Ensure the project root is on the path so imports work
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from rca_engine.ast_analyzer import ASTAnalyzer, SymbolNode

SAMPLE_DIR = os.path.join(PROJECT_ROOT, "sample_targets", "ecommerce_checkout")


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def make_temp_py(tmp_path, content: str) -> str:
    """Write a temporary Python file and return its directory."""
    f = tmp_path / "module.py"
    f.write_text(content, encoding="utf-8")
    return str(tmp_path)


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_analyze_returns_list():
    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(SAMPLE_DIR)
    assert isinstance(symbols, list)
    assert len(symbols) > 0


def test_extracts_expected_symbols():
    """The ecommerce sample must expose all key symbols."""
    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(SAMPLE_DIR)
    names = {s.name for s in symbols}

    expected = {"Cart", "CartItem", "calculate_discount", "calculate_sales_tax", "CheckoutService"}
    missing = expected - names
    assert not missing, f"Missing expected symbols: {missing}"


def test_symbol_kinds():
    """Cart and CartItem must be classes; calculate_discount must be a function."""
    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(SAMPLE_DIR)
    by_name = {s.name: s for s in symbols}

    assert by_name["Cart"].kind == "class"
    assert by_name["CartItem"].kind == "class"
    assert by_name["calculate_discount"].kind == "function"
    assert by_name["calculate_sales_tax"].kind == "function"


def test_method_kind(tmp_path):
    """Methods inside a class must have kind='method'."""
    source = "class Foo:\n    def bar(self):\n        pass\n"
    directory = make_temp_py(tmp_path, source)
    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(directory)
    methods = [s for s in symbols if s.kind == "method"]
    assert any(s.name == "bar" for s in methods)


def test_symbol_has_line_number():
    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(SAMPLE_DIR)
    for sym in symbols:
        assert sym.line_number >= 1, f"Symbol {sym.name} has invalid line_number"


def test_symbol_has_source_snippet():
    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(SAMPLE_DIR)
    for sym in symbols:
        assert isinstance(sym.source_snippet, str)
        assert len(sym.source_snippet) > 0, f"Symbol {sym.name} has empty source_snippet"


def test_skips_hidden_dirs(tmp_path):
    """Files inside .hidden directories must be skipped."""
    hidden = tmp_path / ".hidden"
    hidden.mkdir()
    (hidden / "secret.py").write_text("def hidden_fn(): pass", encoding="utf-8")
    (tmp_path / "visible.py").write_text("def visible_fn(): pass", encoding="utf-8")

    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(str(tmp_path))
    names = {s.name for s in symbols}
    assert "visible_fn" in names
    assert "hidden_fn" not in names


def test_skips_pycache(tmp_path):
    """Files inside __pycache__ must be skipped."""
    cache = tmp_path / "__pycache__"
    cache.mkdir()
    (cache / "compiled.py").write_text("def cached_fn(): pass", encoding="utf-8")

    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(str(tmp_path))
    assert all(s.name != "cached_fn" for s in symbols)


def test_syntax_error_file_skipped(tmp_path):
    """A file with a SyntaxError must be silently skipped, not crash the analyzer."""
    (tmp_path / "bad.py").write_text("def broken(:\n    pass\n", encoding="utf-8")
    (tmp_path / "good.py").write_text("def good_fn(): pass\n", encoding="utf-8")

    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(str(tmp_path))
    names = {s.name for s in symbols}
    assert "good_fn" in names
