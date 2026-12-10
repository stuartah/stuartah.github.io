# On the spectral refutation of the Exponential Time Hypothesis

Stuart Hadfield, living draft version 1.0, December 10, 2026.

This source accompanies a reading companion to the claimed spectral
ETH refutation of OpenAI and
Shiva Kintali. Its limited purpose is the one-subset recovery regrouping and
a compact prime-power implementation of the fixed-parameter arithmetic.
The theorem and spectral architecture are credited in the manuscript.

The introduction distinguishes this recovery-focused account from
Anthropic's separate tensor-contraction proof, Mazor--Pass's elementary
alternative and O'Donnell's exposition. It also points to the analysis
of constants by Dias--Lima and recent consequences for deterministic
simulation and parameterized algorithms.

The dated status paragraph identifies the sources and the note's local
variants as unrefereed. The note cites Impagliazzo--Paturi for ETH itself
and Impagliazzo--Paturi--Zane, Corollary 1 on journal page 523, for
sparsification. OpenAI's Lemma 3.3 and Eq. (3.14) are explicit points of
comparison. The PDF carries an upstream attribution and license notice;
the source manifest records the scripts and exact finite-check files.

Contact: stuart.hadfield@columbia.edu.

## Build

From the package root, with a standard LaTeX installation:

    pdflatex -halt-on-error -interaction=nonstopmode main.tex
    bibtex main
    pdflatex -halt-on-error -interaction=nonstopmode main.tex
    pdflatex -halt-on-error -interaction=nonstopmode main.tex

Alternatively use `latexmk -pdf -halt-on-error main.tex`.
No shell escape or nonstandard class is required. `main.tex` and `bib.bib`
are at the root; the credited construction and checks appendix are under
`source/components/`. No external figures or Python are needed for the PDF build.

## Exact finite checks

Python 3.10 or later, standard library only:

    python3 source/check_recovery.py --output data/check_recovery_results.json
    python3 source/check_grouped_recovery.py --output data/grouped_recovery_results.json

The first suite is retained from the October 28 note. Its fixed seed is
21458. The second suite, seed 20261210, compares the grouped modular
algorithm against independent exact rational summation on small supplied
deformation systems. The measurements have signed coefficients and some
tuples are infeasible. The tests include orders larger than the residue
characteristic, and the direct polynomials have nonintegral coefficients.
The included JSON files give exact test scope and counts.

These checks do not implement the asymptotic spectral algorithm, certify
an ETH refutation, reproduce a Lean development or establish novelty.

## Attribution and versions

`source/upstream_source.json` records the primary-source URLs and hashes.
The external source papers are not redistributed in this package. The
OpenAI license is retained in `source/THIRD_PARTY_LICENSE_OpenAI.txt` and
the derivative nature of this exposition is stated in `source/NOTICE.txt`.
Licensing of the added text and original scripts is deferred pending
clarification of release rights. See source/LICENSE.md. Upstream terms
and notices are preserved in the PDF and source package.

The concise AI disclosure is on the first page. The source and checks are
AI-assisted; the manuscript makes no claim of independent human peer review
or formal verification. The note gives no practical performance claim.

LIVING DRAFT
This note is intended for public GitHub and website posting as a living draft,
updated sporadically. No independent human proof sign-off is asserted.
See CHANGELOG.md for revisions.

REVISIONS
Version 1.0 is the initial living draft. Substantive later revisions may
advance the version; small edits are recorded by date in CHANGELOG.md.

PDF NOTICE ATTACHMENTS
The standard embedfile package embeds source/NOTICE.txt and the upstream Apache 2.0 license in the PDF without adding visible pages. The same files remain in the source archive.
