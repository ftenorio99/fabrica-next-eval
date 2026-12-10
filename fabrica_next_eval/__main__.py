"""Interface do CLI."""

import argparse
import json
from pathlib import Path
import sys

from .compare import compare
from .report import build_report, reject_constant


def read_json(path):
    try:
        with path.open("rb") as stream:
            return json.load(stream, parse_constant=reject_constant)
    except (ValueError, RecursionError) as exc:
        raise ValueError("Não foi possível ler um relatório ou ficha JSON.") from exc


def main(argv=None):
    parser = argparse.ArgumentParser(prog="python3 -m fabrica_next_eval")
    actions = parser.add_subparsers(dest="action", required=True)
    report = actions.add_parser("relatar", help="Agrega um transcript local Claude Code.")
    report.add_argument("transcript", type=Path)
    report.add_argument("--etapas", type=Path, metavar="ARQUIVO.json",
                        help="Atribui etapas a respostas com um registro declarativo local.")
    comparison = actions.add_parser("comparar", help="Compara relatórios já gerados.")
    for argument in ("baseline", "ficha_baseline", "candidate", "ficha_candidate"):
        comparison.add_argument(argument, type=Path)
    arguments = parser.parse_args(argv)

    try:
        if arguments.action == "relatar":
            result = build_report(arguments.transcript, stages_path=arguments.etapas)
        else:
            result = compare(*(read_json(getattr(arguments, key)) for key in
                               ("baseline", "ficha_baseline", "candidate", "ficha_candidate")))
        print(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False))
    except OSError:
        print("Não foi possível acessar a entrada ou escrever a saída.", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
