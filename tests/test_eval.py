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
