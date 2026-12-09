"""Comparação de dois relatórios com evidência de comparabilidade."""

import re

from . import SCHEMA_VERSION
from .report import (
    COVERAGE, EFFORTS, METRICS, ORIGINS, STAGES, count_value, known_model, known_version,
)

RUN_FIELDS = ("task", "initial_commit", "harness_version", "environment", "model", "effort")
ARMS = {"native", "fabrica"}
RESULTS = {"pass", "fail", "pending"}
REPORT_EFFORTS = EFFORTS | {"desconhecido"}
DIMENSIONS = ("model", "effort", "stage", "origin")
LABEL = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9._#-]{0,79}")
COMMIT = re.compile(r"(?:[0-9a-f]{40}|[0-9a-f]{64})")
DIGEST = re.compile(r"[0-9a-f]{64}")
HARNESS = "claude-code"


def matches(value, pattern=LABEL):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def in_values(value, allowed):
    return isinstance(value, str) and value in allowed


def checklist(data):
    if data is None:
        return {}
    if not isinstance(data, dict) or not all(
        matches(key) and in_values(value, RESULTS) for key, value in data.items()
    ):
        raise ValueError("Critérios inválidos na ficha.")
    return data


def check_form(data):
    if not isinstance(data, dict):
        raise ValueError("Formato de ficha inválido.")
    if data.get("harness") not in (HARNESS, None):
        raise ValueError("A ficha deve usar o harness claude-code.")
    validators = {
        "task": matches, "initial_commit": lambda value: matches(value, COMMIT),
        "harness_version": matches, "environment": matches, "model": known_model,
        "effort": lambda value: in_values(value, EFFORTS),
        "arm": lambda value: in_values(value, ARMS),
        "ci": lambda value: in_values(value, RESULTS),
        "interventions": lambda value: count_value(value) is not None,
    }
    for key, validator in validators.items():
        if data.get(key) is not None and not validator(data[key]):
            raise ValueError(f"Campo inválido na ficha ({key}).")
    return {**{field: data.get(field) for field in (*validators, "harness")},
            "criteria": checklist(data.get("criteria"))}


def metric_counts(row):
    if not isinstance(row, dict) or count_value(row.get("calls")) is None:
        raise ValueError("Contagem inválida no relatório.")
    calls = row["calls"]
    counts = row.get("tokens")
    if not isinstance(counts, dict):
        raise ValueError("Tokens ausentes no relatório.")
    for metric in METRICS:
        count = counts.get(metric)
        if not isinstance(count, dict):
            raise ValueError("Métrica ausente no relatório.")
        observed = count_value(count.get("observed_calls"))
        total = count.get("total")
        if (observed is None or observed > calls or
                (observed == 0 and total is not None) or
                (observed > 0 and count_value(total) is None)):
            raise ValueError("Métrica inconsistente no relatório.")
    return row


