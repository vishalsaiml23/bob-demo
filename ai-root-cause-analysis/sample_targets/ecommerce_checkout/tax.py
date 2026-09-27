"""
E-Commerce Tax Module
Computes sales tax on a taxable subtotal.
Raises ValueError if a negative subtotal is provided.
"""
from __future__ import annotations

DEFAULT_TAX_RATE: float = 0.08


def calculate_sales_tax(taxable_amount: float, rate: float = DEFAULT_TAX_RATE) -> float:
    """
    Calculate sales tax for the given taxable amount.

    Raises:
        ValueError: If taxable_amount is negative.
    """
    if taxable_amount < 0:
        raise ValueError(
            f"Taxable subtotal cannot be negative. Got: {taxable_amount:.2f}. "
            "Check that the applied discount does not exceed the order subtotal."
        )
    if not (0.0 <= rate <= 1.0):
        raise ValueError(f"Tax rate must be between 0 and 1. Got: {rate}")
    return round(taxable_amount * rate, 2)
