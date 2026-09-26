"""
Tests for CodeDependencyGraph and Mermaid generation.
"""
from pathlib import Path
from rca_engine.ast_analyzer import CodebaseScanner
from rca_engine.dependency_graph import CodeDependencyGraph


def test_dependency_graph_build():
    target_dir = Path(__file__).parent.parent / "sample_targets" / "ecommerce_checkout"
    scanner = CodebaseScanner(target_dir)
    analyses = scanner.scan()

    graph = CodeDependencyGraph()
    graph.build_from_analyses(analyses)

    trace = graph.get_trace_data()
    assert trace["total_nodes"] > 0
    assert len(trace["call_chain"]) > 0

    mermaid = graph.generate_mermaid()
    assert "flowchart TD" in mermaid
    assert "calculate_discount" in mermaid