def report_index(report):
    if (not isinstance(report, dict) or type(report.get("schema_version")) is not int or
            report["schema_version"] != SCHEMA_VERSION or report.get("harness") != HARNESS):
        raise ValueError("Versão ou harness do relatório incompatível.")
    sources = report.get("sources")
    if (not isinstance(sources, list) or not sources or
            not isinstance(sources[0], dict) or sources[0].get("source") != "main" or
            not matches(sources[0].get("sha256"), DIGEST)):
        raise ValueError("Fonte principal inválida no relatório.")
    diagnostics = report.get("diagnostics")
    diagnostic_keys = (*COVERAGE, "attribution_conflicts")
    if not isinstance(diagnostics, dict) or any(
        count_value(diagnostics.get(key)) is None for key in diagnostic_keys
    ):
        raise ValueError("Diagnósticos inválidos no relatório.")
    if not isinstance(rows := report.get("partitions"), list):
        raise ValueError("Partições ausentes no relatório.")
    by_dimensions = {}
    for row in rows:
        metric_counts(row)
        model, effort, stage, origin = (row.get(key) for key in DIMENSIONS)
        if (not (known_model(model) or in_values(model, {"outro", "desconhecido"})) or
                not in_values(effort, REPORT_EFFORTS) or
                not in_values(stage, STAGES | {"outra", "sem-atribuicao"}) or
                not in_values(origin, ORIGINS)):
            raise ValueError("Dimensão inválida no relatório.")
        dims = model, effort, stage, origin
        if dims in by_dimensions or row["calls"] == 0:
            raise ValueError("Partição inválida ou repetida no relatório.")
        by_dimensions[dims] = row
    totals = metric_counts(report.get("totals"))
    if sum(row["calls"] for row in rows) != totals["calls"]:
        raise ValueError("Total de chamadas inconsistente no relatório.")
    fingerprint = report.get("session_fingerprint")
    versions = report.get("harness_versions")
    unversioned = count_value(report.get("unversioned_calls"))
    if (not isinstance(versions, list) or not all(known_version(v) for v in versions) or
            unversioned is None or unversioned > totals["calls"] or
            bool(versions) != (unversioned < totals["calls"]) or
            type(report.get("fabrica_observed")) is not bool or
            (fingerprint is not None and not matches(fingerprint, DIGEST)) or
            (fingerprint is None) != bool(diagnostics["missing_session_id"])):
        raise ValueError("Evidência de identidade ou configuração inválida no relatório.")
    for metric in METRICS:
        declared = totals["tokens"][metric]
        parts = [row["tokens"][metric] for row in rows]
        observed = sum(part["observed_calls"] for part in parts)
        total = sum(part["total"] or 0 for part in parts) if observed else None
        if declared["observed_calls"] != observed or declared["total"] != total:
            raise ValueError("Total de tokens inconsistente no relatório.")
    return by_dimensions, diagnostics, totals


def delta_count(baseline, candidate, calculate):
    delta = candidate - baseline if calculate and None not in (candidate, baseline) else None
    return {"baseline": baseline, "candidate": candidate, "delta": delta}


def aggregate_delta(baseline, candidate, coverage_complete):
    baseline_calls = baseline["calls"] if baseline else 0
    candidate_calls = candidate["calls"] if candidate else 0
    metrics = {}
    for key in METRICS:
        left = baseline["tokens"][key] if baseline else {"observed_calls": 0, "total": 0}
        right = candidate["tokens"][key] if candidate else {"observed_calls": 0, "total": 0}
        complete = (coverage_complete and left["observed_calls"] == baseline_calls and
                    right["observed_calls"] == candidate_calls)
        metrics[key] = {
            **delta_count(left["total"], right["total"], complete),
            "baseline_observed_calls": left["observed_calls"],
            "candidate_observed_calls": right["observed_calls"],
        }
    return {"calls": delta_count(baseline_calls, candidate_calls, coverage_complete),
            "tokens": metrics}


def condition_evidence(report, form, label, reasons):
    evidence = {
        key: "declarada" if form[key] is not None else "ausente"
        for key in (*RUN_FIELDS, "harness", "arm")
    }
    versions = report["harness_versions"]
    if form["harness_version"] is not None and versions:
        if set(versions) != {form["harness_version"]}:
            reasons.add(f"versao_observada_diverge:{label}")
            evidence["harness_version"] = "divergente"
        else:
            evidence["harness_version"] = "parcial" if report["unversioned_calls"] else "observada"
    if report["fabrica_observed"]:
        if form["arm"] == "native":
            reasons.add(f"fabrica_observada_no_braco_nativo:{label}")
            evidence["arm"] = "divergente"
        elif form["arm"] == "fabrica":
            evidence["arm"] = "observada"
    return evidence


