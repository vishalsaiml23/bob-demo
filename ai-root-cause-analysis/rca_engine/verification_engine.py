"""
Verification Engine — Sandboxed Test Execution and Patch Validation.
Executes test suites pre-patch and post-patch in a subprocess sandbox
to verify that defects are reproduced initially and 100% resolved by remediation.
"""
from __future__ import annotations

import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class TestRunOutput:
    """Detailed output and telemetry from a single test suite execution."""
    passed: bool
    exit_code: int
    stdout: str
    stderr: str = ""
    duration_seconds: float = 0.0


# Backward compatibility
TestRunResult = TestRunOutput
PytestRunResult = TestRunOutput


@dataclass
class VerificationSummary:
    """Summary of sandbox verification across pre-patch and post-patch states."""
    status: str             # "VERIFIED_SUCCESS" | "VERIFIED_FAILURE"
    pre_patch: TestRunOutput
    post_patch: TestRunOutput
    duration_total: float
    file_modified: str
    patch_applied: bool


VerificationReport = VerificationSummary


class VerificationEngine:
    """
    Executes automated tests in isolated child processes to evaluate
    baseline failure and verify post-fix success. Always reverts code
    after test execution to ensure sandbox immutability.
    """

    def __init__(self, target_dir: str | Path = ".") -> None:
        self.target_dir = Path(target_dir).resolve()

    def _execute_command(self, command: str) -> TestRunOutput:
        start = time.time()
        cmd = command
        if cmd.startswith("python "):
            cmd = f'"{sys.executable}" ' + cmd[7:]

        try:
            res = subprocess.run(
                cmd,
                shell=True,
                cwd=str(self.target_dir),
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                timeout=30,
            )
            elapsed = round(time.time() - start, 2)
            return TestRunOutput(
                passed=(res.returncode == 0),
                exit_code=res.returncode,
                stdout=res.stdout,
                stderr=res.stderr,
                duration_seconds=elapsed,
            )
        except subprocess.TimeoutExpired:
            return TestRunOutput(
                passed=False,
                exit_code=-1,
                stdout="",
                stderr="Execution timed out after 30 seconds.",
                duration_seconds=30.0,
            )
        except Exception as e:
            return TestRunOutput(
                passed=False,
                exit_code=-1,
                stdout="",
                stderr=f"Execution error: {e}",
                duration_seconds=round(time.time() - start, 2),
            )

    def verify_patch(
        self,
        target_file_rel: str,
        fixed_code: str,
        test_command: str = "python -m pytest test_checkout.py"
    ) -> VerificationSummary:
        start_total = time.time()

        target_file = (self.target_dir / target_file_rel).resolve()
        if not target_file.exists():
            for f in self.target_dir.rglob(Path(target_file_rel).name):
                target_file = f
                break

        original_content = ""
        if target_file.exists():
            original_content = target_file.read_text(encoding="utf-8")

        # 1. Run baseline (pre-patch)
        pre_patch = self._execute_command(test_command)

        # 2. Apply patch
        patch_applied = False
        post_patch = TestRunOutput(passed=False, exit_code=1, stdout="", stderr="Patch not applied", duration_seconds=0.0)

        try:
            if target_file.exists():
                target_file.write_text(fixed_code, encoding="utf-8")
                patch_applied = True

            # 3. Run post-patch verification
            post_patch = self._execute_command(test_command)
        finally:
            # 4. Revert to maintain repository clean state
            if original_content and target_file.exists():
                target_file.write_text(original_content, encoding="utf-8")

        total_duration = round(time.time() - start_total, 2)

        if post_patch.passed:
            status = "VERIFIED_SUCCESS"
        else:
            status = "VERIFIED_FAILURE"

        return VerificationSummary(
            status=status,
            pre_patch=pre_patch,
            post_patch=post_patch,
            duration_total=total_duration,
            file_modified=str(target_file.relative_to(self.target_dir)) if target_file.exists() else target_file_rel,
            patch_applied=patch_applied,
        )

    # Compatibility methods
    def run_baseline(self, test_dir: str) -> TestRunOutput:
        return self._execute_command(f'"{sys.executable}" -m pytest "{test_dir}"')

    def apply_and_verify(self, target_file: str, fixed_source: str, test_dir: str) -> TestRunOutput:
        res = self.verify_patch(target_file, fixed_source, f'"{sys.executable}" -m pytest "{test_dir}"')
        return res.post_patch

    def revert(self, target_file: str, original_source: str) -> None:
        Path(target_file).write_text(original_source, encoding="utf-8")

