# Venture Underwriter

Venture Underwriter is a Codex plugin for evidence-traceable startup underwriting. It combines live contextual research, stage- and sector-specific diligence, deterministic financial analysis, adversarial thesis testing, and public-evidence models of leading venture funds.

It separates five decisions that are often collapsed: whether the founder should pursue the company, whether the company can become viable, whether it can become venture-scale, whether a particular fund can rationally invest, and whether the offered security and price are attractive.

## Capabilities

- Validate handoffs from `compile-startup-case`
- Research current market, competition, timing, geography, regulation, technology, science, financing, and fund context
- Test problem, product, customer, team, market, moat, scalability, economics, and capital requirements
- Apply software, AI, marketplace, consumer, fintech, biotechnology, healthcare, hardware, climate, industrial, and deep-tech diligence modules
- Model confidence-adjusted scorecards without allowing scores to override fatal gates
- Calculate scenario proceeds, expected MOIC, IRR, dilution implications, fund contribution, and simple liquidation waterfalls
- Audit SaaS cohort retention and evidence ledgers
- Simulate likely fund questions and objections while distinguishing public evidence from inference
- Produce a verdict vector, thesis-destruction memo, IC report, and prioritized experiment plan

## Requirements

- Codex desktop or a Codex installation that supports plugins and skills
- Python 3.11 or newer
- Git
- Internet access during a live underwriting run when current external context is required

The deterministic tools use only Python's standard library.

## Local installation

On Windows PowerShell:

```powershell
New-Item -ItemType Directory -Force -Path "$HOME\plugins" | Out-Null
git clone https://github.com/EriMore/venture-underwriter.git "$HOME\plugins\venture-underwriter"
python "$HOME\plugins\venture-underwriter\scripts\register_local_plugin.py"
codex plugin add venture-underwriter@personal
```

On macOS or Linux:

```bash
mkdir -p "$HOME/plugins"
git clone https://github.com/EriMore/venture-underwriter.git "$HOME/plugins/venture-underwriter"
python3 "$HOME/plugins/venture-underwriter/scripts/register_local_plugin.py"
codex plugin add venture-underwriter@personal
```

The registration script safely creates or updates `~/.agents/plugins/marketplace.json`, preserves unrelated entries, and backs up an existing marketplace. The default personal marketplace is discovered implicitly; do not run `codex plugin marketplace add` for it.

Start a new Codex task after installation.

## Recommended companion plugin

Install `compile-startup-case` first when the input is an early Canon or unstructured founder material:

```powershell
git clone https://github.com/EriMore/compile-startup-case.git "$HOME\plugins\compile-startup-case"
python "$HOME\plugins\compile-startup-case\scripts\register_local_plugin.py"
codex plugin add compile-startup-case@personal
```

Venture Underwriter can accept incomplete material directly, but it must return wider uncertainty and may recommend compiling the case first.

## Updating

```powershell
git -C "$HOME\plugins\venture-underwriter" pull --ff-only
python "$HOME\plugins\venture-underwriter\scripts\register_local_plugin.py"
codex plugin add venture-underwriter@personal
```

Start a new Codex task after reinstalling.

## Use

```text
Use $underwrite-startup to independently research and underwrite this startup case as of today.
```

Other useful requests:

```text
Decide whether this is worth pursuing for the founder, even if it is not venture-backable.
Underwrite this financing at the proposed SAFE cap and show the sensitivity.
Model likely objections from a16z, YC, Sequoia, Khosla Ventures, and General Catalyst using public evidence.
Run a thesis-destruction pass and design the cheapest decisive experiments.
```

## Deterministic utility

```powershell
python skills\underwrite-startup\scripts\underwriting_cli.py --help
python skills\underwrite-startup\scripts\underwriting_cli.py validate-case --case startup-case.json --strict
python skills\underwrite-startup\scripts\underwriting_cli.py score --input scorecard.json
python skills\underwrite-startup\scripts\underwriting_cli.py returns --input scenarios.json
python skills\underwrite-startup\scripts\underwriting_cli.py waterfall --input waterfall.json
python skills\underwrite-startup\scripts\underwriting_cli.py cohorts --input cohorts.csv
python skills\underwrite-startup\scripts\underwriting_cli.py audit-evidence --input evidence.json
```

## Development validation

```powershell
python -m unittest discover -s tests -v
python scripts\check_contract_compatibility.py --compile-root ..\compile-startup-case
```

Validate the skill and plugin with the `quick_validate.py` and `validate_plugin.py` utilities bundled with Codex's `skill-creator` and `plugin-creator` system skills.

## Important limitations

The plugin cannot reconstruct confidential investment-committee systems or guarantee what a specific partner will decide. Its fund models are dated representations of explicit public evidence, observed patterns, and clearly labeled inference. Startup outcomes are path-dependent, private-company valuations are security-specific, and forecasts remain uncertain even when the analysis is rigorous.

This plugin does not provide legal, tax, accounting, medical, scientific-regulatory, or investment advice. Obtain qualified professional review where those decisions are material.
