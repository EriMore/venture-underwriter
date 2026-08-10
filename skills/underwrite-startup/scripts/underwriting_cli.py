#!/usr/bin/env python3
"""Deterministic calculations and audits for Venture Underwriter."""

from __future__ import annotations

import argparse
import csv
import json
import math
import re
import sys
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Any


CONTRACT_VERSION = "1.0.0"
SCHEMA_ID = "urn:erimore:startup-case:1.0.0"


class UnderwritingError(ValueError):
    pass


def load_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise UnderwritingError(f"File not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise UnderwritingError(f"Invalid JSON in {path}: {exc}") from exc


def output_json(data: Any, path: str | None = None) -> None:
    payload = json.dumps(data, indent=2, ensure_ascii=False, sort_keys=False) + "\n"
    if path:
        Path(path).write_text(payload, encoding="utf-8")
    else:
        print(payload, end="")


def finite_number(value: Any, label: str) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise UnderwritingError(f"{label} must be numeric") from exc
    if not math.isfinite(number):
        raise UnderwritingError(f"{label} must be finite")
    return number


def validate_case(case: dict[str, Any], strict: bool = False) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    required = [
        "contract_version", "case_id", "as_of_date", "decision", "company", "maturity",
        "canonical_sources", "claims", "evidence", "contradictions", "known_unknowns",
        "interview", "permissions", "provenance",
    ]
    for key in required:
        if key not in case:
            errors.append(f"Missing required key: {key}")
    if errors:
        return errors, warnings
    if case.get("contract_version") != CONTRACT_VERSION:
        errors.append(f"Unsupported contract_version: {case.get('contract_version')}; expected {CONTRACT_VERSION}")
    if case.get("provenance", {}).get("schema_id") != SCHEMA_ID:
        errors.append(f"provenance.schema_id must be {SCHEMA_ID}")
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,63}", str(case.get("case_id", ""))):
        errors.append("Invalid case_id")

    def unique(items: list[dict[str, Any]], key: str, label: str) -> set[str]:
        values: set[str] = set()
        for item in items:
            value = item.get(key)
            if not value:
                errors.append(f"{label} entry missing {key}")
            elif value in values:
                errors.append(f"Duplicate {label} ID: {value}")
            else:
                values.add(value)
        return values

    source_ids = unique(case.get("canonical_sources", []), "source_id", "source")
    claim_ids = unique(case.get("claims", []), "claim_id", "claim")
    evidence_ids = unique(case.get("evidence", []), "evidence_id", "evidence")
    for source in case.get("canonical_sources", []):
        if not re.fullmatch(r"sha256:[a-f0-9]{64}", str(source.get("hash", ""))):
            errors.append(f"Source {source.get('source_id')} has invalid hash")
    for claim in case.get("claims", []):
        cid = claim.get("claim_id")
        for source_id in claim.get("source_ids", []):
            if source_id not in source_ids:
                errors.append(f"Claim {cid} references unknown source {source_id}")
        for evidence_id in claim.get("evidence_for", []) + claim.get("evidence_against", []):
            if evidence_id not in evidence_ids:
                errors.append(f"Claim {cid} references unknown evidence {evidence_id}")
        for dependency in claim.get("depends_on", []):
            if dependency not in claim_ids:
                errors.append(f"Claim {cid} depends on unknown claim {dependency}")
        if claim.get("epistemic_status") == "independently_verified" and not claim.get("independently_verified"):
            errors.append(f"Claim {cid} has inconsistent verification fields")
    for evidence in case.get("evidence", []):
        if evidence.get("source_id") not in source_ids:
            errors.append(f"Evidence {evidence.get('evidence_id')} references unknown source")
    open_material_unknowns = [
        item for item in case.get("known_unknowns", [])
        if item.get("materiality", 0) >= 4 and item.get("decision_blocked")
    ]
    if open_material_unknowns:
        warnings.append(f"{len(open_material_unknowns)} material unknown(s) block a bounded decision")
    stale_or_undated = [claim for claim in case.get("claims", []) if claim.get("materiality", 0) >= 4 and not claim.get("valid_as_of")]
    if stale_or_undated:
        warnings.append(f"{len(stale_or_undated)} material claim(s) lack valid_as_of dates")
    if strict:
        if not case.get("canonical_sources"):
            errors.append("Strict mode requires at least one Canon source")
        if not case.get("claims"):
            errors.append("Strict mode requires claims")
        if case.get("provenance", {}).get("raw_sources_preserved") is not True:
            errors.append("Strict mode requires raw_sources_preserved=true")
    return errors, warnings


