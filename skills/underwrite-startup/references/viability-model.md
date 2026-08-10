# Viability model

## Gates before scores

Evaluate each gate as pass, conditional pass, fail, or insufficient evidence:

- mandate and conflict;
- legality and regulatory plausibility;
- founder integrity and disclosure quality;
- ownership and IP chain;
- consent, privacy, data rights, and security;
- scientific or technical premise validity;
- financing survival to the next truth-revealing milestone;
- proposed security and governance acceptability.

A failed required gate cannot be averaged away.

## Dimension scorecard

Recommended dimensions:

- founder learning velocity and integrity;
- problem importance and observed behavior;
- product advantage and mechanism;
- customer pull and product-market fit;
- market size, structure, reachability, and timing;
- competitive differentiation and defensibility;
- scalability and incremental economics;
- technical or scientific feasibility;
- go-to-market repeatability;
- financing path and capital efficiency;
- legal, regulatory, IP, security, and governance quality;
- valuation and expected fund contribution.

For each dimension record:

- score from 0 to 5;
- confidence from 0 to 1;
- stage- and decision-specific weight;
- evidence IDs;
- counterevidence;
- limiting assumptions.

Use:

`confidence-adjusted score = Σ(weight × score × confidence) ÷ Σ(weight)`

Also report raw weighted score and confidence coverage. A low adjusted score can result from weak quality, weak evidence, or both; keep them distinguishable.

## Bayesian discipline

Use base rates when a defensible reference class exists. For a material hypothesis H:

1. Define H and its forecast horizon.
2. Record the prior or qualitative base-rate view.
3. Identify likelihood of observed evidence under H and under plausible alternatives.
4. Discount non-independent evidence.
5. Update the belief and record sensitivity to the prior.
6. Do not present a numerical posterior without calibration support.

## Correlated risk

Do not multiply naive independent success probabilities when risks share causes. Examples:

- product performance, retention, and sales may share a bad problem definition;
- technical delay, burn, next-round probability, and dilution share financing risk;
- regulation, adoption, and reimbursement share policy risk;
- manufacturing yield, working capital, warranty, and gross margin share scale-up risk.

Model common-cause scenarios or a dependency graph.

## Decision experiments

Rank new evidence by expected value of information:

`EVSI ≈ expected improvement in decision value after sample information - experiment cost - delay cost`

Prefer experiments that are diagnostic, fast, ethically and legally valid, hard to game, and connected to an explicit decision threshold.

## Verdict vector

Return separate statuses for:

- founder pursuit;
- company viability;
- venture scalability;
- current fundability;
- target-fund fit;
- offered price and terms.

Allowed statuses are defined in `SKILL.md`. Include confidence, decisive evidence, failure mode, and change-of-mind conditions for each.