def compare(baseline, baseline_form, candidate, candidate_form):
    left, left_diagnostics, left_totals = report_index(baseline)
    right, right_diagnostics, right_totals = report_index(candidate)
    left_form, right_form = check_form(baseline_form), check_form(candidate_form)
    reasons = set()
    same_transcript = baseline["sources"][0]["sha256"] == candidate["sources"][0]["sha256"]
    fingerprint = baseline["session_fingerprint"]
    same_session = fingerprint is not None and fingerprint == candidate["session_fingerprint"]
    if same_transcript:
        reasons.add("mesmo_transcript_principal")
    if same_session:
        reasons.add("mesma_sessao")
    for key in (*RUN_FIELDS, "harness"):
        if None in (left_form[key], right_form[key]):
            reasons.add(f"ficha_ausente:{key}")
        elif left_form[key] != right_form[key]:
            reasons.add(f"ficha_divergente:{key}")
    if {left_form["arm"], right_form["arm"]} != ARMS:
        reasons.add("bracos_ausentes_ou_iguais")
    total_coverage = not any(
        diagnostics[key] for diagnostics in (left_diagnostics, right_diagnostics)
        for key in COVERAGE
    )
    if not total_coverage:
        reasons.add("cobertura_do_transcript_parcial")
    matching_attribution = True
    evidence = {}
    for label, index, diagnostics, form, report in (
        ("baseline", left, left_diagnostics, left_form, baseline),
        ("candidate", right, right_diagnostics, right_form, candidate),
    ):
        evidence[label] = condition_evidence(report, form, label, reasons)
        assignments = {(model, effort) for model, effort, _, _ in index}
        for field, values, placeholder in (
            ("model", {model for model, _ in assignments}, {"desconhecido", "outro"}),
            ("effort", {effort for _, effort in assignments}, {"desconhecido"}),
        ):
            if form[field] is None:
                continue
            observed = values - placeholder
            if observed - {form[field]}:
                reasons.add(f"modelo_ou_esforco_observado_diverge:{label}")
                evidence[label][field] = "divergente"
            elif values == {form[field]}:
                evidence[label][field] = "observada"
            else:
                reasons.add(f"modelo_ou_esforco_observado_incompleto:{label}")
                if observed:
                    evidence[label][field] = "parcial"
        if diagnostics["attribution_conflicts"]:
            reasons.add(f"atribuicao_conflitante:{label}")
            matching_attribution = False
        if diagnostics["missing_subagents"]:
            reasons.add(f"subagentes_esperados_ausentes:{label}")
        if diagnostics["unresolved_subagents"]:
            reasons.add(f"vinculos_de_subagente_indeterminados:{label}")
    distinct = not (same_transcript or same_session)
    criteria = sorted(left_form["criteria"].keys() | right_form["criteria"].keys())
    outcomes = {
        "criteria": {key: {"baseline": left_form["criteria"].get(key),
                           "candidate": right_form["criteria"].get(key)} for key in criteria},
        "ci": {"baseline": left_form["ci"], "candidate": right_form["ci"]},
        "interventions": delta_count(left_form["interventions"], right_form["interventions"],
                                     distinct),
    }
    missing_outcomes = []
    if (not criteria or any(
            outcomes["criteria"][key][side] in (None, "pending") for key in criteria
            for side in ("baseline", "candidate")
    )):
        missing_outcomes.append("criteria")
    for field in ("ci", "interventions"):
        if any(outcomes[field][side] in (None, "pending") for side in ("baseline", "candidate")):
            missing_outcomes.append(field)
    return {
        "schema_version": SCHEMA_VERSION,
        "comparable_conditions": not reasons,
        "comparability_reasons": sorted(reasons),
        "condition_evidence": evidence,
        "missing_outcomes": missing_outcomes,
        "arms": {"baseline": left_form["arm"], "candidate": right_form["arm"]},
        "outcomes": outcomes,
        "totals": aggregate_delta(left_totals, right_totals, total_coverage and distinct),
        "partitions": [
            {**dict(zip(DIMENSIONS, key, strict=True)),
             **aggregate_delta(left.get(key), right.get(key),
                               total_coverage and distinct and matching_attribution)}
            for key in sorted(left.keys() | right.keys())
        ],
    }
