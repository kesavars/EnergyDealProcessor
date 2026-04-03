# Part 2: Real-Time Credit Risk Alerting (4-Week Plan)

I would extend the current deal-processing workflow so every incoming deal is screened for credit risk before it is commercially confirmed. The intention is to move from reactive monitoring to early warning: if a deal is likely to push exposure beyond agreed limits, the team should know in minutes, not hours.

## What I would build

I would keep the current extraction and database logging process, and add a focused risk layer around it:

1. **Exposure Calculator (new):** computes projected exposure per counterparty using current open exposure plus the incoming deal value/volume.
2. **Limit Policy Service (new):** stores and evaluates limit rules by counterparty group, product, and approval tier.
3. **Counterparty Event Feed (new):** ingests recent payment issues, disputes, and operational incidents from internal records.
4. **Alert Decision Engine (new):** produces an alert outcome (`info`, `warning`, `critical`) with plain-English reason codes.
5. **Notification + Audit (new):** sends alerts to Slack/email and records every decision in a `risk_alerts` table for audit and post-trade review.

## Flow

`Incoming memo -> existing extraction -> exposure + policy + event checks -> alert decision -> notify desk + persist audit`

## What I would build first (Week 1)

Week 1 should deliver a minimal but commercially useful release:

- Calculate projected exposure using one trusted source of open exposure.
- Evaluate against one configurable limit per counterparty.
- Push a clear Slack alert when projected exposure crosses the threshold.
- Save the decision and rule inputs in `risk_alerts`.

This gives the desk immediate decision support while we continue improving rule depth and data coverage in weeks 2-4.

## Key risks

- **Counterparty identity mismatches:** inconsistent naming can split exposure totals.  
  **Mitigation:** canonical counterparty IDs and mandatory mapping checks.
- **Delayed upstream data:** stale exposure or incident data can create false confidence.  
  **Mitigation:** freshness timestamps, timeout guards, and “data stale” warning states.
- **Alert fatigue:** too many low-quality alerts reduce trust.  
  **Mitigation:** threshold tuning, suppression windows, and weekly calibration with traders.
- **Unclear ownership:** risk limits without a clear owner become disputed quickly.  
  **Mitigation:** assign policy ownership and a defined escalation path.

## One pushback / clarification

Before implementation starts, I would ask for a single decision owner for limit policy and overrides (for example, Head of Risk or designated credit officer). Without that, alerts may be technically correct but operationally ineffective because nobody has clear authority to act.
