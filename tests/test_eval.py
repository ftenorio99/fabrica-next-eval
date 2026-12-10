import copy
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from fabrica_next_eval.compare import compare
from fabrica_next_eval.report import build_report

FIXTURES = Path(__file__).parent / "fixtures"


def cli(*args):
    return subprocess.run([sys.executable, "-m", "fabrica_next_eval", *(str(a) for a in args)],
                          capture_output=True, text=True, check=False)


def message(message_id, request_id, output, *, input_tokens=1, **extra):
    model = "claude-opus-5-5"
    return {"sessionId": "fixture", "type": "assistant", "requestId": request_id,
            "message": {"id": message_id, "model": model, "usage": {
                "input_tokens": input_tokens, "output_tokens": output}}, **extra}


class Reports(unittest.TestCase):
    def test_fixture_totals_split_and_privacy(self):
        path = FIXTURES / "fabrica.jsonl"
        run = cli("relatar", path)
        self.assertEqual(run.returncode, 0, run.stderr)
        report = json.loads(run.stdout)
        self.assertEqual(report["totals"]["calls"], 3)
        self.assertEqual({key: value["total"] for key, value in report["totals"]["tokens"].items()},
                         {"input_tokens": 8, "cache_creation_input_tokens": 7,
                          "cache_read_input_tokens": 15, "output_tokens": 20,
                          "thinking_tokens": 8})
        self.assertEqual(report["diagnostics"]["duplicate_fragments"], 3)
        self.assertEqual(report["sources"][0]["sha256"], sha256(path.read_bytes()).hexdigest())
        self.assertEqual([(p["stage"], p["origin"], p["tokens"]["output_tokens"]["total"])
                          for p in report["partitions"]],
                         [("implementar", "principal", 10), ("outra", "revisor-fabrica", 6),
                          ("sem-atribuicao", "principal", 4)])
        self.assertEqual(report["identical_bash_results"], [{
            "calls": 2, "examples": [{"source": "main", "line": 3},
                                     {"source": "main", "line": 5}],
        }])
        for private in ("SENTINEL", "fixture", "r3", "m3", "s-fab", "review-agent",
                        "agent-a.jsonl", str(path)):
            self.assertNotIn(private, run.stdout + run.stderr)

    def test_ambiguous_and_missing_input(self):
        with tempfile.TemporaryDirectory() as directory:
            main = Path(directory) / "input.jsonl"
            children = main.with_suffix("") / "subagents"
            children.mkdir(parents=True)
            rows = [
                message("a", "one", 5), message("b", "one", 7),
                message(None, "one", 100),  # Duas mensagens podem ser o dono.
                message(None, "two", 2), message(None, "two", 8),
                message("c", "other", 9), message("c", "other", 10, input_tokens=3),
                message(None, None, 1000),
                message("d", "four", True),  # Booleanos não são contadores.
            ]
            main.write_text("\n".join(map(json.dumps, rows)) + "\n{SEGREDO}\n")
            foreign = message("z", "five", 999) | {"sessionId": "outra"}
            (children / "agent-z.jsonl").write_text(json.dumps(foreign) + "\n")
            report = build_report(main)
        self.assertEqual(report["totals"]["calls"], 5)
        self.assertEqual(report["totals"]["tokens"]["output_tokens"],
                         {"total": 20, "observed_calls": 3})
        self.assertEqual(report["diagnostics"], {
            "invalid_lines": 1, "foreign_session_events": 1, "unidentified_fragments": 2,
            "ambiguous_responses": 1, "missing_session_id": 0, "attribution_conflicts": 0,
            "duplicate_fragments": 2, "missing_subagents": 0, "unresolved_subagents": 0,
        })

    def test_ref_links_fragments_across_files(self):
        with tempfile.TemporaryDirectory() as directory:
            main = Path(directory) / "input.jsonl"
            children = main.with_suffix("") / "subagents"
            children.mkdir(parents=True)
            main.write_text(json.dumps(message(None, "one", 2, requestRef="ref")) + "\n")
            child_rows = [message("msg", None, 9, requestRef="ref"),
                          message(None, None, 4, requestRef="ref")]
            (children / "agent-a.jsonl").write_text("\n".join(map(json.dumps, child_rows)))
            report = build_report(main)
        self.assertEqual(report["totals"]["calls"], 1)
        self.assertEqual(report["totals"]["tokens"]["output_tokens"]["total"], 9)
        self.assertEqual(report["diagnostics"]["duplicate_fragments"], 2)

    def test_failures_do_not_disclose_paths(self):
        result = cli("relatar", "nao-existe-SEGREDO.jsonl")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("SEGREDO", result.stderr)

    def test_native_main_origin_survives_mirrored_fragment(self):
        native = FIXTURES / "native.jsonl"
        with tempfile.TemporaryDirectory() as directory:
            main = Path(directory) / "main.jsonl"
            children = main.with_suffix("") / "subagents"
            children.mkdir(parents=True)
            main.write_bytes(native.read_bytes())
            fragment = native.read_bytes().splitlines()[1]
            (children / "agent-mirror.jsonl").write_bytes(fragment + b"\n")
            report = build_report(main)
        self.assertEqual(report["totals"]["calls"], 2)
        self.assertEqual(report["diagnostics"]["duplicate_fragments"], 1)
        self.assertEqual([row["origin"] for row in report["partitions"]], ["principal"])


