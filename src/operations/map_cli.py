"""Query current mathematical guarantees for an explicitly typed solution set."""

import argparse, json
from powersum.v2 import Equation, Subject, FILTERS
from .maps import query


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ["n", "p", "q", "c"]:
        parser.add_argument("--" + key, type=int, required=True)
    parser.add_argument(
        "--domain", choices=["nonnegative", "positive"], default="nonnegative"
    )
    parser.add_argument("--height", type=int)
    parser.add_argument(
        "--quotient", choices=["ordered", "side", "storage"], default="ordered"
    )
    for key in FILTERS:
        parser.add_argument("--" + key.replace("_", "-"), action="store_true")
    args = vars(parser.parse_args())
    e = Equation(*(args.pop(k) for k in ["n", "p", "q", "c"]), args.pop("domain"))
    print(json.dumps(query(Subject(e, **args)), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
