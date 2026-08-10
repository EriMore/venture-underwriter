# Technical and scientific diligence

## Claim tree

For each claimed capability decompose:

1. system or intervention definition;
2. causal or technical mechanism;
3. input and data assumptions;
4. component performance;
5. integrated performance;
6. behavior in the intended environment;
7. safety, reliability, and failure modes;
8. reproducibility and independent validation;
9. scale-up, quality, manufacturing, or operational readiness;
10. regulatory and commercial claim permitted by the evidence.

Do not let a benchmark on one component stand in for end-to-end utility.

## Software and AI

Inspect architecture, boundaries, failure domains, dependencies, observability, tests, incidents, security, privacy, data rights, cost scaling, latency, availability, and operational burden.

For AI systems require:

- task and decision definition;
- representative evaluation set with provenance;
- baseline and ablation comparisons;
- leakage and contamination analysis;
- metric selection tied to costs of error;
- calibration and subgroup performance;
- robustness under site, time, policy, and distribution shift;
- human-review and abstention behavior;
- prompt injection, tool abuse, exfiltration, and misuse testing;
- inference cost, latency, provider concentration, and substitution plan;
- monitoring and post-deployment learning.

A model guarantee under stated assumptions is not performance under real-world shift.

## Hardware, climate, energy, aerospace, and industrial systems

Use technology-readiness and manufacturing-readiness concepts but inspect the evidence behind the level. Test:

- physics and engineering feasibility;
- lab, relevant-environment, and operational demonstrations;
- tolerances, degradation, reliability, maintainability, and safety;
- bill of materials and supplier concentration;
- yield, throughput, tooling, certification, installation, and service;
- warranty, returns, spares, working capital, and project-finance needs;
- learning curves and scale assumptions;
- environmental and regulatory constraints.

## Biotechnology and therapeutics

Require a target-product profile or equivalent decision frame. Evaluate:

- biological rationale and causal chain;
- population, comparator, endpoint, effect size, and clinical relevance;
- sample provenance, consent, representativeness, assay validity, batch effects, and missingness;
- protocol preregistration, controls, randomization, blinding, multiplicity, power, and analysis population;
- raw data, code, negative results, replication, and independent execution;
- translational gap between model system and human disease;
- safety, pharmacology, biomarkers, manufacturability, and CMC;
- regulatory interactions and development pathway;
- capital and time to each value-inflecting milestone;
- standard of care and competitive pipeline.

Distinguish research-use estimation, clinical decision support, diagnostic claims, and therapeutic claims.

## Intellectual property and data rights

Check chain of title, employee and contractor assignments, university obligations, licenses, open-source terms, background IP, field and geography restrictions, patentability, freedom to operate, trade-secret controls, dataset rights, consent, model-training rights, and enforceability.

Patent count is not defensibility. A data moat requires lawful, durable, difficult-to-reproduce access and a learning loop that improves outcomes.

## Reproducibility standard

Record environment, versions, raw inputs, preprocessing, exclusions, parameters, seeds, evaluation code, and deviations. If the result cannot be reproduced, treat it as a company claim or limited observation—not validated truth.
