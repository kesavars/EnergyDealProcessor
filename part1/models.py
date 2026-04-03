"""Data models and output helpers for Part 1."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class DealExtraction(BaseModel):
    """Structured extraction returned by the model."""

    reference: str = Field(description="Deal reference / ID")
    date: str = Field(description="Confirmation date in YYYY-MM-DD")
    seller: str
    buyer: str
    commodity: str
    volume_mmbtu: float
    delivery_start: str = Field(description="YYYY-MM-DD")
    delivery_end: str = Field(description="YYYY-MM-DD")
    delivery_point: str
    price_usd_per_mmbtu: float
    total_value_usd: float
    payment_terms: str
    governing_law: str
    confirmed_by: str
    observed_anomalies: list[str] = Field(
        default_factory=list,
        description="Potential issues observed by the model",
    )


def build_final_output(deal: DealExtraction, validation_flags: list[str]) -> dict[str, Any]:
    """Return the final payload shape required by the prompt."""
    return {
        "reference": deal.reference,
        "date": deal.date,
        "seller": deal.seller,
        "buyer": deal.buyer,
        "commodity": deal.commodity,
        "volume_mmbtu": deal.volume_mmbtu,
        "delivery_start": deal.delivery_start,
        "delivery_end": deal.delivery_end,
        "delivery_point": deal.delivery_point,
        "price_usd_per_mmbtu": deal.price_usd_per_mmbtu,
        "total_value_usd": deal.total_value_usd,
        "payment_terms": deal.payment_terms,
        "governing_law": deal.governing_law,
        "confirmed_by": deal.confirmed_by,
        "validation_flags": validation_flags,
    }


def build_extraction_failure_output(error_message: str) -> dict[str, Any]:
    """Return a safe fallback response when extraction fails."""
    return {
        "reference": "",
        "date": "",
        "seller": "",
        "buyer": "",
        "commodity": "",
        "volume_mmbtu": 0.0,
        "delivery_start": "",
        "delivery_end": "",
        "delivery_point": "",
        "price_usd_per_mmbtu": 0.0,
        "total_value_usd": 0.0,
        "payment_terms": "",
        "governing_law": "",
        "confirmed_by": "",
        "validation_flags": [f"extraction_failed:{error_message}"],
        "credit_check": {
            "counterparty": "",
            "volume": 0.0,
            "status": "rejected",
            "message": "extraction did not complete; credit check skipped",
        },
    }
