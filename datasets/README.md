# Known solutions and verification fixtures

`known-solutions.csv` is a selected collection, not a catalogue of every known solution. The core representation uses positive bases and explicit positive/negative sides. Signed odd-power examples from the literature may therefore have different term counts after conversion.

All integer fields must be parsed as decimal strings or arbitrary-precision integers. JSON cells contain arrays of strings. Do not pass them through a floating-point spreadsheet or JavaScript `Number` for arithmetic.

`kind=validation_fixture` includes empty, zero-degree, trivial and imprimitive cases needed to check the definitions. `primitive` and `cancellation_reduced` describe separate properties. No automatic gcd division is performed at fixed nonzero c.

`reported_minimal` records a literature statement, not a new minimality certificate. Missing discoverer/year fields are intentional. Contributor dates in a current database are not automatically discovery dates. S019 is already present in the 1967 LPS table despite a 2026 database entry.

Run `python verification/verify.py` and `python verification/independent_check.py` from the repository root. See [notation](../docs/notation.md) for column conventions and the CSV header for the complete field list.
