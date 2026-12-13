"""Command-line interface for small reference experiments and certificate generation."""

import argparse
import json
from pathlib import Path
from verification.certificate_checker import load_json
from powersum import local_v2
from powersum.v2 import Equation, count_solutions, reference_solutions
from powersum.modular import (
    generate,
    sixth_structure_certificate,
    enumerate_residue_tuples,
)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    count = sub.add_parser("count")
    for key in ["n", "p", "q", "c", "height"]:
        count.add_argument("--" + key, type=int, required=True)
    count.add_argument(
        "--domain",
        choices=["positive", "nonnegative", "integer"],
        default="nonnegative",
    )
    cert = sub.add_parser("certificate")
    cert.add_argument("request", type=Path)
    cert.add_argument("output", type=Path)
    structure = sub.add_parser("sixth-certificate")
    structure.add_argument("output", type=Path)
    tuples = sub.add_parser("residue-tuples")
    tuples.add_argument("request", type=Path)
    args = parser.parse_args()
    if args.command == "count":
        eq = Equation(args.n, args.p, args.q, args.c, args.domain)
        print(json.dumps(count_solutions(eq, reference_solutions(eq, args.height))))
    elif args.command == "residue-tuples":
        print(json.dumps(enumerate_residue_tuples(load_json(args.request))))
    else:
        request = load_json(args.request) if args.command == "certificate" else None
        result = (
            (
                local_v2.generate(request)
                if request.get("schema_version") == "2"
                else generate(request)
            )
            if request is not None
            else sixth_structure_certificate()
        )
        args.output.write_text(json.dumps(result, indent=2) + "\n")
        print(json.dumps({"output": str(args.output), "kind": result["kind"]}))


if __name__ == "__main__":
    main()
