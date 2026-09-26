"""
Tests for AST Analyzer and CodebaseScanner.
"""
from pathlib import Path
from rca_engine.ast_analyzer import CodebaseScanner, ASTAnalyzer, CodeSymbol, FileAnalysis


def test_codebase_scanner_on_ecommerce(tmp_path):
    target_dir = Path(__file__).parent.parent / "sample_targets" / "ecommerce_checkout"
    scanner = CodebaseScanner(target_dir)
    results = scanner.scan()

    assert len(results) >= 4
    assert any("discount.py" in k for k in results)
    assert any("checkout.py" in k for k in results)

    discount_analysis = None
    for k, v in results.items():
        if "discount.py" in k:
            discount_analysis = v
            break

    assert discount_analysis is not None
    assert discount_analysis.language == "python"
    assert any(s.name == "calculate_discount" for s in discount_analysis.symbols)


def test_ast_analyzer_compatibility():
    target_dir = Path(__file__).parent.parent / "sample_targets" / "ecommerce_checkout"
    analyzer = ASTAnalyzer()
    symbols = analyzer.analyze(str(target_dir))

    assert len(symbols) > 0
    sym_names = [s.name for s in symbols]
    assert "calculate_discount" in sym_names
