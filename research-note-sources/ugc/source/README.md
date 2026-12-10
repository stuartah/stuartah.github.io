# On the latent-noise proof of the Unique Games Conjecture

Research note, version 1.0, 10 December 2026.

A detailed reading companion to OpenAI's latent-noise Unique Games
reduction. The goal is to expose the dependencies, covering argument,
local Fourier decoder and clean-coordinate reconstruction. The note's
contribution is limited to exposition, local simplifications and explicit
estimates. It makes no independent claim to resolve the Unique Games
Conjecture. Full construction-specific proofs and appendices are retained;
established input theorems are stated, not reproved.

This is an unrefereed exposition with AI-assisted proof variants.
Elboim's 9 October 2026 short proof already gives direct covering and a
linear useful-advice bound. The note now credits that overlap explicitly;
its additional covering estimate is b >= a - sqrt(eta a), yielding the
10 eta prefactor, together with explicit EKL inverse and latent bounds.
Related local Fourier decoding is credited at the point of use. The
upstream Lean artifacts do not cover these variants or the EKL route.

Moshkovitz's ECCC TR26-353 and the earlier Claude exposition prepared for
Lance Fortnow are complementary reading guides. The present note retains
complete construction-specific proofs and the scoped refinements listed
in its introduction. The title identifies the latent-noise route and
distinguishes the note from Moshkovitz's exposition.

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
bib.bib; mathematical components and scripts are under source/, and
finite-check records under data/. No shell escape or external figures
are needed.

ATTRIBUTION
The original theorems and constructions are credited in the note.
OpenAI sources are pinned to release commit
adc7f1241b42e322a6451854ab7e4b4c146bf78a. Upstream Apache 2.0 notices are
retained in source/. No original OpenAI PDF or private review record is
redistributed. No priority for the original theorem is claimed.

FINITE CHECKS
Run from the root (Python standard library only):

    python3 source/checks/check_full_identities.py

This checks quadratic blocks over two small fields, exact affine keys,
the displayed inverse-bound constants and translation-path normalization.
Results are written to data/full_identity_checks.json. Earlier unchanged
component checks are retained in source/checks/prior/ and
data/prior_identity_checks.json and reused by hash. The earlier script
can also be run separately. No empirical benchmark dataset or external
figure is required.

Original PDF SHA-256: 04d0290a9cb7ee815060f82cf556cee893d32b5255613160ca8b8d02a5fe1289

Source: https://github.com/openai/math/blob/adc7f1241b42e322a6451854ab7e4b4c146bf78a/preprints/The-Unique-Games-Theorem-September-23-2026/paper.pdf

An Overview introduces the context, significance and proof idea before the technical proof plan.

LIVING DRAFT
This note is intended for public GitHub and website posting as a living draft,
updated sporadically. No independent human proof sign-off is asserted.
See CHANGELOG.md for revisions.

REUSE AND REVISIONS
Licensing of the added text and original scripts is deferred pending
clarification of release rights. See source/LICENSE.md. Upstream terms
and notices are preserved in the PDF and source package.
Version 1.0 is the initial living draft. Substantive later revisions may
advance the version; small edits are recorded by date in CHANGELOG.md.

PDF NOTICE ATTACHMENTS
The standard embedfile package embeds source/NOTICE.txt and the upstream Apache 2.0 license in the PDF without adding visible pages. The same files remain in the source archive.
