# License scope and scholarly attribution

The public identifier `oz-coden` is used for copyright and citation metadata. It is
the verified GitHub account identifier; no legal name, affiliation, ORCID or project
DOI is asserted. The researcher can later supply a preferred personal citation name.

| Paths/material | Applicable project license | Scope |
|---|---|---|
| `powersum/*.py`, `verification/*.py`, `formal/*.lean`, workflow code | MIT | Original code only |
| `experiments/*.py`, software JSON schemas and configuration code | MIT | Original executable/specification contributions |
| `README.md`, `research/**/*.md`, `docs/*.md`, other original Markdown explanations | CC BY 4.0 | Researcher's text and protectable expression |
| `datasets/phase-1/`, `datasets/phase-2/`, original experimental tables and annotations | CC BY 4.0 | Original contributions and any applicable database rights |
| `datasets/known-solutions.csv`, reference/claim ledgers | CC BY 4.0 for original selection, arrangement and annotations only | Numerical facts and third-party expression retain their own status |
| License texts and third-party dependencies | Their own terms | No re-licensing beyond the researcher's rights |

These are path-based scope rules, not a requirement to obtain both licenses for
every file. Third-party notices override the default for their material. External
papers and solver implementations are linked and cited, not bundled. The CFF file
lists both project license identifiers; this document specifies the per-material
scope. Historical Phase 0 reports describing an undecided license record the prior
state; this Phase 1 policy supplies the current choice.

MIT requires preservation of its notice in copies or substantial portions of the
software. CC BY 4.0 attribution and other conditions apply when the license's
permissions are needed and exercised; consult the official legal code. These legal
obligations are distinct from the following scholarly request:

> If you use the findings, datasets, algorithms, or other materials from this project in your research, publications, or software, citation of this project is appreciated.
>
> Where attribution is required by an applicable license, please comply with its terms.
>
> For mathematical facts, ideas, and other materials not subject to copyright or similar rights, citation is encouraged as a matter of scholarly transparency, rather than imposed as an additional legal restriction.

Do not imply that mathematical ideas become exclusive property or that using a
numerical identity creates an additional contractual citation obligation. Cite
original discoverers where known, and cite this project for its own analysis or
experimental contribution. Do not credit the project with prior results.

## Third-party material

Lean 4 and its standard library, Z3 and development validators are external tools;
their packages are not included in this repository. Their license notices and
dependencies must be respected when redistributing them. The official CFF schema
may be fetched for validation but is not a project-authored document. Source IDs
record papers, databases and software inspected during research; citation alone
does not grant permission to redistribute their protected contents.