def score_model(data: dict[str, Any]) -> dict[str, Any]:
    gates = data.get("gates", [])
    dimensions = data.get("dimensions", [])
    if not dimensions:
        raise UnderwritingError("score input requires at least one dimension")
    allowed_gate_statuses = {"pass", "conditional_pass", "fail", "insufficient_evidence", "not_applicable"}
    invalid_gates = [g.get("gate_id") for g in gates if g.get("status") not in allowed_gate_statuses]
    if invalid_gates:
        raise UnderwritingError(f"Invalid gate status for: {', '.join(str(value) for value in invalid_gates)}")
    failed_required = [g for g in gates if g.get("required", True) and g.get("status") == "fail"]
    unresolved_required = [g for g in gates if g.get("required", True) and g.get("status") == "insufficient_evidence"]
    total_weight = 0.0
    raw_numerator = 0.0
    adjusted_numerator = 0.0
    confidence_weight = 0.0
    results = []
    for index, item in enumerate(dimensions):
        score = finite_number(item.get("score"), f"dimensions[{index}].score")
        confidence = finite_number(item.get("confidence"), f"dimensions[{index}].confidence")
        weight = finite_number(item.get("weight"), f"dimensions[{index}].weight")
        if not 0 <= score <= 5:
            raise UnderwritingError(f"dimensions[{index}].score must be 0-5")
        if not 0 <= confidence <= 1:
            raise UnderwritingError(f"dimensions[{index}].confidence must be 0-1")
        if weight <= 0:
            raise UnderwritingError(f"dimensions[{index}].weight must be positive")
        total_weight += weight
        raw_numerator += weight * score
        adjusted_numerator += weight * score * confidence
        confidence_weight += weight * confidence
        results.append({
            "dimension_id": item.get("dimension_id", f"dimension-{index + 1}"),
            "score": score,
            "confidence": confidence,
            "weight": weight,
            "weighted_score": round(weight * score, 6),
            "confidence_adjusted_contribution": round(weight * score * confidence, 6),
        })
    raw_score = raw_numerator / total_weight
    adjusted_score = adjusted_numerator / total_weight
    coverage = confidence_weight / total_weight
    if failed_required:
        band = "fatal_gate_fail"
    elif unresolved_required or coverage < 0.45:
        band = "insufficient_evidence"
    elif adjusted_score < 2.0:
        band = "weak"
    elif adjusted_score < 3.5:
        band = "mixed"
    else:
        band = "strong"
    return {
        "gates": gates,
        "failed_required_gates": [g.get("gate_id") for g in failed_required],
        "unresolved_required_gates": [g.get("gate_id") for g in unresolved_required],
        "dimensions": results,
        "raw_weighted_score_0_to_5": round(raw_score, 6),
        "confidence_adjusted_score_0_to_5": round(adjusted_score, 6),
        "confidence_coverage_0_to_1": round(coverage, 6),
        "analytical_band": band,
        "warning": "The score structures judgment; it does not override gates or constitute an investment verdict.",
    }


