"""Part 1 processing service."""

from __future__ import annotations

from typing import Any

from openai import OpenAI

from .config import AppConfig
from .errors import to_safe_error_flag
from .model_client import extract_deal_with_model, run_credit_tool_call
from .models import build_extraction_failure_output, build_final_output
from .validation import validate_deal_fields

# Assumption (spec leaves counterparty unspecified): credit is run on the **buyer** (paying/counterparty risk).
CREDIT_COUNTERPARTY_ROLE = "buyer"


class DealMemoProcessor:
    """Coordinates extraction, validation, and credit checks."""

    def __init__(self, openai_client: OpenAI, model_name: str) -> None:
        self.openai_client = openai_client
        self.model_name = model_name

    def process(self, deal_memo_text: str) -> dict[str, Any]:
        """
        Pipeline:
        1) structured extraction
        2) deterministic validation
        3) tool-driven credit call
        """
        try:
            extracted_deal = extract_deal_with_model(
                self.openai_client, self.model_name, deal_memo_text
            )
        except Exception as exception:
            safe_error = to_safe_error_flag(exception)
            return build_extraction_failure_output(safe_error)

        validation_flags = validate_deal_fields(extracted_deal)
        final_output = build_final_output(extracted_deal, validation_flags)

        try:
            credit_result = run_credit_tool_call(
                openai_client=self.openai_client,
                model_name=self.model_name,
                buyer_name=extracted_deal.buyer,
                deal_volume_mmbtu=extracted_deal.volume_mmbtu,
            )
        except Exception as exception:
            safe_error = to_safe_error_flag(exception)
            credit_result = {
                "counterparty": extracted_deal.buyer,
                "volume": extracted_deal.volume_mmbtu,
                "status": "rejected",
                "message": f"credit_tool_failed:{safe_error}",
            }
            final_output["validation_flags"] = sorted(
                set(final_output["validation_flags"] + [f"credit_tool_failed:{safe_error}"])
            )

        final_output["credit_check"] = credit_result
        return final_output


def process_deal_memo(memo: str) -> dict[str, Any]:
    """Public function used by scripts and integrations."""
    config = AppConfig.from_env()
    processor = DealMemoProcessor(
        openai_client=OpenAI(api_key=config.openai_api_key),
        model_name=config.openai_model,
    )
    return processor.process(memo)


SAMPLE_MEMO = """DEAL CONFIRMATION
Date: 18 March 2026
Reference: ET-2026-0441
Seller: Gulf Power Trading LLC
Buyer: Meridian Energy Partners FZE

Commodity: Natural Gas
Volume: 50,000 MMBtu
Delivery Period: 1 April 2026 – 30 April 2026
Delivery Point: Title Transfer at Jebel Ali Hub
Price: USD 8.40 per MMBtu
Payment Terms: Net 5 business days after delivery
Governing Law: DIFC
Confirmed by: Ahmed Al-Farsi (Gulf Power Trading LLC)
"""


def main() -> None:
    import pprint
    import sys

    result = process_deal_memo(SAMPLE_MEMO)
    pprint.pprint(result)
    flags = result.get("validation_flags") or []
    if any(isinstance(f, str) and "authentication_failed" in f for f in flags):
        print(
            "\nHint: set a valid key in .env as OPENAI_API_KEY=sk-... "
            "(https://platform.openai.com/account/api-keys)",
            file=sys.stderr,
        )


if __name__ == "__main__":
    main()
