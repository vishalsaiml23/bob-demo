"""
Tests for DependencyGraph — verifies import and call edge detection.
"""
import os
import sys
import pytest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from rca_engine.ast_analyzer import ASTAnalyzer
from rca_engine.dependency_graph import DependencyGraph

SAMPLE_DIR = os.path.join(PROJECT_ROOT, "sample_targets", "ecommerce_checkout")


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(scope="module")
def built_graph():
    """Build the dependency graph once for the entire module."""
    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(SAMPLE_DIR)
    graph = DependencyGraph()
    graph.build(symbols, SAMPLE_DIR)
    return graph


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_graph_has_nodes(built_graph):
    d = built_graph.get_graph_dict()
    assert len(d["nodes"]) > 0


def test_graph_has_edges(built_graph):
    d = built_graph.get_graph_dict()
    assert len(d["edges"]) > 0


def test_file_nodes_present(built_graph):
    """Each source file must appear as a file-kind node."""
    d = built_graph.get_graph_dict()
    file_names = {n["name"] for n in d["nodes"] if n["kind"] == "file"}
    expected = {"cart.py", "checkout.py", "discount.py", "tax.py"}
    missing = expected - file_names
    assert not missing, f"Missing file nodes: {missing}"


def test_symbol_nodes_present(built_graph):
    """Key symbols from the sample target must appear in the graph."""
    d = built_graph.get_graph_dict()
    symbol_names = {n["name"] for n in d["nodes"] if n["kind"] != "file"}
    for name in ("Cart", "CartItem", "calculate_discount", "calculate_sales_tax"):
        assert name in symbol_names, f"Symbol node '{name}' missing from graph"


def test_import_edge_checkout_to_discount(built_graph):
    """checkout.py must have an 'imports' edge to discount.py."""
    d = built_graph.get_graph_dict()
    import_edges = [e for e in d["edges"] if e["edge_type"] == "imports"]
    found = any(
        "checkout" in e["source"] and "discount" in e["target"]
        for e in import_edges
    )
    assert found, "Expected import edge from checkout.py → discount.py not found"


def test_import_edge_checkout_to_tax(built_graph):
    """checkout.py must have an 'imports' edge to tax.py."""
    d = built_graph.get_graph_dict()
    import_edges = [e for e in d["edges"] if e["edge_type"] == "imports"]
    found = any(
        "checkout" in e["source"] and "tax" in e["target"]
        for e in import_edges
    )
    assert found, "Expected import edge from checkout.py → tax.py not found"


def test_get_graph_dict_is_serializable(built_graph):
    """get_graph_dict() must return a JSON-serializable structure."""
    import json
    d = built_graph.get_graph_dict()
    try:
        json.dumps(d)
    except (TypeError, ValueError) as e:
        pytest.fail(f"get_graph_dict() is not JSON-serializable: {e}")


def test_get_source_files(built_graph):
    """get_source_files() must return a non-empty dict with source strings."""
    sources = built_graph.get_source_files()
    assert isinstance(sources, dict)
    assert len(sources) > 0
    for path, source in sources.items():
        assert isinstance(source, str)


def test_build_clears_previous_data():
    """Calling build() twice must clear the previous state."""
    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(SAMPLE_DIR)
    graph = DependencyGraph()
    graph.build(symbols, SAMPLE_DIR)
    first_count = len(graph.get_graph_dict()["nodes"])
    graph.build(symbols, SAMPLE_DIR)
    second_count = len(graph.get_graph_dict()["nodes"])
    assert first_count == second_count, "Re-building should produce identical node count"
