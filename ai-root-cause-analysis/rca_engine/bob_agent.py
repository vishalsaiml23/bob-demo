"""
Bob Agent - GPT-4o powered root cause analysis orchestrator.

Implements four sequential analysis roles:
  1. DependencyTracer  - already done by ASTAnalyzer + DependencyGraph
  2. ErrorFlowAnalyzer - GPT-4o call: identify root cause
  3. FixGenerator      - GPT-4o call: produce minimal patch + fixed source
  4. TestGenerator     - GPT-4o call: synthesise regression test suite
"""
from __future__ import annotations

import json
import os
import time
from dataclasses import dataclass
from typing import Dict, List, Optional


@dataclass
class RCAResult:
    """Root Cause Analysis findings."""
    culprit_file: str
    culprit_symbol: str
    culprit_line: int
    confidence_score: int
    root_cause_explanation: str
    propagation_steps: List[str]
    symptom_class: str


@dataclass
class FixProposal:
    """Code fix proposal."""
    diff_patch: str
    fixed_source: str
    rationale: str
    side_effects: str


class BobAgent:
    """Orchestrates GPT-4o API calls to perform AI-powered root cause analysis."""

    MODEL = "gpt-4o"

    def __init__(self) -> None:
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise EnvironmentError(
                "OPENAI_API_KEY environment variable is not set. "
                "Export it before starting the backend."
            )
        import openai
        self._client = openai.OpenAI(api_key=api_key)

    def analyze_root_cause(
        self,
        graph_dict: dict,
        bug_description: str,
        source_files: Dict[str, str],
    ) -> RCAResult:
        """ErrorFlowAnalyzer role: identify root cause from graph + bug description."""
        graph_summary = self._compact_graph_summary(graph_dict)
        source_summary = self._compact_source_summary(source_files)
        system_prompt = (
            "You are an expert software debugger (ErrorFlowAnalyzer). "
            "Given a Python codebase dependency graph and a bug description, "
            "identify the exact root cause. "
            "Respond ONLY with a valid JSON object matching this schema:\n"
            '{"culprit_file":"<path>","culprit_symbol":"<name>","culprit_line":<int>,'
            '"confidence_score":<int 0-100>,"root_cause_explanation":"<text>",'
            '"propagation_steps":["step1","step2"],"symptom_class":"<text>"}'
        )
        user_message = (
            f"## Bug Description\n{bug_description}\n\n"
            f"## Dependency Graph\n{graph_summary}\n\n"
            f"## Source Files\n{source_summary}"
        )
        data = self._parse_json(self._chat(system_prompt, user_message))
        return RCAResult(
            culprit_file=data.get("culprit_file", "unknown"),
            culprit_symbol=data.get("culprit_symbol", "unknown"),
            culprit_line=int(data.get("culprit_line", 0)),
            confidence_score=int(data.get("confidence_score", 0)),
            root_cause_explanation=data.get("root_cause_explanation", ""),
            propagation_steps=data.get("propagation_steps", []),
            symptom_class=data.get("symptom_class", ""),
        )

    def generate_fix(self, rca_result: RCAResult, culprit_source: str) -> FixProposal:
        """FixGenerator role: produce minimal patch and fully fixed source."""
        system_prompt = (
            "You are an expert software engineer (FixGenerator). "
            "Produce the minimal correct fix for the identified root cause. "
            "Respond ONLY with a valid JSON object:\n"
            '{"diff_patch":"<unified diff>","fixed_source":"<complete fixed file>",'
            '"rationale":"<why correct>","side_effects":"<safety>"}'
        )
        user_message = (
            f"Culprit file: {rca_result.culprit_file}\n"
            f"Culprit symbol: {rca_result.culprit_symbol}\n"
            f"Line: {rca_result.culprit_line}\n"
            f"Explanation: {rca_result.root_cause_explanation}\n\n"
            f"## Source\n```python\n{culprit_source}\n```"
        )
        data = self._parse_json(self._chat(system_prompt, user_message))
        return FixProposal(
            diff_patch=data.get("diff_patch", ""),
            fixed_source=data.get("fixed_source", culprit_source),
            rationale=data.get("rationale", ""),
            side_effects=data.get("side_effects", ""),
        )

    def generate_regression_tests(self, rca_result: RCAResult, fix_proposal: FixProposal) -> str:
        """TestGenerator role: synthesise a pytest regression test suite."""
        system_prompt = (
            "You are an expert test engineer (TestGenerator). "
            "Write 3-5 pytest test functions covering boundary conditions for the fix. "
            "Each test must have a descriptive docstring. "
            "Use only Python stdlib + pytest. "
            "Respond ONLY with raw Python source code (no markdown fences)."
        )
        user_message = (
            f"Root cause: {rca_result.root_cause_explanation}\n"
            f"Fix rationale: {fix_proposal.rationale}\n\n"
            f"## Fixed File\n{fix_proposal.fixed_source}\n\n"
            "Import from: sample_targets.ecommerce_checkout.cart, "
            "sample_targets.ecommerce_checkout.checkout, "
            "sample_targets.ecommerce_checkout.discount"
        )
        return self._chat(system_prompt, user_message)

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _chat(self, system_prompt: str, user_message: str) -> str:
        response = self._client.chat.completions.create(
            model=self.MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_message},
            ],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""

    def _parse_json(self, text: str) -> dict:
        text = text.strip()
        if text.startswith("```"):
            lines = text.splitlines()
            text = "\n".join(lines[1:-1] if lines and lines[-1].strip().startswith("```") else lines[1:])
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            start = text.find("{")
            end = text.rfind("}") + 1
            if start != -1 and end > start:
                try:
                    return json.loads(text[start:end])
                except json.JSONDecodeError:
                    pass
        return {}

    def _compact_graph_summary(self, graph_dict: dict) -> str:
        nodes = graph_dict.get("nodes", [])
        edges = graph_dict.get("edges", [])
        file_nodes = [n for n in nodes if n["kind"] == "file"]
        symbol_nodes = [n for n in nodes if n["kind"] != "file"]
        import_edges = [e for e in edges if e["edge_type"] == "imports"]
        call_edges = [e for e in edges if e["edge_type"] == "calls"]
        lines = [f"Files ({len(file_nodes)}):"]
        for fn in file_nodes:
            lines.append(f"  - {fn['name']}")
        lines.append(f"\nSymbols ({len(symbol_nodes)}):")
        for sn in symbol_nodes[:40]:
            lines.append(f"  - {sn['file_path']}::{sn['qualified_name']} [{sn['kind']}] line {sn['line_number']}")
        lines.append(f"\nImport edges ({len(import_edges)}):")
        for e in import_edges:
            lines.append(f"  {e['source'].split('::')[0]} -> {e['target'].split('::')[0]}")
        lines.append(f"\nCall edges ({len(call_edges)}):")
        for e in call_edges[:20]:
            lines.append(f"  {e['source']} -> {e['target']}")
        return "\n".join(lines)

    def _compact_source_summary(self, source_files: Dict[str, str]) -> str:
        parts = []
        for path, source in sorted(source_files.items()):
            if path.endswith("test_checkout.py") or path.endswith("__init__.py"):
                continue
            truncated = source if len(source) <= 3000 else source[:3000] + "\n... (truncated)"
            parts.append(f"### {path}\n```python\n{truncated}\n```")
        return "\n\n".join(parts)
