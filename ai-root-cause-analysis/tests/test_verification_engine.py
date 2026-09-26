"""
Tests for VerificationEngine sandbox execution.
"""
from pathlib import Path
from rca_engine.verification_engine import VerificationEngine


def test_verification_engine_ecommerce_remediation():
    base_dir = Path(__file__).parent.parent
    target_dir = base_dir / "sample_targets" / "ecommerce_checkout"

    verifier = VerificationEngine(target_dir)

    discount_file = target_dir / "discount.py"
    orig_content = discount_file.read_text(encoding="utf-8")

    fixed_content = orig_content.replace(
        "return round(total_discount, 2)",
        "return round(min(total_discount, subtotal), 2)"
    )

    summary = verifier.verify_patch(
        target_file_rel="discount.py",
        fixed_code=fixed_content,
        test_command="python -m pytest test_checkout.py"
    )

    assert summary.status == "VERIFIED_SUCCESS"
    assert summary.pre_patch.passed is False
    assert summary.pre_patch.exit_code != 0
    assert summary.post_patch.passed is True
    assert summary.post_patch.exit_code == 0
    # Confirm file was reverted to pristine condition
    assert discount_file.read_text(encoding="utf-8") == orig_content
