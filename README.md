# AI-Assisted Cryptanalysis: Notebook Demos

Python/Jupyter demos for my project on theme "AI-assisted cryptanalysis", in
Cryptography and Security (AGH University of Krakow, winter semester 2026/27,
Prof. Marek R. Ogiela). The graded deliverable is a ~20-slide presentation; these
notebooks produce the exhibits for its two demo slides.

| Notebook | Slide | What it shows |
| --- | --- | --- |
| `notebooks/01_classical_cipher_id.ipynb` | 6 | A classifier that tells classical cipher types apart from ciphertext alone. Writes `figures/exhibit1_cipher_id_accuracy_by_length.{png,csv}`, `figures/exhibit2_cipher_id_confusion_100.{png,csv}` and `figures/exhibit3_vigenere_key_recovery.{png,csv}` (plus `_paired_differences.csv`); runs in about 65 s on a laptop CPU |
| `notebooks/02_speck_neural_distinguisher.ipynb` | 10 | A reproduction of Gohr's (CRYPTO 2019) neural distinguisher for 5- and 6-round Speck32/64 |

The survey outline, slide plan and references are in
[`docs/survey-outline-and-references.md`](docs/survey-outline-and-references.md).

## Setup

Python 3.12 is recommended (3.10 to 3.13 work). Everything runs on a CPU.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .            # makes `import aicrypt` work from the notebooks
python -m pytest            # checks every cipher against published test vectors
jupyter lab
```

On Google Colab, clone or upload the repo, then run
`%pip install -r requirements.txt && %pip install -e .` in the first cell.

## Data

Demo 1 encrypts windows of five public-domain novels from Project Gutenberg. On
first use, `aicrypt.corpus` downloads them (about 4.6 MB) into `data/raw/`. The
split is by whole book, so no test plaintext is seen in training:

| Split | Gutenberg ID | Book |
| --- | --- | --- |
| train | 1342 | Jane Austen, *Pride and Prejudice* |
| train | 2701 | Herman Melville, *Moby Dick* |
| train | 98 | Charles Dickens, *A Tale of Two Cities* |
| train | 1661 | Arthur Conan Doyle, *The Adventures of Sherlock Holmes* |
| test | 84 | Mary Shelley, *Frankenstein* |

The SHA-256 of each file as downloaded on 2026-12-06 is pinned in
`src/aicrypt/corpus.py`; a warning appears if Gutenberg has since edited a file.

## Layout

```text
notebooks/   demo notebooks (one per demo)
src/aicrypt/ reusable code: ciphers, corpus, data generation, features, classifiers, Vigenère solvers, seeding, paths
tests/       quick checks for the code in src/
data/        generated or downloaded data (not committed)
models/      trained weights (not committed)
figures/     saved exhibits used on the slides (committed)
docs/        survey outline and references
```

## Reproducibility

- Every notebook calls `aicrypt.set_seed(2026)` first and passes the returned
  NumPy `Generator` to data generation.
- Direct dependencies are pinned in `requirements.txt`.
- Each exhibit is written to `figures/` as a PNG (and the numbers behind it as a
  CSV), so the slides never depend on re-running a notebook.
