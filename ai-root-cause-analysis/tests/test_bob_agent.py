"""
Tests for BobAgent — uses mocked OpenAI client so no API key is required.
"""
import json
import os
import sys
from unittest.mock import MagicMock, patch

import pytest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from rca_engine.bob_agent import BobAgent, RCAResult, FixProposal


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------

MOCK_RCA_RESPONSE = json.dumps({
    "culprit_file": "discount.py",
    "culprit_symbol": "calculate_discount",
    "culprit_line": 55,
    "confidence_score": 96,
    "root_cause_explanation": "Discount is accumulated without clamping to subtotal.",
    "propagation_steps": [
        "User initiates checkout",
        "CheckoutService calls calculate_discount()",
        "Discount $62 exceeds subtotal $60",
        "Negative taxable subtotal passed to calculate_sales_tax()",
        "ValueError raised",
    ],
    "symptom_class": "Runtime Exception / Logic Boundary Defect",
})

MOCK_FIX_RESPONSE = json.dumps({
    "diff_patch": "--- a/discount.py\n+++ b/discount.py\n@@ -55,1 +55,3 @@\n-    return round(total_discount, 2)\n+    clamped = max(0.0, min(total_discount, subtotal))\n+    return round(clamped, 2)",
    "fixed_source": "def calculate_discount(subtotal, coupon_code=None, voucher_code=None):\n    total_discount = 0.0\n    clamped = max(0.0, min(total_discount, subtotal))\n    return round(clamped, 2)",
    "rationale": "Clamp prevents negative subtotals.",
    "side_effects": "No breaking changes.",
})

MOCK_TESTS_RESPONSE = (
    "def test_regression():\n"
    '    """Stacked discounts are clamped."""\n'
    "    assert True\n"
)

SAMPLE_GRAPH = {
    "nodes": [
        {"id": "discount.py::__file__", "file_path": "discount.py", "name": "discount.py",
         "qualified_name": "discount.py", "kind": "file", "line_number": 0},
    ],
    "edges": [],
}

SAMPLE_SOURCES = {
    "discount.py": "def calculate_discount(subtotal, coupon_code=None, voucher_code=None):\n    return 0.0\n",
}


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def agent_with_mock():
    """Create a BobAgent with a fully mocked OpenAI client."""
    import openai as openai_module  # ensure the module is importable

    mock_client = MagicMock()

    with patch.dict(os.environ, {"OPENAI_API_KEY": "test-key-mock"}):
        # Patch openai.OpenAI in the module where it's used
        with patch.object(openai_module, "OpenAI", return_value=mock_client):
            agent = BobAgent()
            agent._client = mock_client  # force-set to our mock
            yield agent, mock_client


def _make_completion(text: str):
    """Build a minimal mock ChatCompletion response."""
    msg = MagicMock()
    msg.content = text
    choice = MagicMock()
    choice.message = msg
    completion = MagicMock()
    completion.choices = [choice]
    return completion


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

def test_analyze_root_cause_returns_rca_result(agent_with_mock):
    agent, mock_client = agent_with_mock
    mock_client.chat.completions.create.return_value = _make_completion(MOCK_RCA_RESPONSE)

    result = agent.analyze_root_cause(SAMPLE_GRAPH, "Discount exceeds subtotal", SAMPLE_SOURCES)

    assert isinstance(result, RCAResult)
    assert result.culprit_file == "discount.py"
    assert result.culprit_symbol == "calculate_discount"
    assert result.culprit_line == 55
    assert result.confidence_score == 96


def test_analyze_root_cause_calls_gpt4o(agent_with_mock):
    agent, mock_client = agent_with_mock
    mock_client.chat.completions.create.return_value = _make_completion(MOCK_RCA_RESPONSE)

    agent.analyze_root_cause(SAMPLE_GRAPH, "Bug description", SAMPLE_SOURCES)

    mock_client.chat.completions.create.assert_called_once()
    call_kwargs = mock_client.chat.completions.create.call_args[1]
    assert call_kwargs["model"] == "gpt-4o"
    messages = call_kwargs["messages"]
    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"


def test_generate_fix_returns_fix_proposal(agent_with_mock):
    agent, mock_client = agent_with_mock
    mock_client.chat.completions.create.return_value = _make_completion(MOCK_FIX_RESPONSE)

    rca = RCAResult(
        culprit_file="discount.py",
        culprit_symbol="calculate_discount",
        culprit_line=55,
        confidence_score=96,
        root_cause_explanation="Missing clamp.",
        propagation_steps=[],
        symptom_class="Runtime Exception",
    )
    fix = agent.generate_fix(rca, SAMPLE_SOURCES["discount.py"])

    assert isinstance(fix, FixProposal)
    assert len(fix.diff_patch) > 0
    assert len(fix.fixed_source) > 0
    assert len(fix.rationale) > 0


def test_generate_regression_tests_returns_string(agent_with_mock):
    agent, mock_client = agent_with_mock
    mock_client.chat.completions.create.return_value = _make_completion(MOCK_TESTS_RESPONSE)

    rca = RCAResult(
        culprit_file="discount.py",
        culprit_symbol="calculate_discount",
        culprit_line=55,
        confidence_score=96,
        root_cause_explanation="Missing clamp.",
        propagation_steps=[],
        symptom_class="Runtime Exception",
    )
    fix = FixProposal(
        diff_patch="diff",
        fixed_source="source",
        rationale="rationale",
        side_effects="none",
    )

    tests = agent.generate_regression_tests(rca, fix)
    assert isinstance(tests, str)
    assert "def test_" in tests


def test_missing_api_key_raises():
    """BobAgent must raise EnvironmentError when OPENAI_API_KEY is not set."""
    env_without_key = {k: v for k, v in os.environ.items() if k != "OPENAI_API_KEY"}
    with patch.dict(os.environ, env_without_key, clear=True):
        with pytest.raises(EnvironmentError, match="OPENAI_API_KEY"):
            BobAgent()


def test_parse_json_strips_markdown_fences(agent_with_mock):
    agent, _ = agent_with_mock
    fenced = '```json\n{"key": "value"}\n```'
    result = agent._parse_json(fenced)
    assert result == {"key": "value"}


def test_parse_json_handles_malformed_input(agent_with_mock):
    agent, _ = agent_with_mock
    result = agent._parse_json("not json at all !!")
    assert result == {}


def test_parse_json_extracts_embedded_object(agent_with_mock):
    agent, _ = agent_with_mock
    text = 'Some preamble text.\n{"answer": 42}\nSome postamble.'
    result = agent._parse_json(text)
    assert result.get("answer") == 42