class ExternalStages(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name)
        self.main = self.root / "LOCAL-PRIVADO.jsonl"
        self.sidecar = self.root / "MAPA-PRIVADO.json"
        self.children = self.main.with_suffix("") / "subagents"

    def write_transcript(self, rows, child_rows=()):
        self.main.write_text("".join(json.dumps(row) + "\n" for row in rows))
        if child_rows:
            self.children.mkdir(parents=True)
            (self.children / "agent-local.jsonl").write_text(
                "".join(json.dumps(row) + "\n" for row in child_rows))

    def load_assignments(self, labels, *, transcript=None):
        baseline = build_report(transcript or self.main)
        return {"source_hashes": {row["source"]: row["sha256"] for row in baseline["sources"]},
                "assignments": [{"message_id": message_id, "stage": stage}
                                for message_id, stage in labels]}

    def test_cli_deduplicates_and_keeps_native_data_and_unknown_usage(self):
        private_id = "ID-R05-PRIVADO"
        self.write_transcript([message(private_id, "one", 4)],
                              [message(private_id, "one", 7)])
        baseline = build_report(self.main)
        self.sidecar.write_text(json.dumps(self.load_assignments([(private_id, "revisar")])))
        result = cli("relatar", self.main, "--etapas", self.sidecar)
        self.assertEqual(result.returncode, 0, result.stderr)
        enriched = json.loads(result.stdout)
        external = enriched.pop("external_stage_attribution")
        self.assertEqual(enriched, baseline)
        self.assertEqual({k: external[k] for k in ("applied", "unresolved", "ignored_native_stage")},
                         {"applied": 1, "unresolved": 0, "ignored_native_stage": 0})
        stage, = external["stages"]
        self.assertEqual((stage["stage"], stage["calls"]), ("revisar", 1))
        self.assertEqual(stage["tokens"]["output_tokens"], {"total": 7, "observed_calls": 1})
        self.assertEqual(stage["tokens"]["thinking_tokens"], {"total": None, "observed_calls": 0})
        for value in (private_id, self.sidecar.name, "agent-local.jsonl", str(self.main)):
            self.assertNotIn(value, result.stdout + result.stderr)

    def test_protects_native_stages_and_leaves_inconclusive_ids_unresolved(self):
        self.write_transcript([
            message("known", "one", 1, attributionSkill="fabrica:implementar"),
            message("conflict", "two", 2, attributionSkill="fabrica:spec"),
            message("conflict", "two", 3, attributionSkill="fabrica:revisar"),
            message("same-id", "three", 4), message("same-id", "four", 5),
            message(None, "request-only", 6),
        ])
        self.sidecar.write_text(json.dumps(self.load_assignments(
            [(value, "status") for value in ("known", "conflict", "same-id", "request-only", "absent")])))
        baseline = build_report(self.main)
        result = build_report(self.main, stages_path=self.sidecar)
        self.assertEqual(result.pop("external_stage_attribution"), {
            "applied": 0, "ignored_native_stage": 2, "unresolved": 3, "stages": [],
        })
        self.assertEqual(result, baseline)
        self.assertEqual(result["diagnostics"]["attribution_conflicts"], 1)

    def test_keeps_request_ref_identity_conflicts_unresolved(self):
        self.write_transcript([
            message("anchor-a", "one", 1, requestRef="ref-a"),
            message("anchor-b", "two", 2, requestRef="ref-b"),
            message("explicit-on-shared-ref", "two", 4, requestRef="shared-ref"),
            message("different-explicit-id", "one", 5, requestRef="shared-ref"),
            message("ambiguous-shared-ref", None, 6, requestRef="shared-ref"),
            message("shared", None, 3, requestRef="ref-a"),
            message("shared", None, 7, requestRef="ref-b"),
            message("single-ref", None, 5, requestRef="ref-a"),
            message("unmapped", None, 6, requestRef="unmapped-a"),
            message("unmapped", None, 8, requestRef="unmapped-b"),
            message("mixed", None, 8, requestRef="ref-a"),
            message("mixed", None, 10, requestRef="unmapped-b"),
            message("anchor-c", "one", 6, requestRef="ref-c"),
            message("linked", None, 8, requestRef="ref-a"),
            message("linked", None, 9, requestRef="ref-c"),
        ])
        baseline = build_report(self.main)
        unresolved = ("shared", "unmapped", "mixed", "ambiguous-shared-ref")
        record = self.load_assignments([(mid, "spec") for mid in unresolved] +
                                       [(mid, "revisar") for mid in ("explicit-on-shared-ref", "single-ref", "linked")])
        self.sidecar.write_text(json.dumps(record))
        result = build_report(self.main, stages_path=self.sidecar)
        external = result.pop("external_stage_attribution")
        self.assertEqual(result, baseline)
        self.assertEqual((external["applied"], external["unresolved"]), (3, 4))
        stage, = external["stages"]
        self.assertEqual((stage["stage"], stage["calls"]), ("revisar", 3))

    def test_reports_missing_source_stale_hash_bad_json_repeated_id_and_bad_labels(self):
        self.write_transcript([message("ID-R05-PRIVADO", "one", 1)],
                              [message("child", "two", 2)])
        valid = self.load_assignments([("ID-R05-PRIVADO", "revisar")])
        source_hashes = valid["source_hashes"]
        bad_inputs = {
            "missing source": json.dumps(valid | {"source_hashes": {"main": source_hashes["main"]}}),
            "stale hash": json.dumps(valid | {"source_hashes": source_hashes | {"subagent-001": "0" * 64}}),
            "missing fields": json.dumps({"assignments": []}),
            "duplicate id": json.dumps(valid | {"assignments": valid["assignments"] * 2}),
            "duplicate field": '{"source_hashes": {}, "assignments": [], "assignments": []}',
            "unknown stage": json.dumps(valid | {"assignments": [
                {"message_id": "ID-R05-PRIVADO", "stage": "ETAPA-PRIVADA"}]}),
            "invalid stage type": json.dumps(valid | {"assignments": [
                {"message_id": "ID-R05-PRIVADO", "stage": []}]}),
            "malformed": '{ "ID-R05-PRIVADO": ',
        }
        for name, data in bad_inputs.items():
            with self.subTest(name=name):
                self.sidecar.write_text(data)
                result = cli("relatar", self.main, "--etapas", self.sidecar)
                self.assertEqual(result.returncode, 1, result.stderr)
                self.assertEqual(result.stdout, "")
                self.assertIn("registro de etapas", result.stderr.lower())
                for value in ("ID-R05-PRIVADO", "ETAPA-PRIVADA", str(self.main), str(self.sidecar)):
                    self.assertNotIn(value, result.stderr)

    def test_comparison_ignores_external_section(self):
        native_path, fabrica_path = (FIXTURES / name for name in ("native.jsonl", "fabrica.jsonl"))
        self.sidecar.write_text(json.dumps(self.load_assignments(
            [("native-2", "revisar")], transcript=native_path)))
        native = build_report(native_path)
        detailed = build_report(native_path, stages_path=self.sidecar)
        self.assertEqual(detailed["external_stage_attribution"]["applied"], 1)
        candidate = build_report(fabrica_path)
        a, b = (json.loads((FIXTURES / name).read_text())
                for name in ("native-run.json", "fabrica-run.json"))
        self.assertEqual(compare(native, a, candidate, b), compare(detailed, a, candidate, b))


