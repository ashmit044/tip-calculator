"""Tip & Bill Splitter Calculation Engine.

Provides simple Python functions to calculate tip amounts, total bills with tax,
and individual cost splits per person.
"""

from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Dict


_CENT = Decimal("0.01")


def _as_money(value: float, field_name: str) -> Decimal:
    """Convert a user-supplied amount into a two-decimal-place currency value."""
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError) as error:
        raise ValueError(f"{field_name} must be a valid number.") from error

    if not amount.is_finite():
        raise ValueError(f"{field_name} must be a finite number.")
    return amount.quantize(_CENT, rounding=ROUND_HALF_UP)


def parse_split_weights(value: str, num_people: int) -> list[Decimal] | None:
    """Parse comma-separated relative shares, or return None for an equal split."""
    if not isinstance(value, str):
        raise ValueError("Share weights must be entered as comma-separated numbers.")
    if not value.strip():
        return None
    parts = [part.strip() for part in value.split(",")]
    if len(parts) != num_people:
        raise ValueError(f"Enter exactly {num_people} comma-separated share weights.")
    try:
        weights = [Decimal(part) for part in parts]
    except (InvalidOperation, ValueError) as error:
        raise ValueError("Share weights must be valid numbers.") from error
    if any(not weight.is_finite() or weight < 0 for weight in weights):
        raise ValueError("Share weights must be finite and non-negative.")
    if not any(weights):
        raise ValueError("At least one share weight must be greater than zero.")
    return weights

def calculate_tip_and_split(
    bill_amount: float,
    tip_percentage: float = 15.0,
    tax_percentage: float = 0.0,
    num_people: int = 1,
    split_weights: list[Decimal] | None = None,
) -> Dict[str, Any]:
    """Calculate total bill, tip amount, tax amount, and split per person."""
    bill = _as_money(bill_amount, "Bill amount")
    tip_rate = _as_money(tip_percentage, "Tip percentage")
    tax_rate = _as_money(tax_percentage, "Tax percentage")

    if bill < 0:
        raise ValueError("Bill amount cannot be negative.")
    if tip_rate < 0:
        raise ValueError("Tip percentage cannot be negative.")
    if tax_rate < 0:
        raise ValueError("Tax percentage cannot be negative.")
    if (
        isinstance(num_people, bool)
        or not isinstance(num_people, int)
        or num_people <= 0
    ):
        raise ValueError("Number of people must be a positive whole number.")
    if split_weights is None:
        weights = [Decimal(1)] * num_people
    else:
        if not isinstance(split_weights, (list, tuple)) or len(split_weights) != num_people:
            raise ValueError("Share weights must include one value per person.")
        try:
            weights = [Decimal(str(weight)) for weight in split_weights]
        except (InvalidOperation, ValueError) as error:
            raise ValueError("Share weights must be valid numbers.") from error
        if any(not weight.is_finite() or weight < 0 for weight in weights):
            raise ValueError("Share weights must be finite and non-negative.")
        if not any(weights):
            raise ValueError("At least one share weight must be greater than zero.")

    # Compute individual monetary components
    tax_amount = (bill * tax_rate / 100).quantize(_CENT, rounding=ROUND_HALF_UP)
    subtotal = bill + tax_amount
    tip_amount = (subtotal * tip_rate / 100).quantize(_CENT, rounding=ROUND_HALF_UP)
    total_bill = subtotal + tip_amount

    # Weighted largest-remainder allocation keeps the shares exact to the cent.
    per_person_total = (total_bill / num_people).quantize(_CENT, rounding=ROUND_HALF_UP)
    per_person_tip = (tip_amount / num_people).quantize(_CENT, rounding=ROUND_HALF_UP)
    per_person_subtotal = (subtotal / num_people).quantize(_CENT, rounding=ROUND_HALF_UP)
    total_cents = int(total_bill * 100)
    weight_total = sum(weights)
    exact_cent_shares = [Decimal(total_cents) * weight / weight_total for weight in weights]
    cent_shares = [int(share) for share in exact_cent_shares]
    remaining_cents = total_cents - sum(cent_shares)
    remainder_order = sorted(
        range(num_people),
        key=lambda index: exact_cent_shares[index] - cent_shares[index],
        reverse=True,
    )
    for index in remainder_order[:remaining_cents]:
        cent_shares[index] += 1
    per_person_shares = [float(Decimal(cents) / 100) for cents in cent_shares]
    split_percentages = [float(weight * 100 / weight_total) for weight in weights]

    return {
        "original_bill": float(bill),
        "tax_percentage": float(tax_rate),
        "tax_amount": float(tax_amount),
        "subtotal": float(subtotal),
        "tip_percentage": float(tip_rate),
        "tip_amount": float(tip_amount),
        "total_bill": float(total_bill),
        "num_people": num_people,
        "per_person_total": float(per_person_total),
        "per_person_tip": float(per_person_tip),
        "per_person_subtotal": float(per_person_subtotal),
        "per_person_shares": per_person_shares,
        "split_percentages": split_percentages,
    }
