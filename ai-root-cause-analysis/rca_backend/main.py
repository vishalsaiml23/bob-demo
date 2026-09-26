"""
FastAPI Backend Server for AI-Powered Root Cause Analysis (IBM Bob 2.0).
Provides REST API endpoints for repository scanning, agent orchestration,
patch synthesis, sandbox verification, and report export.
"""

from __future__ import annotations
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from rca_engine.ast_analyzer import CodebaseScanner
from rca_engine.bob_agent import BobAgentCoordinator
from rca_engine.verification_engine import VerificationEngine
from rca_engine.report_generator import RCAReportGenerator

app = FastAPI(
    title="AI-Powered Root Cause Analysis API",
    description="Backend orchestration service for IBM Bob 2.0 autonomous agent RCA workflow.",
    version="2.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).parent.parent.resolve()


class ScanRequest(BaseModel):
    repo_path: Optional[str] = Field(default=None, description="Absolute or relative path to target repository")


class AnalyzeRequest(BaseModel):
    repo_path: Optional[str] = None
    bug_report: str = Field(..., description="Description of the bug or issue")
    stack_trace: Optional[str] = Field(default=None, description="Optional stack trace or error log")


class VerifyRequest(BaseModel):
    repo_path: Optional[str] = None
    target_file_rel: str = Field(..., description="Target file path relative to repo root")
    fixed_code: str = Field(..., description="Proposed replacement code")
    test_command: str = Field(..., description="Command to execute test suite (e.g. pytest)")


class ReportRequest(BaseModel):
    rca_payload: Dict[str, Any]
    verification: Optional[Dict[str, Any]] = None
    filename: Optional[str] = "RCA_REPORT.md"


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AI-Powered RCA Backend",
        "agent_core": "IBM Bob 2.0",
        "version": "2.0.0"
    }


@app.get("/api/scenarios")
def get_sample_scenarios():
    return [
        {
            "id": "ecommerce-discount-bug",
            "name": "E-Commerce Checkout: Invalid Discount Value & Negative Subtotal Crash",
            "repo_path": str(BASE_DIR / "sample_targets" / "ecommerce_checkout"),
            "language": "Python",
            "bug_report": "Customers checking out with both a percentage coupon (e.g. SAVE20) and a flat loyalty voucher (e.g. GIFT50) experience a 500 error at checkout. The order total calculates as negative, causing the tax calculation service to throw a ValueError.",
            "stack_trace": (
                "Traceback (most recent call last):\n"
                '  File "checkout.py", line 40, in process_checkout\n'
                "    tax_amount = calculate_sales_tax(taxable_subtotal)\n"
                '  File "tax.py", line 13, in calculate_sales_tax\n'
                "    raise ValueError(f'Taxable subtotal cannot be negative: received ${taxable_amount:.2f}')\n"
                "ValueError: Taxable subtotal cannot be negative: received $-2.00. Ensure upstream discount calculations do not exceed order total."
            ),
            "test_command": "python -m pytest test_checkout.py",
            "expected_culprit": "sample_targets/ecommerce_checkout/discount.py"
        }
    ]


@app.post("/api/scan")
def scan_repository(req: ScanRequest):
    target = Path(req.repo_path) if req.repo_path else BASE_DIR / "sample_targets" / "ecommerce_checkout"
    if not target.exists():
        raise HTTPException(status_code=404, detail=f"Directory not found: {target}")

    scanner = CodebaseScanner(target)
    analyses = scanner.scan()
    file_list = [
        {
            "path": k,
            "language": v.language,
            "line_count": v.line_count,
            "symbols_count": len(v.symbols),
            "symbols": [s.name for s in v.symbols]
        }
        for k, v in analyses.items()
    ]
    return {
        "repo_path": str(target),
        "total_files": len(analyses),
        "files": file_list
    }


@app.post("/api/analyze")
def analyze_root_cause(req: AnalyzeRequest):
    target = Path(req.repo_path) if req.repo_path else BASE_DIR / "sample_targets" / "ecommerce_checkout"
    if not target.exists():
        raise HTTPException(status_code=404, detail=f"Directory not found: {target}")

    scanner = CodebaseScanner(target)
    analyses = scanner.scan()

    if not analyses:
        raise HTTPException(status_code=400, detail="No source files found in target directory.")

    coordinator = BobAgentCoordinator(str(target))
    coordinator.initialize_with_analyses(analyses)

    rca_result = coordinator.run_full_rca(req.bug_report, req.stack_trace)
    return rca_result


@app.post("/api/verify")
def verify_patch(req: VerifyRequest):
    target = Path(req.repo_path) if req.repo_path else BASE_DIR
    verifier = VerificationEngine(target)

    summary = verifier.verify_patch(
        target_file_rel=req.target_file_rel,
        fixed_code=req.fixed_code,
        test_command=req.test_command
    )

    return {
        "status": summary.status,
        "duration_total": summary.duration_total,
        "file_modified": summary.file_modified,
        "patch_applied": summary.patch_applied,
        "pre_patch": {
            "passed": summary.pre_patch.passed,
            "exit_code": summary.pre_patch.exit_code,
            "stdout": summary.pre_patch.stdout,
            "stderr": summary.pre_patch.stderr,
            "duration_seconds": summary.pre_patch.duration_seconds
        },
        "post_patch": {
            "passed": summary.post_patch.passed,
            "exit_code": summary.post_patch.exit_code,
            "stdout": summary.post_patch.stdout,
            "stderr": summary.post_patch.stderr,
            "duration_seconds": summary.post_patch.duration_seconds
        }
    }


@app.post("/api/export-report")
def export_report(req: ReportRequest):
    md_content = RCAReportGenerator.generate_markdown(req.rca_payload, req.verification)
    reports_dir = BASE_DIR / "reports"
    saved_path = RCAReportGenerator.save_report(md_content, reports_dir, req.filename or "RCA_REPORT.md")

    return {
        "message": "Report generated and saved successfully",
        "saved_path": str(saved_path),
        "content_length": len(md_content),
        "markdown": md_content
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
