"""Point this at YOUR molecule and it tells you what in it is replaceable.

Why this exists
---------------
The library is organised by functional group: to use it you must already have
decided "I want to replace this carboxylic acid". That is not how the question
arrives. It arrives as a specific compound with a specific problem -- DMPK came
back with high clearance, tox flagged an aniline, the series is stuck behind
someone else's patent -- and the chemist wants to know what on THIS molecule
can be swapped, and what each swap would do to IT.

So: paste a SMILES, get back every library transformation that applies to it,
each one actually carried out, with properties computed on the real product
rather than on an isolated fragment. A delta measured on a capped fragment and
the same delta on a 450 Da molecule are not the same number, and the second one
is the one that decides anything.

    python3 suggest.py "Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1"
    python3 suggest.py <SMILES> --goal lower-logp --tier A
    python3 suggest.py <SMILES> --sdf out.sdf

Every suggestion carries its evidence tier and DOI, so a ranked list never
quietly mixes a result from a published paper with an untested idea.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# An idea you cannot make is not a suggestion. Where two candidates are
# otherwise equal, the one somebody can actually run next week goes first.
SYNTH_ORDER = {"易": 0, "中": 1, "难": 2}

# Goal keyword -> (library goal tags it matches, how to score a candidate).
# Scores are "how much this helps", so bigger is better in every case.
GOALS = {
    "lower-logp": ("降cLogP", lambda d: -d["cLogP"]),
    "raise-logp": ("提透膜性/BBB", lambda d: d["cLogP"]),
    "lower-tpsa": ("提透膜性/BBB", lambda d: -d["TPSA"]),
    "solubility": ("提水溶性", lambda d: -d["cLogP"] + 0.3 * d["TPSA"]),
    "metabolism": ("阻断代谢", lambda d: 0.0),
    "escape-flat": ("提高三维性", lambda d: 10 * d["Fsp3"]),
    "patent": ("专利突破", lambda d: 0.0),
}


def mapped_smarts(fragment: str, pin_degree: bool) -> str | None:
    """A fragment SMILES as one side of a mapped reaction SMARTS.

    Attachment points (`*`, `[1*]`, `[2*]`) become mapped any-atom queries
    `[*:1]`, `[*:2]` so the bond to the rest of the molecule is preserved
    across the transformation.

    pin_degree fixes the connectivity of every non-attachment atom on the
    left-hand side. Without it `*C` -- a methyl -- also matches the carbon of a
    CF3 with a fluorine standing in for the attachment point, and the
    "transformation" tears the molecule apart. Only the left side gets this;
    pinning the product would stop it from bonding to anything.
    """
    from rdkit import Chem

    mol = Chem.MolFromSmiles(fragment)
    if mol is None:
        return None
    seen = 0
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 0:
            seen += 1
            atom.SetAtomMapNum(atom.GetIsotope() or seen)
            atom.SetIsotope(0)
    if pin_degree:
        params = Chem.AdjustQueryParameters.NoAdjustments()
        params.adjustDegree = True
        params.adjustDegreeFlags = Chem.ADJUST_IGNOREDUMMIES
        mol = Chem.AdjustQueryProperties(mol, params)
    smarts = Chem.MolToSmarts(mol)
    # MolToSmarts writes a mapped dummy as [#0:n], which matches only a real
    # dummy atom. The whole point is that it matches whatever is attached.
    return re.sub(r"\[#0([^\]]*?):(\d+)\]", r"[*:\2]", smarts)


def reaction_for(entry: dict):
    from rdkit.Chem import AllChem

    left = mapped_smarts(entry["original_smiles"], pin_degree=True)
    right = mapped_smarts(entry["replacement_smiles"], pin_degree=False)
    if left is None or right is None:
        return None
    try:
        return AllChem.ReactionFromSmarts(f"{left}>>{right}")
    except Exception:
        return None


def props(mol) -> dict:
    from rdkit.Chem import Crippen, Descriptors, rdMolDescriptors

    return {
        "MW": Descriptors.MolWt(mol),
        "cLogP": Crippen.MolLogP(mol),
        "TPSA": rdMolDescriptors.CalcTPSA(mol),
        "HBD": rdMolDescriptors.CalcNumHBD(mol),
        "HBA": rdMolDescriptors.CalcNumHBA(mol),
        "Fsp3": rdMolDescriptors.CalcFractionCSP3(mol),
    }


def apply_all(smiles: str, kb: list) -> list:
    """Every library transformation that applies, carried out on this molecule."""
    from rdkit import Chem

    parent = Chem.MolFromSmiles(smiles)
    if parent is None:
        raise SystemExit(f"Could not parse SMILES: {smiles}")
    parent_smiles = Chem.MolToSmiles(parent)
    parent_props = props(parent)
    parent_atoms = parent.GetNumHeavyAtoms()

    results, seen = [], set()
    for entry in kb:
        rxn = reaction_for(entry)
        if rxn is None:
            continue
        try:
            runs = rxn.RunReactants((parent,))
        except Exception:
            continue
        for products in runs:
            for product in products:
                try:
                    Chem.SanitizeMol(product)
                    out = Chem.MolToSmiles(product)
                except Exception:
                    continue
                if not out or out == parent_smiles:
                    continue
                # A transformation that shrinks the molecule to a stub has
                # matched something it should not have; drop it rather than
                # present a fragment as a design idea.
                if product.GetNumHeavyAtoms() < 0.6 * parent_atoms:
                    continue
                if "." in out:          # fell apart into pieces
                    continue
                key = (entry["id"], out)
                if key in seen:
                    continue
                seen.add(key)
                new = props(product)
                results.append({
                    "entry": entry,
                    "smiles": out,
                    "delta": {k: new[k] - parent_props[k] for k in parent_props},
                    "props": new,
                })
    return parent_smiles, parent_props, results


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("smiles", help="the molecule you are working on")
    ap.add_argument("--goal", choices=sorted(GOALS),
                    help="rank by what you are trying to fix")
    ap.add_argument("--tier", default="AB",
                    help="evidence tiers to include, e.g. A, AB, ABD (default AB)")
    ap.add_argument("--limit", type=int, default=25, help="how many transformations to show")
    ap.add_argument("--variants", type=int, default=2,
                    help="products to list per transformation (sites x orientations)")
    ap.add_argument("--sdf", help="also write the products to this SDF file")
    args = ap.parse_args()

    from build_hub import enrich_kb

    kb = enrich_kb()
    parent_smiles, parent_props, hits = apply_all(args.smiles, kb)

    tiers = set(args.tier.upper())
    hits = [h for h in hits if h["entry"]["evidence_tier"] in tiers]
    if args.goal:
        tag, score = GOALS[args.goal]
        # Rows the library already tags for this goal come first, then by how
        # much the change actually helps. Evidence tier is a tiebreak only: it
        # is its own badge and its own filter, and letting it outrank the size
        # of the effect would bury a large, well-reviewed win under a tiny
        # primary-literature one.
        hits.sort(key=lambda h: (tag not in (h["entry"].get("goals") or []),
                                 -score(h["delta"]),
                                 SYNTH_ORDER.get(h["entry"].get("sa_difficulty"), 9),
                                 h["entry"]["evidence_tier"]))
    else:
        hits.sort(key=lambda h: (h["entry"]["evidence_tier"],
                                 SYNTH_ORDER.get(h["entry"].get("sa_difficulty"), 9),
                                 h["entry"]["id"]))

    print(f"\n输入: {parent_smiles}")
    print(f"      MW {parent_props['MW']:.1f}  cLogP {parent_props['cLogP']:.2f}  "
          f"TPSA {parent_props['TPSA']:.1f}  HBD {parent_props['HBD']:.0f}  "
          f"HBA {parent_props['HBA']:.0f}  Fsp3 {parent_props['Fsp3']:.2f}")
    n_tx = len({h["entry"]["id"] for h in hits})
    print(f"\n{n_tx} 种可用改造 / {len(hits)} 个产物（证据等级 {args.tier.upper()}）"
          + (f"，按「{args.goal}」排序" if args.goal else "") + "：\n")

    # One transformation can apply at several sites, and an unsymmetrical
    # replacement can go on in either orientation. Those are variants of one
    # idea, not separate ideas, so group them and show the spread.
    groups: dict[str, list] = {}
    for hit in hits:
        groups.setdefault(hit["entry"]["id"], []).append(hit)
    ordered = list(dict.fromkeys(h["entry"]["id"] for h in hits))

    for rid in ordered[:args.limit]:
        variants = groups[rid]
        e = variants[0]["entry"]
        doi = (e.get("doi") or "").split(";")[0].strip()
        print(f"  [{e['evidence_tier']}] {e['id']:<10} {e['original_name']} → {e['replacement_name']}"
              f"   合成: {e.get('sa_difficulty', '?')}")

        def spread(key, fmt, scale=1):
            values = sorted(v["delta"][key] * scale for v in variants)
            if abs(values[0] - values[-1]) < 1e-6:
                return format(values[0], fmt)
            return f"{format(values[0], fmt)}~{format(values[-1], fmt)}"

        print(f"       ΔcLogP {spread('cLogP', '+.2f')}  ΔTPSA {spread('TPSA', '+.1f')}  "
              f"ΔMW {spread('MW', '+.1f')}  ΔHBD {spread('HBD', '+.0f')}  "
              f"ΔHBA {spread('HBA', '+.0f')}  ΔFsp³ {spread('Fsp3', '+.3f')}")
        for variant in variants[:args.variants]:
            print(f"       · {variant['smiles']}")
        if len(variants) > args.variants:
            print(f"       · …… 另有 {len(variants) - args.variants} 个位点/取向")
        if doi:
            print(f"       {e.get('reference', '')[:88]}")
            print(f"       https://doi.org/{doi}")
        print()

    if len(ordered) > args.limit:
        print(f"  …… 另有 {len(ordered) - args.limit} 种改造，用 --limit 调整\n")

    if args.sdf:
        from rdkit import Chem

        writer = Chem.SDWriter(args.sdf)
        for hit in hits:
            mol = Chem.MolFromSmiles(hit["smiles"])
            if mol is None:
                continue
            e = hit["entry"]
            mol.SetProp("_Name", f"{e['id']}_{e['replacement_name']}")
            mol.SetProp("bioisostere_id", e["id"])
            mol.SetProp("transformation", f"{e['original_name']} -> {e['replacement_name']}")
            mol.SetProp("evidence_tier", e["evidence_tier"])
            mol.SetProp("doi", e.get("doi", ""))
            for key, value in hit["delta"].items():
                mol.SetProp(f"delta_{key}", f"{value:.3f}")
            writer.write(mol)
        writer.close()
        print(f"✓ 写出 {args.sdf}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