class Comparisons(unittest.TestCase):
    def setUp(self):
        self.baseline = build_report(FIXTURES / "native.jsonl")
        self.candidate = build_report(FIXTURES / "fabrica.jsonl")
        self.a = json.loads((FIXTURES / "native-run.json").read_bytes())
        self.b = json.loads((FIXTURES / "fabrica-run.json").read_bytes())

    def test_known_deltas_through_cli(self):
        with tempfile.TemporaryDirectory() as directory:
            left, right = (Path(directory) / name for name in ("left.json", "right.json"))
            left.write_text(json.dumps(self.baseline))
            right.write_text(json.dumps(self.candidate))
            output = cli("comparar", left, FIXTURES / "native-run.json",
                         right, FIXTURES / "fabrica-run.json")
        self.assertEqual(output.returncode, 0, output.stderr)
        result = json.loads(output.stdout)
        self.assertTrue(result["comparable_conditions"])
        self.assertEqual(result["missing_outcomes"], [])
        self.assertEqual(result["totals"]["calls"]["delta"], 1)
        metrics = result["totals"]["tokens"]
        self.assertEqual({key: value["delta"] for key, value in metrics.items()},
                         {"input_tokens": 3, "cache_creation_input_tokens": 4,
                          "cache_read_input_tokens": 2, "output_tokens": 7,
                          "thinking_tokens": None})
        self.assertEqual(result["outcomes"]["criteria"]["CA2"],
                         {"baseline": "fail", "candidate": "pass"})
        self.assertEqual(result["outcomes"]["interventions"]["delta"], -1)
        reviewer = next(p for p in result["partitions"] if p["origin"] == "revisor-fabrica")
        self.assertEqual(reviewer["tokens"]["output_tokens"]["delta"], 6)

    def test_flags_non_comparable_and_missing_outcomes(self):
        self.b["initial_commit"] = "b" * 40
        self.b["criteria"] = {"CA1": "pass"}
        self.b["ci"] = "pending"
        self.b["interventions"] = None
        self.candidate["diagnostics"]["invalid_lines"] = 1
        results = compare(self.baseline, self.a, self.candidate, self.b)
        self.assertFalse(results["comparable_conditions"])
        self.assertEqual(results["comparability_reasons"],
                         ["cobertura_do_transcript_parcial", "ficha_divergente:initial_commit"])
        self.assertEqual(results["missing_outcomes"], ["criteria", "ci", "interventions"])
        self.assertIsNone(results["totals"]["tokens"]["output_tokens"]["delta"])
        self.assertIsNone(results["outcomes"]["criteria"]["CA2"]["candidate"])

    def test_same_transcript_is_not_a_pair(self):
        result = compare(self.baseline, self.a, self.baseline, self.b)
        self.assertFalse(result["comparable_conditions"])
        self.assertIn("mesmo_transcript_principal", result["comparability_reasons"])
        self.assertIn("mesma_sessao", result["comparability_reasons"])
        self.assertIsNone(result["totals"]["calls"]["delta"])

    def test_same_session_with_different_bytes_is_not_a_pair(self):
        with tempfile.TemporaryDirectory() as directory:
            main = Path(directory) / "export.jsonl"
            source = (FIXTURES / "native.jsonl").read_bytes()
            main.write_bytes(source + b'{"type":"system","sessionId":"s-native"}\n')
            reexport = build_report(main)
        self.assertNotEqual(reexport["sources"][0]["sha256"],
                            self.baseline["sources"][0]["sha256"])
        result = compare(self.baseline, self.a, reexport, self.b)
        self.assertFalse(result["comparable_conditions"])
        self.assertEqual(result["comparability_reasons"], ["mesma_sessao"])
        self.assertIsNone(result["totals"]["tokens"]["output_tokens"]["delta"])
        self.assertIsNone(result["outcomes"]["interventions"]["delta"])

    def test_missing_expected_subagent_blocks_comparison(self):
        with tempfile.TemporaryDirectory() as directory:
            main = Path(directory) / "fabrica.jsonl"
            main.write_bytes((FIXTURES / "fabrica.jsonl").read_bytes())
            report = build_report(main)
            side = main.with_suffix("") / "subagents"
            side.mkdir(parents=True)
            (side / "agent-a.jsonl").touch()
            empty = build_report(main)
        for partial in (report, empty):
            with self.subTest(sources=len(partial["sources"])):
                self.assertEqual(partial["diagnostics"]["missing_subagents"], 1)
                self.assertEqual(partial["totals"]["tokens"]["output_tokens"]["total"], 14)
                compared = compare(self.baseline, self.a, partial, self.b)
                self.assertFalse(compared["comparable_conditions"])
                self.assertIn("subagentes_esperados_ausentes:candidate",
                              compared["comparability_reasons"])
                self.assertIsNone(compared["totals"]["tokens"]["output_tokens"]["delta"])
                self.assertTrue(all(row["calls"]["delta"] is None
                                    for row in compared["partitions"]))

    def test_partial_agent_handoff_blocks_comparison(self):
        lines = (FIXTURES / "fabrica.jsonl").read_bytes().splitlines()
        grouped = json.loads(lines[-1])
        grouped["message"]["content"].append({"type": "tool_result", "tool_use_id": "tool-2",
                                               "content": "RESULTADO_SENTINELA"})
        scenarios = (
            ("sem retorno", lines[:-1], 0, 1),
            ("sem chamada", lines[:-2] + lines[-1:], 1, 1),
            ("resultado agrupado", lines[:-1] + [json.dumps(grouped).encode()], 1, 0),
        )
        with tempfile.TemporaryDirectory() as directory:
            main = Path(directory) / "fabrica.jsonl"
            for name, rows, missing, unresolved in scenarios:
                with self.subTest(case=name):
                    main.write_bytes(b"\n".join(rows) + b"\n")
                    report = build_report(main)
                    self.assertEqual(report["diagnostics"]["missing_subagents"], missing)
                    self.assertEqual(report["diagnostics"]["unresolved_subagents"], unresolved)
                    result = compare(self.baseline, self.a, report, self.b)
                    self.assertFalse(result["comparable_conditions"])
                    self.assertIsNone(result["totals"]["tokens"]["output_tokens"]["delta"])

    def test_fabrica_evidence_contradicts_native_arm(self):
        result = compare(self.candidate, self.a, self.baseline, self.b)
        self.assertFalse(result["comparable_conditions"])
        self.assertIn("fabrica_observada_no_braco_nativo:baseline",
                      result["comparability_reasons"])
        self.assertEqual(result["condition_evidence"]["baseline"]["arm"], "divergente")
        self.assertEqual(result["condition_evidence"]["candidate"]["arm"], "declarada")

    def test_compare_distinguishes_observed_partial_and_declared_version(self):
        with tempfile.TemporaryDirectory() as directory:
            main = Path(directory) / "native.jsonl"
            events = [json.loads(line) for line in (FIXTURES / "native.jsonl").read_bytes().splitlines()]
            events[1]["version"] = "2.1.340"
            main.write_text("\n".join(map(json.dumps, events)))
            versioned = build_report(main)
        result = compare(versioned, self.a, self.candidate, self.b)
        self.assertFalse(result["comparable_conditions"])
        self.assertIn("versao_observada_diverge:baseline", result["comparability_reasons"])
        self.assertEqual(result["condition_evidence"]["baseline"]["harness_version"],
                         "divergente")
        self.a["harness_version"] = self.b["harness_version"] = "2.1.340"
        result = compare(versioned, self.a, self.candidate, self.b)
        self.assertTrue(result["comparable_conditions"])
        self.assertEqual(result["condition_evidence"]["baseline"]["harness_version"], "parcial")
        self.assertEqual(result["condition_evidence"]["candidate"]["harness_version"], "declarada")
        self.assertEqual(result["condition_evidence"]["candidate"]["arm"], "observada")

    def test_tampered_report_rejected(self):
        report = copy.deepcopy(self.baseline)
        report["totals"]["tokens"]["output_tokens"]["total"] = 67
        with self.assertRaisesRegex(ValueError, "Total de tokens inconsistente"):
            compare(report, self.a, self.candidate, self.b)
