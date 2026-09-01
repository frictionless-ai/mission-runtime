#!/usr/bin/env python3
"""Deterministic stratified 60/40 split of the trigger corpus.

Strata = (expect, primary gap or pass class), so every gap ID and pass-through
class is represented in both train and held-out sets (skill-creator
methodology: tune the description on train, select by held-out score).

Usage:
    python3 evals/split_corpus.py

Writes evals/trigger-corpus/train.json and heldout.json, prints statistics.
Stdlib only.
"""

import hashlib
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CORPUS = os.path.join(HERE, "trigger-corpus", "corpus.json")
TRAIN_FRACTION = 0.6


def stratum(case: dict) -> str:
    if case["expect"] == "uplift":
        return "gap:" + case["gaps"][0]
    return "class:" + case["class"]


def validate(case: dict) -> None:
    assert case.get("id") and case.get("text"), f"missing id/text: {case}"
    assert case.get("executor") in ("self", "fork"), f"bad executor: {case['id']}"
    assert case.get("expect") in ("uplift", "pass"), f"bad expect: {case['id']}"
    if case["expect"] == "uplift":
        assert case.get("gaps") and case.get("route"), f"uplift case missing gaps/route: {case['id']}"
        assert all(g in {"G1", "G2", "G3", "G4", "G5", "G6", "G7", "G8"} for g in case["gaps"]), case["id"]
    else:
        assert case.get("class") in {"protected", "complete", "register-only", "delegation-self"}, case["id"]


def main() -> int:
    with open(CORPUS) as fh:
        corpus = json.load(fh)
    cases = corpus["cases"]

    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)), "duplicate case ids"
    for c in cases:
        validate(c)

    strata = defaultdict(list)
    for c in cases:
        strata[stratum(c)].append(c)

    train, heldout = [], []
    for key in sorted(strata):
        # Deterministic order within a stratum: sha256 of the case id.
        members = sorted(strata[key], key=lambda c: hashlib.sha256(c["id"].encode()).hexdigest())
        n_train = max(1, round(len(members) * TRAIN_FRACTION))
        if n_train >= len(members):
            n_train = len(members) - 1 if len(members) > 1 else 1
        train.extend(members[:n_train])
        heldout.extend(members[n_train:])

    for name, subset in (("train.json", train), ("heldout.json", heldout)):
        path = os.path.join(HERE, "trigger-corpus", name)
        with open(path, "w") as fh:
            json.dump({"meta": corpus["meta"], "cases": subset}, fh, indent=2)

    def stats(subset):
        gap_counts, class_counts = defaultdict(int), defaultdict(int)
        for c in subset:
            if c["expect"] == "uplift":
                for g in c["gaps"]:
                    gap_counts[g] += 1
            else:
                class_counts[c["class"]] += 1
        return gap_counts, class_counts

    total_gaps, total_classes = stats(cases)
    print(f"total cases: {len(cases)}  (uplift: {sum(1 for c in cases if c['expect']=='uplift')}, "
          f"pass: {sum(1 for c in cases if c['expect']=='pass')})")
    print("per gap (a case may carry several):",
          " ".join(f"{g}={total_gaps[g]}" for g in sorted(total_gaps)))
    print("per pass class:",
          " ".join(f"{k}={v}" for k, v in sorted(total_classes.items())))
    print(f"train: {len(train)}  heldout: {len(heldout)}  "
          f"(fraction {len(train)/len(cases):.2f}/{len(heldout)/len(cases):.2f})")
    for name, subset in (("train", train), ("heldout", heldout)):
        g, k = stats(subset)
        print(f"  {name}: gaps {{{' '.join(f'{x}={g[x]}' for x in sorted(g))}}} "
              f"classes {{{' '.join(f'{x}={k[x]}' for x in sorted(k))}}}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
