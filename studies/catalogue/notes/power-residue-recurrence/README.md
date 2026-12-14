# A boundary correction for a prime-power residue-count recurrence

Notation: the note uses k for the power degree and p for the prime, following the cited papers. These correspond to the project degree m and a local modulus prime; k in the note is not the project total variable count.

A standalone research note on the boundary of Mathar's Conjecture 6 (2017-11-10, equation 29) and its relationship to Seraj's 2022/2023 formulas.

- [English note](note.en.md) / [PDF](note.en.pdf).
- [日本語ノート](note.ja.md) / [PDF](note.ja.pdf).
- [Minimal counterexample](minimal_counterexample.py): one standard-library file, no package installation.
- [Bounded independent comparison](verify_finite.py): 544 image counts, 510 exact closed-form comparisons and 109 recurrence conditions; these are overlapping kinds of checks, not independent samples.
- [Source/version comparison](source-comparison.csv), [retrieval and inspection record](source-inspection.json), [prior-art search](prior-art-search.md).
- [Claims and evidence](claims-and-evidence.md).

```sh
python minimal_counterexample.py
python verify_finite.py
```

Expected counterexample: p=2, k=2, e=3; counts 1,2,2,3; recurrence left=3, right=4. The general note proves that this is the only exception for p prime, k>=1, e>=k+1, I0=1. Finite checking does not establish that uniqueness.

The note corresponds to project T410 and T412/C121. T412 passed [independent AI mathematical evaluation](https://github.com/oz-coden/power-sum-equations/pull/5#issuecomment-7591590695); [independent proof and reproduction code](https://github.com/oz-coden/power-sum-equations/pull/5#issuecomment-7591566725). The [review record](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/proposition-status.json) separates ordinary proof, finite checks, source correspondence, general formalization, human expert review, novelty and priority. The [historical proof](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/papers/theory/phase4-recurrence-supplement.md) is preserved with its original hash and historical candidate label.

General formal proof and human expert review have not been performed. Novelty and priority are unconfirmed. Four earlier/recent bibliographic leads have incomplete original-text inspection. This is a research note. No endorsement by the source authors or a journal is implied.

## Citation and rights

Public author pseudonym: oz-coden. Suggested citation: oz-coden, *A boundary correction for a prime-power residue-count recurrence*, research note, 2026, Power-Sum Equations repository, cite the precise commit used. [BibTeX](CITATION.bib). No DOI or affiliation is assigned or inferred.

Original text/figures are CC BY 4.0 within the rights held by the project author; Python code is MIT. Mathematical facts and ideas carry no additional legal restriction. Third-party PDFs are not redistributed here. See [repository licensing](https://github.com/oz-coden/power-sum-equations/blob/main/foundation/docs/licensing.md).

## PDF regeneration

The Markdown files are authoritative editable sources. Use Pandoc with a Unicode mathematical TeX engine and embedded CJK font. [Build script](build_pdf.sh) records the options used. PDF byte identity can vary with TeX/font versions; source hashes and mathematical text, rather than PDF byte reproducibility across all systems, identify the note. Rendering is editorial presentation, not formal proof.
