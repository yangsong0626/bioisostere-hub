#!/usr/bin/env python3
"""Regression tests for the KB's computed layer. Run: python3 test_kb.py

These exist because a capping bug silently poisoned 57 ΔcLogP values, 52 ΔFsp³
values and 52 exit-vector distances for months: `cap_fragment` promised to cap
attachment points with methyl, but bracketed dummies ([1*], [2*]) parse with
noImplicit=True, so they became bare `[C]` radicals. Single-attachment rows
using plain `*` were fine, which is exactly why nobody noticed.
"""
import csv
import sys
from pathlib import Path

from rdkit import Chem, RDLogger

RDLogger.DisableLog("rdApp.*")
from build_hub import ALL_KB, calc_props, cap_fragment  # noqa: E402

BASE_DIR = Path(__file__).resolve().parent
failures = []


def check(cond, msg):
    if not cond:
        failures.append(msg)


def test_caps_are_methyl():
    """Every attachment point must become a CH3, whatever notation it used."""
    for frag in ("*C(=O)O", "[1*]c1ccc([2*])cc1", "[1*]C12CCCC([2*])(C1)C2", "*c1nn[nH]n1"):
        capped = cap_fragment(frag)
        mol = Chem.MolFromSmiles(capped)
        check(mol is not None, f"cap_fragment({frag!r}) -> unparseable {capped!r}")
        if mol is None:
            continue
        check("[C]" not in capped,
              f"cap_fragment({frag!r}) left a bare carbon radical: {capped!r}")
        for atom in mol.GetAtoms():
            if atom.GetDegree() == 1 and atom.GetSymbol() == "C":
                check(atom.GetTotalNumHs() == 3,
                      f"cap_fragment({frag!r}): terminal C has "
                      f"{atom.GetTotalNumHs()} H, expected 3 -- {capped!r}")


def test_known_cap_values():
    """Pin the two notations against hand-checked molecules."""
    # [1*]c1ccc([2*])cc1 capped is p-xylene: MW 106.17
    mw = calc_props(cap_fragment("[1*]c1ccc([2*])cc1"))["MW"]
    check(abs(mw - 106.17) < 0.02, f"capped p-phenylene MW {mw:.2f}, expected 106.17")
    # *C(=O)O capped is acetic acid: MW 60.05
    mw = calc_props(cap_fragment("*C(=O)O"))["MW"]
    check(abs(mw - 60.05) < 0.02, f"capped carboxylic acid MW {mw:.2f}, expected 60.05")


def test_all_smiles_parse():
    for item in ALL_KB:
        for field in ("original_smiles", "replacement_smiles"):
            check(Chem.MolFromSmiles(item[field]) is not None,
                  f"{item['id']}: unparseable {field} {item[field]!r}")


def test_csv_deltas_match_rdkit():
    """Every Δ in the shipped CSV must be reproducible from its SMILES."""
    path = BASE_DIR / "bioisostere_kb.csv"
    if not path.exists():
        failures.append("bioisostere_kb.csv missing -- run build_hub.py")
        return
    tol = {"delta_mw": 0.05, "delta_clogp": 0.005, "delta_tpsa": 0.05,
           "delta_fsp3": 0.0005}
    with open(path, encoding="utf-8-sig") as fh:
        rows = list(csv.DictReader(fh))
    check(len(rows) == len(ALL_KB), f"CSV has {len(rows)} rows, KB has {len(ALL_KB)}")
    for row in rows:
        po = calc_props(cap_fragment(row["original_smiles"]))
        pr = calc_props(cap_fragment(row["replacement_smiles"]))
        got = {
            "delta_mw": pr["MW"] - po["MW"],
            "delta_clogp": pr["cLogP"] - po["cLogP"],
            "delta_tpsa": pr["TPSA"] - po["TPSA"],
            "delta_fsp3": pr["Fsp3"] - po["Fsp3"],
        }
        for key, want in got.items():
            check(abs(float(row[key]) - want) < tol[key],
                  f"{row['id']}: {key} is {row[key]} but recomputes to {want:.3f}")


def test_ids_unique():
    seen = set()
    for item in ALL_KB:
        check(item["id"] not in seen, f"duplicate id {item['id']}")
        seen.add(item["id"])


def test_every_row_has_evidence():
    from references import TIERS, evidence_for
    for item in ALL_KB:
        src = "AI原创概念" if item.get("is_denovo") else (
            "前沿文献挖掘" if item.get("is_frontier") else "经典药化")
        ev = evidence_for(item["id"], src)
        check(ev["tier"] in TIERS, f"{item['id']}: bad tier {ev['tier']!r}")
        check(ev["tier"] != "A" or ev["citation_keys"],
              f"{item['id']}: tier A with no citation")


def main():
    tests = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for fn in tests:
        before = len(failures)
        fn()
        status = "✓" if len(failures) == before else "✗"
        print(f"  {status} {fn.__name__}")
    if failures:
        print(f"\n{len(failures)} failure(s):", file=sys.stderr)
        for f in failures[:40]:
            print(f"  ✗ {f}", file=sys.stderr)
        return 1
    print(f"\n✓ all {len(tests)} checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
