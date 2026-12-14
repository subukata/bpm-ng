"""Real data of the revision experiments (experiments/PLAN.md, section 2.2): clustering-data-v1 1.2.0.

Selection rule (fixed before the experiments): for C=2048, every data set of the collection with at least 50,000
objects (digits70k, fashion70k, worms_64, birch1, birch2, worms_2); for C=32, every data set of the uci battery
(plus the scikit-learn digits of the submitted version, loaded by experiments.learning).

Preprocessing (section 2.3): images (mnist battery) divided by 255; other data standardized with the mean and the
standard deviation of the training part (features with zero variance there are dropped).  Split: 75% training and
25% evaluation, stratified by the reference labels (labels0), one split per seed.

The parsed matrices are cached as .npy under experiments/rev1/data_cache/ (ignored by git); the cache records the
SHA-256 of the source file and is rebuilt when it changes.  The source files are never modified.
"""
from __future__ import annotations

import gzip
import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from sklearn.model_selection import train_test_split

from experiments.rev1.common import REPOSITORY, REV1

COLLECTION = REPOSITORY / "dataset" / "clustering-data-v1"
CACHE = REV1 / "data_cache"
VERSION = "1.2.0"
LARGE = ("digits70k", "fashion70k", "worms_64", "birch1", "birch2", "worms_2")
UCI = ("ecoli", "glass", "ionosphere", "sonar", "statlog", "wdbc", "wine", "yeast")
BATTERY = {name: "mnist" for name in ("digits70k", "fashion70k")}
BATTERY.update({name: "sipu" for name in ("worms_64", "birch1", "birch2", "worms_2")})
BATTERY.update({name: "uci" for name in UCI})


@dataclass(frozen=True)
class Split:
    name: str
    train: np.ndarray
    evaluation: np.ndarray
    train_labels: np.ndarray
    evaluation_labels: np.ndarray
    preprocessing: str


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _parse(path: Path) -> np.ndarray:
    with gzip.open(path, "rt", encoding="ascii") as handle:
        rows = [np.array(line.split(), dtype=np.float64) for line in handle if line.strip()]
    return np.vstack(rows) if rows[0].size > 1 else np.concatenate(rows)


def load(name: str) -> tuple[np.ndarray, np.ndarray]:
    """The data matrix (float64; uint8-exact for images) and the reference labels of one data set."""
    battery = BATTERY[name]
    data_path = COLLECTION / battery / f"{name}.data.gz"
    label_path = COLLECTION / battery / f"{name}.labels0.gz"
    CACHE.mkdir(parents=True, exist_ok=True)
    meta_path = CACHE / f"{name}.json"
    source = {"data_sha256": _sha256(data_path), "labels_sha256": _sha256(label_path), "version": VERSION}
    if meta_path.exists() and json.loads(meta_path.read_text(encoding="utf-8")) == source:
        data = np.load(CACHE / f"{name}.data.npy")
        labels = np.load(CACHE / f"{name}.labels.npy")
    else:
        data = _parse(data_path)
        labels = _parse(label_path).astype(np.int64)
        if data.ndim == 1:
            data = data[:, None]
        stored = data.astype(np.uint8) if battery == "mnist" else data
        if battery == "mnist":
            assert np.array_equal(stored, data), name
        np.save(CACHE / f"{name}.data.npy", stored)
        np.save(CACHE / f"{name}.labels.npy", labels)
        meta_path.write_text(json.dumps(source), encoding="utf-8")
        data = stored
    assert data.shape[0] == labels.shape[0], (name, data.shape, labels.shape)
    return np.asarray(data, dtype=np.float64), labels


def split(name: str, seed: int) -> Split:
    data, labels = load(name)
    train_index, evaluation_index = train_test_split(
        np.arange(data.shape[0]), test_size=0.25, stratify=labels, random_state=seed
    )
    train, evaluation = data[train_index], data[evaluation_index]
    if BATTERY[name] == "mnist":
        train, evaluation = train / 255.0, evaluation / 255.0
        rule = "divided by 255"
    else:
        mean = train.mean(axis=0)
        std = train.std(axis=0)
        keep = std > 0
        train = (train[:, keep] - mean[keep]) / std[keep]
        evaluation = (evaluation[:, keep] - mean[keep]) / std[keep]
        rule = f"standardized with the training part ({int(keep.sum())} of {keep.size} features kept)"
    return Split(name, np.ascontiguousarray(train), np.ascontiguousarray(evaluation), labels[train_index],
                 labels[evaluation_index], rule)


if __name__ == "__main__":  # build the cache and print the shapes
    for dataset in LARGE:
        x, y = load(dataset)
        print(dataset, x.shape, "labels", np.unique(y).size, "min", x.min(), "max", x.max(), flush=True)