def returns_model(data: dict[str, Any]) -> dict[str, Any]:
    initial = finite_number(data.get("initial_investment"), "initial_investment")
    ownership = finite_number(data.get("initial_ownership"), "initial_ownership")
    fund_size = finite_number(data.get("fund_size"), "fund_size")
    if initial <= 0 or fund_size <= 0:
        raise UnderwritingError("initial_investment and fund_size must be positive")
    if not 0 <= ownership <= 1:
        raise UnderwritingError("initial_ownership must be between 0 and 1")
    scenarios = data.get("scenarios", [])
    if not scenarios:
        raise UnderwritingError("At least one scenario is required")
    probabilities = [finite_number(s.get("probability"), f"scenario {i} probability") for i, s in enumerate(scenarios)]
    if any(p < 0 or p > 1 for p in probabilities):
        raise UnderwritingError("Scenario probabilities must be between 0 and 1")
    if abs(sum(probabilities) - 1.0) > 1e-8:
        raise UnderwritingError(f"Scenario probabilities must sum to 1; got {sum(probabilities)}")
    expected_proceeds = 0.0
    expected_follow_on = 0.0
    weighted_scenario_irr = 0.0
    outputs = []
    for index, (scenario, probability) in enumerate(zip(scenarios, probabilities)):
        years = finite_number(scenario.get("years"), f"scenario {index} years")
        if years <= 0:
            raise UnderwritingError("Scenario years must be positive")
        follow_on = finite_number(scenario.get("follow_on_investment", 0), f"scenario {index} follow_on_investment")
        if follow_on < 0:
            raise UnderwritingError("follow_on_investment cannot be negative")
        if "security_proceeds" in scenario:
            proceeds = finite_number(scenario["security_proceeds"], f"scenario {index} security_proceeds")
        else:
            exit_value = finite_number(scenario.get("exit_equity_value"), f"scenario {index} exit_equity_value")
            dilution = finite_number(scenario.get("dilution_factor", 1), f"scenario {index} dilution_factor")
            if not 0 <= dilution <= 1:
                raise UnderwritingError("dilution_factor must be between 0 and 1")
            proceeds = max(exit_value, 0) * ownership * dilution
        invested = initial + follow_on
        moic = proceeds / invested if invested else 0.0
        irr = moic ** (1 / years) - 1 if moic > 0 else -1.0
        expected_proceeds += probability * proceeds
        expected_follow_on += probability * follow_on
        weighted_scenario_irr += probability * irr
        outputs.append({
            "name": scenario.get("name", f"scenario-{index + 1}"),
            "probability": probability,
            "years": years,
            "security_proceeds": round(proceeds, 2),
            "total_invested_in_scenario": round(invested, 2),
            "gross_moic": round(moic, 6),
            "scenario_irr": round(irr, 6),
        })
    probability_weighted_capital = initial + expected_follow_on
    return {
        "scenarios": outputs,
        "expected_proceeds": round(expected_proceeds, 2),
        "probability_weighted_invested_capital": round(probability_weighted_capital, 2),
        "expected_gross_moic": round(expected_proceeds / probability_weighted_capital, 6),
        "expected_fund_contribution": round(expected_proceeds / fund_size, 8),
        "probability_weighted_scenario_irr": round(weighted_scenario_irr, 6),
        "irr_warning": "The probability-weighted scenario IRR is descriptive, not the IRR of an expected cash-flow path.",
    }


def waterfall_pay(exit_value: float, common_ownership: float, classes: list[dict[str, Any]], convert: set[int]) -> list[float]:
    remaining = max(exit_value, 0.0)
    proceeds = [0.0 for _ in classes]
    seniorities = sorted({int(item.get("seniority", 1)) for index, item in enumerate(classes) if index not in convert}, reverse=True)
    for seniority in seniorities:
        group = [i for i, item in enumerate(classes) if i not in convert and int(item.get("seniority", 1)) == seniority]
        claims = [float(classes[i]["invested"]) * float(classes[i].get("preference_multiple", 1)) for i in group]
        total_claim = sum(claims)
        paid = min(remaining, total_claim)
        for i, claim in zip(group, claims):
            proceeds[i] += paid * claim / total_claim if total_claim else 0.0
        remaining -= paid
    denominator = common_ownership + sum(float(classes[i]["ownership"]) for i in convert)
    if denominator > 0 and remaining > 0:
        for i in convert:
            proceeds[i] += remaining * float(classes[i]["ownership"]) / denominator
    return proceeds


