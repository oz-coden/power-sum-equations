#!/usr/bin/env python3
"""Recompute illustrative memory, integer-width and USD estimates (not live prices)."""
import json
import math
from decimal import Decimal as D

rates = {"e2-standard-4": D("0.13402284"), "e2-highmem-4": D("0.18079932"),
         "n2-standard-4": D("0.194236"), "c3-standard-4": D("0.201608")}
c0 = rates["e2-standard-4"] + rates["n2-standard-4"] + rates["c3-standard-4"]
c1 = rates["e2-standard-4"] * 4
c2 = rates["e2-standard-4"] * 2 * 48
disk1 = D("0.04") * 30 * 7 * 24 / 730
disk2 = D("0.10") * 100 * 2 * 24 / 730
report = {
    "region": "us-central1", "currency": "USD", "rate_status": "official indexed reference; reprice before execution",
    "hours_per_month_assumed": 730,
    "vm_24h": {k: str(v * 24) for k, v in rates.items()},
    "stages": {"C0": str(c0), "C1": str(c1), "C2": str(c2), "example_disks": str(disk1 + disk2),
               "subtotal_excluding_network_tax_other_services": str(c0 + c1 + c2 + disk1 + disk2)},
    "unordered_triple_memory_assuming_32_bytes": [
        {"B": str(b), "records": str(math.comb(b + 2, 3)), "bytes": str(32 * math.comb(b + 2, 3))}
        for b in (1000, 10000)],
    "sixth_power_bits": [{"B": str(b), "term_bits": (b ** 6).bit_length(), "six_terms_bits": (6 * b ** 6).bit_length()}
                         for b in (1000, 250000, 1000000, 32673727)],
}
print(json.dumps(report, indent=2))
