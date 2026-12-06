"""Public-domain English plaintext for demo 1, from Project Gutenberg.

Five novels, split by whole book so that no training plaintext appears at test
time: four for training and Frankenstein for testing.

Books are downloaded once into `data/raw/` (not committed) and read from there
afterwards. The SHA-256 of each file as I downloaded it (2026-12-06) is pinned
below; Gutenberg sometimes edits its files, so a different hash only warns.
"""

import hashlib
import re
import unicodedata
import urllib.request
import warnings
from pathlib import Path

from .classical import normalize
from .paths import DATA

RAW = DATA / "raw"
URL = "https://www.gutenberg.org/cache/epub/{id}/pg{id}.txt"

BOOKS = {
    1342: {"title": "Pride and Prejudice", "author": "Jane Austen", "split": "train",
           "sha256": "3f6bb9d6f78e0293b56acd4714dd68cb7d6d1d293402031ce9d5a216bcaf9d75"},
    2701: {"title": "Moby Dick; Or, The Whale", "author": "Herman Melville", "split": "train",
           "sha256": "b5e88b71a1cda068e9ab1d94344c9d932338ba6da1a66def97a1aecd9cfcc87d"},
    98: {"title": "A Tale of Two Cities", "author": "Charles Dickens", "split": "train",
         "sha256": "d54c2b80d40a40b982cd88852c6180bb944d95acdb028af3d0e01a1750681784"},
    1661: {"title": "The Adventures of Sherlock Holmes", "author": "Arthur Conan Doyle", "split": "train",
           "sha256": "922e2a12ccb43a4c9544c260b2166c6ad2097aeb5957faeee113f173bb857cd0"},
    84: {"title": "Frankenstein; or, The Modern Prometheus", "author": "Mary Wollstonecraft Shelley",
         "split": "test", "sha256": "2b97b7f8aad508649481d8dd4f6b54f9b965ddb3ba634e9151c815f537b49e42"},
}

_START = re.compile(r"^.*\*\*\* ?START OF (THE|THIS) PROJECT GUTENBERG.*$", re.MULTILINE)
_END = re.compile(r"^.*\*\*\* ?END OF (THE|THIS) PROJECT GUTENBERG.*$", re.MULTILINE)
# Captions may hold one nested bracket, e.g. "[_Copyright 1894 by George Allen._]".
_ILLUSTRATION = re.compile(r"\[Illustration(?:[^\[\]]|\[[^\[\]]*\])*\]")


def download(book_id: int, raw_dir: Path = RAW) -> Path:
    """Path to the book's text file, downloading it first if it is not there yet."""
    path = Path(raw_dir) / f"pg{book_id}.txt"
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(URL.format(id=book_id), headers={"User-Agent": "aicrypt-course-demo"})
        with urllib.request.urlopen(request, timeout=60) as response:
            data = response.read()
        tmp = path.with_suffix(".part")
        tmp.write_bytes(data)
        tmp.replace(path)
    expected = BOOKS.get(book_id, {}).get("sha256")
    actual = hashlib.sha256(path.read_bytes()).hexdigest()
    if expected and actual != expected:
        warnings.warn(
            f"{path.name}: SHA-256 {actual[:12]}... differs from the pinned {expected[:12]}...; "
            "Gutenberg may have edited the file, so results can differ slightly from those in figures/.",
            stacklevel=2,
        )
    return path


def strip_gutenberg(raw: str) -> str:
    """The book's own text: drop the Gutenberg header, licence and illustration captions."""
    start, end = _START.search(raw), _END.search(raw)
    if not start or not end or end.start() < start.end():
        raise ValueError("Project Gutenberg START/END markers not found")
    body = raw[start.end() : end.start()]
    return _ILLUSTRATION.sub(" ", body)


def clean_text(text: str) -> str:
    """Letters only, uppercase; accented letters keep their base letter (é -> E)."""
    decomposed = unicodedata.normalize("NFKD", text)
    return normalize(decomposed)


def load_book(book_id: int, raw_dir: Path = RAW) -> str:
    """One book as a single string of A-Z."""
    path = download(book_id, raw_dir)
    return clean_text(strip_gutenberg(path.read_text(encoding="utf-8-sig")))


def load_split(split: str, raw_dir: Path = RAW) -> dict[int, str]:
    """{book id: letters} for every book in the split ("train" or "test").

    Books stay separate so that no sampled window straddles two books.
    """
    ids = [book_id for book_id, info in BOOKS.items() if info["split"] == split]
    if not ids:
        raise ValueError(f"unknown split {split!r}; expected 'train' or 'test'")
    return {book_id: load_book(book_id, raw_dir) for book_id in ids}
