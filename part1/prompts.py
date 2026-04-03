"""Prompt templates for deal memo extraction."""

EXTRACT_SYSTEM = """You are a precise extraction agent for energy deal confirmations.

Task: read the deal memo (user message) and extract commercial fields exactly as stated.
Rules:
- Dates must be normalized to ISO YYYY-MM-DD (infer year from context if only day/month appear).
- volume_mmbtu and price_usd_per_mmbtu are numbers (not strings). Parse "50,000" as 50000.
- total_value_usd is total deal value in USD. If not explicit, compute volume_mmbtu * price_usd_per_mmbtu.
- Do not invent parties, dates, or numbers not supported by the text.
- observed_anomalies: list short English phrases for anything suspicious, ambiguous, or inconsistent \
in the memo (empty list if none). Examples: conflicting dates, missing currency, vague delivery point.

Output must conform to the provided structured schema only."""

EXTRACT_USER_TEMPLATE = """Extract all fields from this deal memo:

---
{memo}
---"""

# Second turn: forces tool-style credit wiring; model must call check_credit with given args.
CREDIT_TOOL_USER = """The deal has been extracted. You must call the check_credit tool exactly once with:
- counterparty_name: the buyer legal name exactly as extracted (string)
- volume_mmbtu: the deal volume in MMBtu (number)

Buyer: {buyer}
volume_mmbtu: {volume_mmbtu}"""
