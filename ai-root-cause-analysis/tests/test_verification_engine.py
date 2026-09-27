"""
Tests for VerificationEngine — uses tmp_path to run real pytest on minimal fixtures.
No production files are modified.
"""
import os
import sys
import textwrap

import pytest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from rca_engine.verification_engine import VerificationEngine


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

BUGGY_MODULE = textwrap.dedent("""\
    def add(a, b):
        # BUG: always returns 0 instead of a + b
        return 0
""")

FIXED_MODULE = textwrap.dedent("""\
    def add(a, b):
        return a + b
""")

TEST_FILE = textwrap.dedent("""\
    from module import add

    def test_add_positive():
        assert add(2, 3) == 5

    def test_add_negative():
        assert add(-1, -1) == -2
""")


def setup_fixture(tmp_path, module_content: str) -> tuple[str, str, str]:
    """
    Write module.py and test_module.py into tmp_path.
    Returns (module_path, test_dir, original_source).
    """
    module_file = tmp_path / "module.py"
    test_file = tmp_path / "test_module.py"
    conftest = tmp_path / "conftest.py"

    module_file.write_text(module_content, encoding="utf-8")
    test_file.write_text(TEST_FILE, encoding="utf-8")
    conftest.write_text("", encoding="utf-8")  # empty conftest keeps pytest happy

    return str(module_file), str(tmp_path), module_content


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_run_baseline_fails_on_buggy_code(tmp_path):
    """Baseline run on buggy code must report failures."""
    _, test_dir, _ = setup_fixture(tmp_path, BUGGY_MODULE)
    engine = VerificationEngine()
    result = engine.run_baseline(test_dir)

    assert result is not None
    assert result.failed > 0
    assert result.exit_code != 0


def test_run_baseline_passes_on_correct_code(tmp_path):
    """Baseline run on correct code must pass all tests."""
    _, test_dir, _ = setup_fixture(tmp_path, FIXED_MODULE)
    engine = VerificationEngine()
    result = engine.run_baseline(test_dir)

    assert result.passed == 2
    assert result.failed == 0
    assert result.exit_code == 0


def test_apply_and_verify_turns_failure_to_success(tmp_path):
    """After applying the fix, the previously failing suite must pass."""
    module_file, test_dir, _ = setup_fixture(tmp_path, BUGGY_MODULE)
    engine = VerificationEngine()

    baseline = engine.run_baseline(test_dir)
    assert baseline.failed > 0, "Pre-condition: baseline must have failures"

    verified = engine.apply_and_verify(module_file, FIXED_MODULE, test_dir)
    assert verified.exit_code == 0
    assert verified.passed == 2
    assert verified.failed == 0


def test_revert_restores_original_file(tmp_path):
    """revert() must write the original content back to disk."""
    module_file, test_dir, original = setup_fixture(tmp_path, BUGGY_MODULE)
    engine = VerificationEngine()

    # Patch with fixed source
    engine.apply_and_verify(module_file, FIXED_MODULE, test_dir)

    # Verify the file is currently fixed
    with open(module_file, encoding="utf-8") as fh:
        assert "return a + b" in fh.read()

    # Revert
    engine.revert(module_file, original)
    with open(module_file, encoding="utf-8") as fh:
        assert "return 0" in fh.read()


def test_test_run_result_has_stdout(tmp_path):
    """The stdout field must contain pytest output."""
    _, test_dir, _ = setup_fixture(tmp_path, BUGGY_MODULE)
    engine = VerificationEngine()
    result = engine.run_baseline(test_dir)

    assert isinstance(result.stdout, str)
    assert len(result.stdout) > 0


def test_test_run_result_has_duration(tmp_path):
    """duration_seconds must be a positive float."""
    _, test_dir, _ = setup_fixture(tmp_path, FIXED_MODULE)
    engine = VerificationEngine()
    result = engine.run_baseline(test_dir)

    assert result.duration_seconds > 0.0


def test_parse_summary_counts():
    """_parse_summary() must correctly parse various pytest output formats."""
    engine = VerificationEngine()

    out1 = "2 passed, 3 failed in 0.12s"
    p, f, e = engine._parse_summary(out1)
    assert p == 2 and f == 3 and e == 0

    out2 = "4 passed in 0.06s"
    p, f, e = engine._parse_summary(out2)
    assert p == 4 and f == 0 and e == 0

    out3 = "1 error in 0.01s"
    p, f, e = engine._parse_summary(out3)
    assert p == 0 and f == 0 and e == 1
