"""Reproduz os totais publicados para o METREO #6 com um arquivo local indicado."""

import argparse
import json
import subprocess
import sys
from time import perf_counter

EXPECTED = {
    "sources": 5,
    "calls": 262,
    "input_tokens": 566,
    "cache_creation_input_tokens": 1_674_663,
    "cache_read_input_tokens": 42_469_472,
    "output_tokens": 424_768,
    "reviewer_calls": 92,
    "reviewer_output_tokens": 132_808,
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("transcript")
    args = parser.parse_args()

    start = perf_counter()
    run = subprocess.run(
        [sys.executable, "-m", "fabrica_next_eval", "relatar", args.transcript],
        capture_output=True, check=False,
    )
    elapsed = perf_counter() - start
    if run.returncode:
        print("O CLI não conseguiu ler o transcript.", file=sys.stderr)
        return 1
    report = json.loads(run.stdout)
    rows = report["partitions"]
    if {(row["model"], row["effort"]) for row in rows} != {("claude-opus-5-5", "high")}:
        print("Modelo ou esforço inesperado.", file=sys.stderr)
        return 1
    reviewer = [row for row in rows if row["origin"] == "revisor-fabrica"]
    expected_fields = ("input_tokens", "cache_creation_input_tokens",
                       "cache_read_input_tokens", "output_tokens")
    actual = {
        "sources": len(report["sources"]),
        "calls": report["totals"]["calls"],
        **{key: report["totals"]["tokens"][key]["total"] for key in expected_fields},
        "reviewer_calls": sum(row["calls"] for row in reviewer),
        "reviewer_output_tokens": sum(row["tokens"]["output_tokens"]["total"]
                                      for row in reviewer),
    }
    diagnostics = report["diagnostics"]
    issues = {name: value for name, value in diagnostics.items()
              if value and name != "duplicate_fragments"}
    print(json.dumps({"observado": actual, "esperado": EXPECTED, "diagnosticos": issues,
                      "fragmentos_repetidos": diagnostics["duplicate_fragments"],
                      "tempo_cli_s": round(elapsed, 3)}, indent=2))
    return int(actual != EXPECTED or bool(issues))


if __name__ == "__main__":
    raise SystemExit(main())
