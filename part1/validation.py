"""Deterministic validations for extracted deals."""

from __future__ import annotations

from datetime import datetime

from .models import DealExtraction


def _parse_iso_date(field_name: str, value: str, flags: list[str]) -> datetime | None:
    try:
        return datetime.strptime(value.strip()[:10], "%Y-%m-%d")
    except (ValueError, TypeError):
        flags.append(f"invalid_date:{field_name}")
        return None


def validate_deal_fields(extracted_deal: DealExtraction) -> list[str]:
    """Validate required fields and internal consistency."""
    validation_flags: list[str] = list(extracted_deal.observed_anomalies)

    required_text_fields = [
        ("reference", extracted_deal.reference),
        ("seller", extracted_deal.seller),
        ("buyer", extracted_deal.buyer),
        ("commodity", extracted_deal.commodity),
        ("delivery_point", extracted_deal.delivery_point),
        ("payment_terms", extracted_deal.payment_terms),
        ("governing_law", extracted_deal.governing_law),
        ("confirmed_by", extracted_deal.confirmed_by),
    ]
    for field_name, field_value in required_text_fields:
        if not field_value or not str(field_value).strip():
            validation_flags.append(f"missing_or_empty:{field_name}")

    if extracted_deal.volume_mmbtu <= 0:
        validation_flags.append("anomaly:volume_non_positive")
    if extracted_deal.price_usd_per_mmbtu <= 0:
        validation_flags.append("anomaly:price_non_positive")

    delivery_start = _parse_iso_date("delivery_start", extracted_deal.delivery_start, validation_flags)
    delivery_end = _parse_iso_date("delivery_end", extracted_deal.delivery_end, validation_flags)
    _ = _parse_iso_date("date", extracted_deal.date, validation_flags)
    if delivery_start and delivery_end and delivery_start > delivery_end:
        validation_flags.append("inconsistent:delivery_start_after_end")

    expected_total_value = extracted_deal.volume_mmbtu * extracted_deal.price_usd_per_mmbtu
    if expected_total_value > 0 and extracted_deal.total_value_usd > 0:
        relative_difference = abs(extracted_deal.total_value_usd - expected_total_value) / expected_total_value
        if relative_difference > 0.02:
            validation_flags.append(
                f"inconsistent:total_value_usd ({extracted_deal.total_value_usd}) "
                f"vs volume*price ({expected_total_value:.2f})"
            )

    return sorted(set(validation_flags))
