"""Bounded explicit proof plans; no unbounded saturation of parameter families."""

from dataclasses import replace
import json
from math import gcd
from powersum import v2
from powersum.v2 import Subject, Equation, integer


def node(identifier, subject, rule="witness", parents=(), parameters=None, previous=()):
    if type(subject) is not Subject:
        raise ValueError("Typed subject required")
    parameters = {} if parameters is None else parameters
    by_id = {v["id"]: v for v in previous}
    if identifier in by_id or len(previous) >= 64:
        raise ValueError("Duplicate node or proof cap")
    inputs = [by_id[p] for p in parents]
    if rule == "witness":
        w = parameters["witness"]
        e = subject.equation
        x, y = [tuple(v2.decimal(a) for a in values) for values in w]
        kind = "exists"
    elif rule == "local_obstruction":
        from verification.local_v2_checker import check

        request = parameters["certificate"]["request"]
        if (
            request["subject"] != subject.to_dict()
            or check(parameters["certificate"], request)["guarantee"]
            != "local_obstruction"
        ):
            raise ValueError("Not a local obstruction for this subject")
        return {
            "id": identifier,
            "rule": rule,
            "parents": list(parents),
            "subject": subject.to_dict(),
            "parameters": parameters,
            "claim": {"kind": "empty"},
        }
    else:
        source = inputs[0]
        s = Subject.from_dict(source["subject"])
        e = s.equation
        if rule in ("empty_by_padding", "empty_by_degree", "empty_exchange"):
            # Semantic checks are delegated to the separate verifier before returning.
            out = {
                "id": identifier,
                "rule": rule,
                "parents": list(parents),
                "subject": subject.to_dict(),
                "parameters": parameters,
                "claim": {"kind": "empty"},
            }
            return out
        x, y = [
            tuple(v2.decimal(a) for a in values)
            for values in source["claim"]["witness"]
        ]
        kind = "exists"
        if rule == "exchange":
            e, x, y = v2.exchange(e, x, y)
        elif rule == "pad_zero":
            e, x, y = v2.pad_zero(e, x, y, parameters["a"], parameters["b"])
        elif rule == "common":
            e, x, y = v2.append_common(
                e, x, y, tuple(v2.decimal(a) for a in parameters["values"])
            )
        elif rule == "scale":
            e, x, y = v2.scale(e, x, y, parameters["t"])
        elif rule == "single":
            e, x, y = v2.append_single(
                e, x, y, v2.decimal(parameters["base"]), parameters["sign"]
            )
        elif rule == "lower_degree":
            e, x, y = v2.lower_degree(e, x, y, parameters["d"])
        elif rule == "remove_zero":
            e, x, y = v2.remove_zero(e, x, y)
        elif rule == "cancel":
            e, x, y = v2.cancel_common(e, x, y)
        elif rule == "compose":
            other = inputs[1]
            s2 = Subject.from_dict(other["subject"])
            xx, yy = [
                tuple(v2.decimal(a) for a in values)
                for values in other["claim"]["witness"]
            ]
            e, x, y = v2.compose(e, x, y, s2.equation, xx, yy)
        elif rule == "scale_infinite":
            kind = "infinite"
        elif rule == "common_infinite":
            integer(parameters["r"], "common count", 1)
            e, x, y = v2.append_common(e, x, y, [1] * parameters["r"])
            kind = "infinite"
        else:
            raise ValueError("Unknown inference rule")
    if (e.n, e.p, e.q, e.c) != (
        subject.equation.n,
        subject.equation.p,
        subject.equation.q,
        subject.equation.c,
    ) or not subject.contains(x, y):
        raise ValueError("Derived equation or witness differs from target")
    return {
        "id": identifier,
        "rule": rule,
        "parents": list(parents),
        "subject": subject.to_dict(),
        "parameters": parameters,
        "claim": {"kind": kind, "witness": [list(map(str, x)), list(map(str, y))]},
    }


def certificate(nodes, root=None):
    if not nodes or len(nodes) > 64:
        raise ValueError("Nonempty bounded proof required")
    result = {
        "schema_version": "2",
        "kind": "guarantee-derivation",
        "nodes": nodes,
        "root": nodes[-1]["id"] if root is None else root,
        "generation": {
            "method": "bounded explicit rule plan",
            "implementation": "operations/inference.py",
        },
    }
    from verification.inference_checker import check

    expected = next(n["subject"] for n in nodes if n["id"] == result["root"])
    check(result, expected)
    return result


def bounded_propagation(seed_subject, seed_witness, targets):
    """One bounded target pass applying identity, exchange or zero extension to a seed."""
    if len(targets) > 128:
        raise ValueError("Target universe cap")
    first = node("seed", seed_subject, parameters={"witness": seed_witness})
    out = []
    for target in targets:
        e = seed_subject.equation
        t = target.equation
        if t == e:
            out.append(
                certificate(
                    [
                        first,
                        node("target", target, "scale", ["seed"], {"t": 1}, [first]),
                    ]
                )
            )
        elif (t.n, t.p, t.q, t.c) == (e.n, e.q, e.p, -e.c):
            out.append(
                certificate(
                    [first, node("target", target, "exchange", ["seed"], {}, [first])]
                )
            )
        elif (
            t.n == e.n
            and t.c == e.c
            and t.p >= e.p
            and t.q >= e.q
            and t.domain == e.domain == "nonnegative"
            and e.n >= 1
        ):
            out.append(
                certificate(
                    [
                        first,
                        node(
                            "target",
                            target,
                            "pad_zero",
                            ["seed"],
                            {"a": t.p - e.p, "b": t.q - e.q},
                            [first],
                        ),
                    ]
                )
            )
    return out
