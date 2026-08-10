---
name: underwrite-startup
description: Conduct independent, source-traceable startup underwriting from a structured startup case, Canon, pitch deck, product evidence, metrics, financials, technical or scientific materials, and live contextual research. Evaluate founder pursuit, company viability, venture scalability, target-fund fit, competitive position, timing, financing, valuation, security economics, and expected fund contribution; produce a detailed verdict, falsification plan, fund-response simulation, and investment-committee report. Use when deciding whether a startup is worth pursuing, funding, repricing, diligencing, or presenting to venture investors.
---

# Underwrite Startup

Underwrite a distribution of contingent outcomes, not a pitch narrative. Separate founder-pursuit, company-viability, venture-scale, fund-fit, and price-attractiveness verdicts. Make every material conclusion traceable to evidence and time.

## Non-negotiable boundaries

- Do not claim access to confidential fund scoring systems or predict a partner's decision with certainty.
- Distinguish public fund evidence, observed investment-pattern inference, general venture economics, and speculation.
- Treat the company Canon as the founder-side definition, not independent validation.
- Preserve unknowns and contradictory evidence.
- Do not let a weighted score override a fatal gate.
- Do not perform arithmetic in prose when a deterministic script covers it.
- Do not use stale market, fund, competitor, regulation, technology-cost, scientific, or comparable data without fresh verification.
- Do not contact customers, references, founders, or private systems without explicit authorization in the case.
- State when available evidence cannot support a bounded verdict.

## Intake and gate

1. Prefer `startup-case.json` conforming to `assets/startup-case.schema.json`.
2. If only raw materials exist, recommend `$compile-startup-case`; proceed directly only when the user explicitly wants a bounded underwrite from incomplete materials.
3. Run `scripts/underwriting_cli.py validate-case`.
4. Read `references/research-and-source-policy.md` and create an as-of-date research plan.
5. Confirm the decision perspectives, forecast horizons, proposed financing, and target funds.
6. Apply mandate, legality, integrity, conflict, data-rights, scientific-validity, and financing-survival gates before scoring.

## Build the evidence graph

For every material claim record:

- prior or base-rate view;
- supporting and contradicting evidence;
- source independence, directness, reliability, applicability, and recency;
- alternative explanations;
- posterior qualitative belief or calibrated probability when available;
- correlation with other risks;
- cheapest decision-changing evidence;
- advance, reconstruct, defer, and kill thresholds.

Read `references/underwriting-doctrine.md` and `references/viability-model.md`.

For a deep fund-by-fund or institution-wide analysis, search `references/venture-underwriting-compendium.md` by its numbered headings, fund name, sector, formula, or source ID. The compendium is an evidence snapshot current through 2026-08-10; refresh every time-sensitive claim rather than treating the snapshot as live truth. Avoid loading the entire compendium when one routed section is sufficient.

## Run independent workstreams

Complete relevant lanes independently before synthesis:

1. founder, team, integrity, and organizational capability;
2. problem, product, customer behavior, and product-market fit;
3. market structure, competition, substitutes, and timing;
4. commercial model, unit economics, scalability, and capital intensity;
5. technology, data, security, science, IP, regulation, and manufacturing;
6. financial quality, cap table, legal terms, governance, and financing path;
7. valuation, security waterfall, dilution, scenario returns, and fund contribution;
8. target-fund mandate and public-evidence fit.

Use `references/sector-modules.md` to select sector metrics. Use `references/technical-scientific-diligence.md` for technical or scientific cases. Keep bull, bear, evidence-audit, and base-case analyses separate until they have committed findings.

## Research current context

Research primary sources first and corroborate material claims. Cover current competitors, substitutes, failed predecessors, financings, exits, regulation, technology costs, supply chains, talent, geography, macro capital conditions, scientific literature, and target-fund activity as applicable. Timestamp every volatile fact and assign a refresh horizon.

Read `references/market-timing-competition.md`. Do not substitute a static market map for dynamic entry timing, response, financing, and policy scenarios.

## Compute, do not narrate

Use `scripts/underwriting_cli.py` for:

- confidence-adjusted dimension scores and gate enforcement;
- scenario proceeds, expected MOIC, fund contribution, and time-sensitive IRR;
- simple non-participating preferred liquidation waterfalls;
- SaaS cohort retention from CSV;
- evidence-ledger integrity and temporal-expiry audits.

Read `references/economics-valuation.md` before interpreting calculated outputs. Model the actual security and dilution path rather than headline post-money valuation.

## Simulate fund feedback carefully

Read `references/fund-models.md`. For each requested fund report:

- explicit public mandate and process evidence;
- observed pattern supported by dated examples;
- inferred economic relevance;
- likely attractions, objections, questions, and requested proof;
- stage, sector, geography, check-size, ownership, portfolio-conflict, and timing fit;
- confidence and evidence date;
- what remains confidential or unknowable.

Use "consistent with public evidence," not "the fund will decide."

## Synthesize the verdict

Read `references/decision-instruments.md` and produce:

1. executive verdict vector;
2. fatal gates and limiting constraints;
3. evidence-weighted findings by dimension;
4. bull, base, bear, and failure scenarios;
5. company viability, venture scalability, current fundability, target-fund fit, and price-attractiveness opinions;
6. valuation, dilution, waterfall, return, and fund-contribution analysis where financing terms exist;
7. strongest counterthesis and unresolved dissent;
8. prioritized experiments ranked by expected value of information;
9. explicit conditions that change the verdict;
10. source, assumption, contradiction, missing-data, and calculation ledgers;
11. research cutoff, temporal refresh needs, model version, and limitations.

Allowed top-level statuses: `go`, `conditional_go`, `experiment_before_deciding`, `reconstruct`, `bootstrap_or_non_vc`, `defer`, `do_not_pursue`, and `insufficient_evidence`.

## Decision hygiene and calibration

Read `references/calibration-and-bias.md` before finalizing. Keep identity-sensitive analysis causally relevant, declare conflicts, document overrides, preserve dissent, and avoid false numerical precision. A probability is permitted only when the prediction target, horizon, reference class, calibration method, and interval are defined.

## Quality gates

- Every material external fact has a source and as-of date.
- Every material company claim is labeled by evidence status.
- All deterministic outputs reproduce from included inputs.
- Missingness and contradictions are visible.
- Stage and sector determine evidence expectations.
- Fatal gates remain separate from scores.
- Target-fund simulations distinguish explicit evidence from inference.
- The report states what would change its mind.
- The action plan includes thresholds, owners, costs, time, and downstream decisions.
- The final verdict answers the specified decision, not a generic "good startup" question.
