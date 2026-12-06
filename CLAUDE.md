# CLAUDE.md

Guidance for Claude (and other assistants) working in this repository.

## Project context

- Course: Cryptography and Security, AGH University of Krakow, winter semester
  2026/27; lecturer Prof. Marek R. Ogiela. Project theme #22, "AI-assisted
  cryptanalysis". Solo project by António.
- Graded deliverable: a ~20-slide presentation (a broad survey of the field).
  This repo holds the Python/Jupyter demos that back two of its slides; the demos
  support the talk, they are not the main deliverable. Projects are evaluated by
  mid-January 2027, with roughly 6 hours of work a week, so keep scope small.
- Slide plan, demo targets and the 48 checked references:
  `docs/survey-outline-and-references.md`. It is a snapshot; the master copy is
  the Claude Doc linked at its top. If they disagree, the doc wins.

## Demo targets

**Demo 1, classical cipher-type classifier (slide 6)**
- Data: public-domain English text, letters only; random keys for Caesar,
  Vigenère (key length 3 to 10), monoalphabetic substitution and columnar
  transposition; ciphertext lengths 50, 100, 200, 500.
- Model: classifier on engineered features (index of coincidence, letter
  frequencies, bigram statistics) after Focardi & Luccio 2018 and NCID
  (Leierzopf et al. 2021); a small character CNN only if time allows.
- Exhibit 1: accuracy vs ciphertext length, one line per model.
- Exhibit 2: confusion matrix at 100 characters.
- Exhibit 3: table comparing an ML key predictor with a classical chi-squared
  Vigenère solver (tests the slide-7 claim that classical methods already suffice).

**Demo 2, Gohr's Speck32/64 neural distinguisher (slide 10)**
- Cipher: `src/aicrypt/speck.py` (vectorised NumPy, checked against the
  published test vector in `tests/`).
- Data: pairs with input difference (0x0040, 0x0000), labelled real vs random,
  as in Gohr's code (https://github.com/agohr/deep_speck).
- Model: Gohr's residual network in its small one-block form, 5 and 6 rounds
  (7 if time allows). Baseline: logistic regression or a small MLP on ciphertext
  differences.
- Exhibit 4: validation accuracy by rounds, ours beside Gohr's published values
  (copied from the paper, with the table cited), plus sample counts and training time.
- Exhibit 5: training curve for one round count.
- Framing: this reproduces a distinguisher, not Gohr's 11-round key recovery,
  and says nothing about full-round Speck.

**Optional, ASCAD side-channel demo**: only after demos 1 and 2 are done. Small
Zaid-style CNN on ASCAD fixed-key traces, key rank vs number of attack traces.
Check the download size first.

## Reproducibility rules

- Python only. Reusable code lives in `src/aicrypt/`; notebooks import it rather
  than duplicating it. Add a test in `tests/` for any cipher implementation
  (published test vectors where they exist).
- Fixed seeds: start every notebook with `rng = set_seed(SEED)` (SEED = 2026) and
  pass `rng` into data generation; no unseeded randomness.
- Pinned dependencies in `requirements.txt`; when adding a package, pin its
  exact version and check it installs on Python 3.10 to 3.13.
- Must run on a CPU laptop or free Colab in reasonable time; state sample counts
  and wall-clock time next to each result.
- Save every exhibit as a file in `figures/` (PNG for the slide, CSV for the
  numbers behind it) with a descriptive name, e.g.
  `exhibit4_speck_accuracy_by_rounds.png`. Slides use these files.
- Large data and model weights stay out of git (`data/`, `models/`).
- Keep `README.md` short and current: setup, how to run, what each notebook makes.

## Accuracy and honesty rules

- Be precise about what AI can and cannot do. Keep these apart and never blur
  them: classical ciphers; reduced-round or lightweight ciphers; side-channel
  attacks on implementations; full-strength modern cryptosystems (AES, RSA,
  SHA-2/3, ML-KEM), against which no AI attack works. Flag hype and contested
  claims.
- Never invent numbers, results or references. Every figure quoted in a
  notebook, README or slide note must come from our own run (reproducible from
  this repo) or from a cited source (authors, year, venue, link). If a value
  is not verified, say so instead of guessing.
- Report our results as they come out, including when they fall short of the
  published ones.

## Writing

English, academic but clear. Slide text concise. Link results to the course
topics (classical ciphers, symmetric ciphers such as AES, public-key systems,
hashes, signatures, key exchange) where it fits.
