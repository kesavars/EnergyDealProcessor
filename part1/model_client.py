"""Model-facing functions for extraction and credit tool calling."""

from __future__ import annotations

import json
from typing import Any

from openai import OpenAI

from .credit_check import check_credit
from .models import DealExtraction
from .prompts import CREDIT_TOOL_USER, EXTRACT_SYSTEM, EXTRACT_USER_TEMPLATE

CHECK_CREDIT_TOOL_SCHEMA: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "check_credit",
        "description": "Run mock credit decision for a counterparty and deal volume (MMBtu).",
        "parameters": {
            "type": "object",
            "properties": {
                "counterparty_name": {"type": "string"},
                "volume_mmbtu": {"type": "number"},
            },
            "required": ["counterparty_name", "volume_mmbtu"],
            "additionalProperties": False,
        },
    },
}


def extract_deal_with_model(openai_client: OpenAI, model_name: str, deal_memo_text: str) -> DealExtraction:
    """Call the model once and parse a structured deal."""
    completion = openai_client.beta.chat.completions.parse(
        model=model_name,
        messages=[
            {"role": "system", "content": EXTRACT_SYSTEM},
            {"role": "user", "content": EXTRACT_USER_TEMPLATE.format(memo=deal_memo_text)},
        ],
        response_format=DealExtraction,
    )
    parsed_deal = completion.choices[0].message.parsed
    if parsed_deal is None:
        raise ValueError("model returned no structured deal")
    return parsed_deal


def run_credit_tool_call(
    openai_client: OpenAI,
    model_name: str,
    buyer_name: str,
    deal_volume_mmbtu: float,
) -> dict[str, Any]:
    """Force the model to call check_credit, then execute local mock."""
    messages = [
        {
            "role": "user",
            "content": CREDIT_TOOL_USER.format(buyer=buyer_name, volume_mmbtu=deal_volume_mmbtu),
        }
    ]
    response = openai_client.chat.completions.create(
        model=model_name,
        messages=messages,
        tools=[CHECK_CREDIT_TOOL_SCHEMA],
        tool_choice={"type": "function", "function": {"name": "check_credit"}},
    )

    assistant_message = response.choices[0].message
    if not assistant_message.tool_calls:
        raise RuntimeError("Expected check_credit tool call from model")

    first_tool_call = assistant_message.tool_calls[0]
    if first_tool_call.function.name != "check_credit":
        raise RuntimeError(f"Unexpected tool requested: {first_tool_call.function.name}")

    try:
        tool_arguments = json.loads(first_tool_call.function.arguments)
    except json.JSONDecodeError as exception:
        raise ValueError(f"Malformed tool arguments JSON: {exception}") from exception

    counterparty_name = tool_arguments.get("counterparty_name")
    volume_mmbtu = tool_arguments.get("volume_mmbtu")
    if counterparty_name is None or volume_mmbtu is None:
        raise ValueError("Tool call missing counterparty_name or volume_mmbtu")

    return check_credit(str(counterparty_name), float(volume_mmbtu))
