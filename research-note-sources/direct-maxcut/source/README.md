# On the proof of optimal hardness of approximation for MaxCut

Research note, version 1.0, 10 December 2026.

A reading companion to OpenAI's direct MaxCut proof, with minor
proof refinements. The goal is to make extraction and local decoding
easier to follow and check. The tree architecture, hardness theorem and
approximation threshold are due to OpenAI. The local changes use one
Fourier cutoff, averaged influence and symmetric Fourier-mass decoding.
The complete mathematical argument is retained relative to its explicitly
stated established inputs.

This is an unrefereed exposition with AI-assisted proof variants. The
dated status paragraph distinguishes the upstream Lean artifacts from
the rewritten arguments here. The Majority Is Stablest cutoff uses
log(1/eta)/log(2); the 2^(s+1) restriction factor is identified as an
improvement on the source's 2^(2s), with no gauge-quotient attribution.
Published Appendix B locators have been checked against their named
versions; the full source commit and PDF checksum are printed in the
bibliography.

AI GENERATION
This note was generated with OpenAI ChatGPT through highly interactive, author-directed review of the cited proofs. AI-assisted checks are not independent peer review or formal verification.

Author: Stuart Hadfield. Affiliation: USRA Research Institute for Advanced
Computer Science. No funding acknowledgment is included.

Contact: stuart.hadfield@columbia.edu.

BUILD
From the root of this source package, run:

    latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex

Use a standard TeX Live installation with the packages named in main.tex.
The result is main.pdf. The alternative is pdflatex, bibtex, pdflatex,
pdflatex, each with main as the job name. The root contains main.tex and
bib.bib; mathematical components and scripts are under source/, figures
under fig/, and finite-check records under data/. No shell escape is
needed. The main build uses the supplied precompiled figure, where present.

ATTRIBUTION
The original theorems and constructions are credited in the note.
OpenAI sources are pinned to release commit
adc7f1241b42e322a6451854ab7e4b4c146bf78a. Upstream Apache 2.0 notices are
retained in source/. No original OpenAI PDF or private review record is
redistributed. No priority for the original theorem is claimed.

The bibliography also points to the short Latent Seminar overview. The
introduction links the community revision and OpenAI's formalization
scope notes, and distinguishes the direct reduction from the separate
Unique Games theorem composed with KKMO. Numbered references continue
to use the pinned original manuscript.

FINITE CHECKS AND FIGURE
Run from the root:

    python3 source/checks/run_current_checks.py
    python3 source/checks/v05_symmetric_decoder_checks.py
    python3 source/checks/folding_checks.py

The historical v05 name identifies the unchanged symmetric-decoder
check; it does not indicate a different public-note version. Stored
records under data/ are retained evidence for unchanged identities.
These checks are not proofs of the reduction.

To regenerate the tree diagram (Python and matplotlib required):

    python3 source/generate_tree_figure.py

Original PDF SHA-256: 32a11e793f6e379c8d750f8f3560a6b0648bee56441efd25bceea9c2b7ffb849

Source: https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/preprints/A-Direct-Proof-of-Optimal-Max-Cut-Hardness-September-23-2026/paper.pdf

An Overview introduces the context, significance and proof idea before the technical proof plan.

LIVING DRAFT
This note is intended for public GitHub and website posting as a living draft,
updated sporadically. No independent human proof sign-off is asserted.
See CHANGELOG.md for revisions.

REUSE AND REVISIONS
Licensing of the added text, figure and original scripts is deferred
pending clarification of release rights. See source/LICENSE.md.
Upstream terms and notices are preserved in the PDF and source package. Version 1.0 is the
initial living draft. Substantive later revisions may advance the
version; small edits are recorded by date in CHANGELOG.md.

PDF NOTICE ATTACHMENTS
The standard embedfile package embeds source/NOTICE.txt and the upstream Apache 2.0 license in the PDF without adding visible pages. The same files remain in the source archive.