def waterfall_model(data: dict[str, Any]) -> dict[str, Any]:
    exit_value = finite_number(data.get("exit_equity_value"), "exit_equity_value")
    common = finite_number(data.get("common_ownership"), "common_ownership")
    classes = data.get("preferred_classes", [])
    if exit_value < 0 or not 0 <= common <= 1:
        raise UnderwritingError("exit_equity_value must be nonnegative and common_ownership must be 0-1")
    if len(classes) > 12:
        raise UnderwritingError("Simple waterfall model supports at most 12 preferred classes")
    total_ownership = common
    for index, item in enumerate(classes):
        invested = finite_number(item.get("invested"), f"preferred_classes[{index}].invested")
        ownership = finite_number(item.get("ownership"), f"preferred_classes[{index}].ownership")
        multiple = finite_number(item.get("preference_multiple", 1), f"preferred_classes[{index}].preference_multiple")
        if invested < 0 or multiple < 0 or not 0 <= ownership <= 1:
            raise UnderwritingError("Invalid preferred class economics")
        item["invested"], item["ownership"], item["preference_multiple"] = invested, ownership, multiple
        total_ownership += ownership
    if total_ownership > 1 + 1e-8:
        raise UnderwritingError(f"As-converted ownership exceeds 100%: {total_ownership}")

    convert: set[int] = set()
    for _ in range(50):
        changed = False
        current = waterfall_pay(exit_value, common, classes, convert)
        for index in range(len(classes)):
            alternative_set = set(convert)
            if index in alternative_set:
                alternative_set.remove(index)
            else:
                alternative_set.add(index)
            alternative = waterfall_pay(exit_value, common, classes, alternative_set)
            if alternative[index] > current[index] + 1e-8:
                convert = alternative_set
                changed = True
                break
        if not changed:
            break
    preferred_proceeds = waterfall_pay(exit_value, common, classes, convert)
    paid_preferred = sum(preferred_proceeds)
    common_proceeds = max(exit_value - paid_preferred, 0.0)
    return {
        "exit_equity_value": exit_value,
        "preferred_classes": [
            {
                "name": item.get("name", f"class-{i + 1}"),
                "decision": "convert" if i in convert else "preference",
                "proceeds": round(preferred_proceeds[i], 2),
            }
            for i, item in enumerate(classes)
        ],
        "common_proceeds": round(common_proceeds, 2),
        "reconciled_total": round(common_proceeds + paid_preferred, 2),
        "limitation": "Simple non-participating preferred model; complex terms require a dedicated legal waterfall.",
    }


def cohorts_model(path: Path) -> dict[str, Any]:
    rows = []
    warnings = []
    previous_by_cohort: dict[str, float] = {}
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        required = {"cohort", "period", "starting", "retained"}
        if not required.issubset(reader.fieldnames or []):
            raise UnderwritingError(f"Cohort CSV requires columns: {', '.join(sorted(required))}")
        for line, row in enumerate(reader, start=2):
            starting = finite_number(row["starting"], f"line {line} starting")
            retained = finite_number(row["retained"], f"line {line} retained")
            if starting <= 0 or retained < 0:
                raise UnderwritingError(f"Invalid cohort values on line {line}")
            retention = retained / starting
            cohort = row["cohort"]
            if cohort in previous_by_cohort and retained > previous_by_cohort[cohort]:
                warnings.append(f"{cohort} retained value rises at period {row['period']}; verify reactivation or revenue expansion semantics")
            previous_by_cohort[cohort] = retained
            rows.append({"cohort": cohort, "period": row["period"], "starting": starting, "retained": retained, "retention": round(retention, 8)})
    return {"rows": rows, "warnings": warnings, "definition_warning": "State whether retained means logos, users, revenue, gross margin, usage, or transactions."}


def parse_date(value: str | None) -> date | None:
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise UnderwritingError(f"Invalid date {value!r}; expected YYYY-MM-DD") from exc


