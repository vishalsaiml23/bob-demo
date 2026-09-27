"""
Verification Engine - runs pytest before and after applying a code fix.
"""
from __future__ import annotations

import re
import subprocess
import sys
import time
from dataclasses import dataclass


@dataclass
class PytestRunResult:
    """Structured summary of a single pytest run."""
    passed: int
    failed: int
    errors: int
    exit_code: int
    stdout: str
    duration_seconds: float


# Public alias
TestRunResult = PytestRunResult


class VerificationEngine:
    """Applies fixes to files and verifies correctness with pytest."""

    def run_baseline(self, test_dir: str) -> PytestRunResult:
        """Run pytest against test_dir without modifying any files."""
        return self._run_pytest(test_dir)

    def apply_and_verify(
        self,
        target_file: str,
        fixed_source: str,
        test_dir: str,
    ) -> PytestRunResult:
        """Write fixed_source to target_file and run pytest."""
        with open(target_file, "w", encoding="utf-8") as fh:
            fh.write(fixed_source)
        return self._run_pytest(test_dir)

    def revert(self, target_file: str, original_source: str) -> None:
        """Restore target_file to its original content."""
        with open(target_file, "w", encoding="utf-8") as fh:
            fh.write(original_source)

    def _run_pytest(self, test_dir: str) -> PytestRunResult:
        start = time.time()
        result = subprocess.run(
            [sys.executable, "-m", "pytest", test_dir, "-v", "--tb=short", "--no-header"],
            capture_output=True,
            text=True,
        )
        duration = round(time.time() - start, 2)
        combined_output = result.stdout + (result.stderr or "")
        passed, failed, errors = self._parse_summary(combined_output)
        return PytestRunResult(
            passed=passed,
            failed=failed,
            errors=errors,
            exit_code=result.returncode,
            stdout=combined_output,
            duration_seconds=duration,
        )

    @staticmethod
    def _parse_summary(output: str) -> tuple:
        passed = errors = failed = 0
        pattern = re.compile(r"(\d+)\s+(passed|failed|error)", re.IGNORECASE)
        tail = "\n".join(output.splitlines()[-10:])
        for m in pattern.finditer(tail):
            count = int(m.group(1))
            label = m.group(2).lower()
            if label == "passed":
                passed = count
            elif label == "failed":
                failed = count
            elif label == "error":
                errors = count
        return passed, failed, errors