def evidence_audit(data: Any, as_of: date) -> dict[str, Any]:
    if not isinstance(data, list):
        raise UnderwritingError("Evidence audit input must be a JSON array")
    findings = []
    seen = set()
    required = {"evidence_id", "claim_id", "source", "direction", "directness", "independence", "reliability", "applicability", "observed_at"}
    for index, item in enumerate(data):
        if not isinstance(item, dict):
            findings.append({"severity": "high", "index": index, "issue": "Evidence entry is not an object"})
            continue
        missing = sorted(required - item.keys())
        if missing:
            findings.append({"severity": "high", "index": index, "issue": f"Missing fields: {', '.join(missing)}"})
        evidence_id = item.get("evidence_id")
        if evidence_id in seen:
            findings.append({"severity": "high", "index": index, "issue": f"Duplicate evidence_id: {evidence_id}"})
        seen.add(evidence_id)
        expires = parse_date(item.get("expires_at"))
        if expires and expires < as_of:
            findings.append({"severity": "medium", "index": index, "issue": f"Evidence expired on {expires}"})
        if item.get("independence") == "company_controlled" and item.get("epistemic_status") == "independently_verified":
            findings.append({"severity": "high", "index": index, "issue": "Company-controlled evidence mislabeled independently verified"})
        if not item.get("limitations"):
            findings.append({"severity": "low", "index": index, "issue": "No limitations recorded"})
    counts = defaultdict(int)
    for finding in findings:
        counts[finding["severity"]] += 1
    return {"as_of_date": as_of.isoformat(), "evidence_count": len(data), "finding_counts": dict(counts), "findings": findings}


def cmd_validate_case(args: argparse.Namespace) -> int:
    data = load_json(Path(args.case))
    if not isinstance(data, dict):
        raise UnderwritingError("Case root must be an object")
    errors, warnings = validate_case(data, strict=args.strict)
    output_json({"valid": not errors, "errors": errors, "warnings": warnings}, args.output)
    return 0 if not errors else 1


def cmd_score(args: argparse.Namespace) -> int:
    output_json(score_model(load_json(Path(args.input))), args.output)
    return 0


def cmd_returns(args: argparse.Namespace) -> int:
    output_json(returns_model(load_json(Path(args.input))), args.output)
    return 0


def cmd_waterfall(args: argparse.Namespace) -> int:
    output_json(waterfall_model(load_json(Path(args.input))), args.output)
    return 0


def cmd_cohorts(args: argparse.Namespace) -> int:
    output_json(cohorts_model(Path(args.input)), args.output)
    return 0


def cmd_audit_evidence(args: argparse.Namespace) -> int:
    as_of = parse_date(args.as_of_date) or date.today()
    result = evidence_audit(load_json(Path(args.input)), as_of)
    output_json(result, args.output)
    return 1 if result["finding_counts"].get("high", 0) else 0


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(description=__doc__)
    sub = root.add_subparsers(dest="command", required=True)

    validate = sub.add_parser("validate-case")
    validate.add_argument("--case", required=True)
    validate.add_argument("--strict", action="store_true")
    validate.add_argument("--output")
    validate.set_defaults(func=cmd_validate_case)

    for name, func in (("score", cmd_score), ("returns", cmd_returns), ("waterfall", cmd_waterfall)):
        command = sub.add_parser(name)
        command.add_argument("--input", required=True)
        command.add_argument("--output")
        command.set_defaults(func=func)

    cohorts = sub.add_parser("cohorts")
    cohorts.add_argument("--input", required=True)
    cohorts.add_argument("--output")
    cohorts.set_defaults(func=cmd_cohorts)

    evidence = sub.add_parser("audit-evidence")
    evidence.add_argument("--input", required=True)
    evidence.add_argument("--as-of-date")
    evidence.add_argument("--output")
    evidence.set_defaults(func=cmd_audit_evidence)
    return root


def main() -> int:
    args = parser().parse_args()
    try:
        return int(args.func(args))
    except UnderwritingError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
