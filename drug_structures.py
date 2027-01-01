"""Resolve the drugs named in success/failure cases to real structures.

Why this exists
---------------
Every card in this library carries a 成功案例 line like "氯沙坦（Losartan）：
AT1 拮抗剂中用四氮唑替代羧酸后…". That sentence was written by a model. It
asserts two things at once:

  1. the drug exists and is used for that indication, and
  2. the drug actually contains the replacement group this row is about.

Claim 2 is machine-checkable, and checking it is the point of this module.
We pull each named drug's structure from ChEMBL and run an RDKit substructure
match of the row's replacement fragment against it. A card may only show a
drug structure once that match succeeds.

So the drug picture is not decoration. It is the evidence layer applied to the
narrative text: a card that shows you losartan with the tetrazole highlighted
has *proved* its own success case, and a case whose drug does not contain the
fragment gets flagged instead of rendered.

Structures are never hand-typed. Like references.py, this module stores only
identifiers (the drug name as the card writes it) and resolves everything else
from a public database, so a wrong structure is a resolution bug we can re-run,
not a typo nobody will ever catch.

Usage
-----
    python3 drug_structures.py            # resolve and write drug_structures.json
    python3 drug_structures.py --check    # fail if the cache drifts from ChEMBL
    python3 drug_structures.py --audit    # report fragment-match results per row
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CACHE = BASE_DIR / "drug_structures.json"
CHEMBL = "https://www.ebi.ac.uk/chembl/api/data/molecule.json"
UA = {"User-Agent": "bioisostere-hub/2.3 (+https://github.com/yangsong0626/bioisostere-hub)"}

# A drug mention is written as 中文名（English）, sometimes with a synonym after
# a comma: 伏立诺他（Vorinostat, SAHA）. Take the first English token.
MENTION_RE = re.compile(r"（\s*([A-Za-z][A-Za-z0-9\-]{3,28})\s*(?:[,，][^）]*)?）")

# Names ChEMBL files under a different preferred name. Keyed by what the cards
# write; the value is what ChEMBL calls it.
ALIASES = {
    "Salbutamol": "ALBUTEROL",      # INN vs USAN
    "Chidamide": "TUCIDINOSTAT",    # Chinese trade name vs INN
    "SAHA": "VORINOSTAT",           # lab name vs INN
}

# Words that match the mention pattern but are not drugs: authors, companies,
# reagents, concepts. Listed so a failed lookup stays meaningful -- anything
# here is expected to be absent from ChEMBL, anything else is worth a look.
NOT_DRUGS = {
    "Ames", "Ar-SiMe3", "Chromane", "Cuneane", "HFIP", "IMHB", "NDMA",
    "Meanwell", "Mykhailiuk", "Pfizer", "Protodesilylation", "Rotamers",
    "Sieburth", "Tsanaktsidis", "cis-enedial", "trans", "Aniline", "Grimm",
    # Academic silicon-switch compounds; real, but not in ChEMBL under these
    # names. Rather than hand-type a structure we show no picture for them.
    "Sila-haloperidol", "Disila-bexarotene",
    # Tool compound, not a drug.
    "T0901317",
}


def mentions_in(text: str) -> list[str]:
    """Drug names a case sentence mentions, in order, without duplicates."""
    seen, out = set(), []
    for name in MENTION_RE.findall(text or ""):
        name = name.strip()
        if name in NOT_DRUGS or name in seen:
            continue
        seen.add(name)
        out.append(name)
    return out


def _get(url: str, tries: int = 3):
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as fh:
                return json.load(fh)
        except Exception:
            if attempt == tries - 1:
                raise
            time.sleep(3 * (attempt + 1))


def resolve(names: list[str]) -> dict:
    """name as written -> {chembl_id, pref_name, smiles, max_phase}."""
    want = {ALIASES.get(n, n).upper(): n for n in names}
    found: dict[str, dict] = {}
    keys = sorted(want)
    for i in range(0, len(keys), 12):
        chunk = keys[i:i + 12]
        q = urllib.parse.urlencode({
            "pref_name__in": ",".join(chunk),
            "limit": 60,
            "only": "molecule_chembl_id,pref_name,max_phase,molecule_structures",
        })
        for mol in _get(f"{CHEMBL}?{q}").get("molecules", []):
            pref = (mol.get("pref_name") or "").upper()
            smiles = (mol.get("molecule_structures") or {}).get("canonical_smiles")
            if not smiles or pref not in want:
                continue
            prev = found.get(want[pref])
            # Prefer the free base over a salt form: a salt's '.' component
            # changes nothing about the fragment but clutters the picture.
            if prev and "." not in prev["smiles"] and "." in smiles:
                continue
            found[want[pref]] = {
                "chembl_id": mol["molecule_chembl_id"],
                "pref_name": mol.get("pref_name"),
                "max_phase": mol.get("max_phase"),
                "smiles": smiles,
            }
        time.sleep(0.4)

    # Anything the preferred-name query missed may still be filed as a synonym.
    for name in names:
        if name in found:
            continue
        q = urllib.parse.urlencode({
            "molecule_synonyms__molecule_synonym__iexact": ALIASES.get(name, name),
            "limit": 3,
            "only": "molecule_chembl_id,pref_name,max_phase,molecule_structures",
        })
        try:
            mols = _get(f"{CHEMBL}?{q}", tries=2).get("molecules", [])
        except Exception:
            continue
        for mol in mols:
            smiles = (mol.get("molecule_structures") or {}).get("canonical_smiles")
            if smiles:
                found[name] = {
                    "chembl_id": mol["molecule_chembl_id"],
                    "pref_name": mol.get("pref_name"),
                    "max_phase": mol.get("max_phase"),
                    "smiles": smiles,
                }
                break
        time.sleep(0.4)
    return found


def fragment_query(smiles: str):
    """A replacement fragment, as a substructure query.

    The fragment carries attachment points written as `*`, `[1*]` or `[2*]`.
    makeDummiesQueries turns those into "any atom", which is what an attachment
    point means -- without it the query would demand a literal dummy atom and
    never match a real drug.

    The isotope has to come off first. makeDummiesQueries converts only dummy
    atoms that carry NO isotope label, so `[1*]` and `[2*]` survive as literal
    isotope-1/2 dummies and match nothing -- silently, as a zero-hit result
    that looks exactly like an absent fragment. That made the first audit
    report ritonavir as not containing a thiazole and dapsone as not
    containing a sulfone. Same trap as the capping bug in cap_fragment():
    a bracketed dummy does not behave like a plain `*`.
    """
    from rdkit import Chem

    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    mol = Chem.RWMol(mol)
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 0:
            atom.SetIsotope(0)
    params = Chem.AdjustQueryParameters.NoAdjustments()
    params.makeDummiesQueries = True
    params.adjustDegree = False
    return Chem.AdjustQueryProperties(mol, params)


def neutralize_dative(mol):
    """Rewrite charge-separated X(+)-O(-) as a neutral X=O double bond.

    ChEMBL draws esomeprazole's sulfoxide as [S+][O-] while this library's
    fragment writes S(=O). Both are the same group; only the convention
    differs, and a plain substructure match says "absent". Converting one way
    before matching removes the convention from the comparison.

    Skips an atom carrying two such oxygens (nitro and friends): both forms of
    those already contain one double bond, and neutralizing both would make the
    valence impossible.
    """
    from rdkit import Chem

    rw = Chem.RWMol(mol)
    targets = []
    for atom in rw.GetAtoms():
        if atom.GetFormalCharge() != 1:
            continue
        anionic = [n for n in atom.GetNeighbors()
                   if n.GetSymbol() == "O" and n.GetFormalCharge() == -1
                   and rw.GetBondBetweenAtoms(atom.GetIdx(), n.GetIdx()).GetBondType()
                   == Chem.BondType.SINGLE]
        if len(anionic) == 1:
            targets.append((atom.GetIdx(), anionic[0].GetIdx()))
    if not targets:
        return mol
    for a_idx, o_idx in targets:
        rw.GetBondBetweenAtoms(a_idx, o_idx).SetBondType(Chem.BondType.DOUBLE)
        rw.GetAtomWithIdx(a_idx).SetFormalCharge(0)
        rw.GetAtomWithIdx(o_idx).SetFormalCharge(0)
    out = rw.GetMol()
    try:
        Chem.SanitizeMol(out)
    except Exception:
        return mol
    return out


def match_fragment(drug_smiles: str, replacement_smiles: str):
    """Atom indices of the fragment inside the drug, or None if absent.

    Tries three readings, in order, stopping at the first hit:

      1. both as drawn;
      2. both with charge-separated X(+)-O(-) neutralized -- a drawing
         convention, not a difference in chemistry;
      3. both as their canonical tautomer -- cimetidine's cyanoguanidine is
         filed with the double bond on the other nitrogen than this library
         draws it, and that is the same group too.

    Atom indices always refer to the drug as drawn, since that is what gets
    rendered. Step 3 maps back through the canonicalized copy, and when that
    mapping is not available the match is reported without highlight indices
    rather than with wrong ones.
    """
    from rdkit import Chem
    from rdkit.Chem.MolStandardize import rdMolStandardize

    drug = Chem.MolFromSmiles(drug_smiles)
    query = fragment_query(replacement_smiles)
    if drug is None or query is None:
        return None

    hits = drug.GetSubstructMatches(query, uniquify=True)
    if hits:
        return list(hits[0])

    neutral_drug = neutralize_dative(drug)
    neutral_query = fragment_query(
        Chem.MolToSmiles(neutralize_dative(Chem.MolFromSmiles(replacement_smiles))))
    if neutral_query is not None:
        hits = neutral_drug.GetSubstructMatches(neutral_query, uniquify=True)
        if hits:
            # neutralize_dative preserves atom order, so indices still line up.
            return list(hits[0])

    enumerator = rdMolStandardize.TautomerEnumerator()
    try:
        taut_drug = enumerator.Canonicalize(neutral_drug)
        taut_frag = enumerator.Canonicalize(
            Chem.MolFromSmiles(Chem.MolToSmiles(
                neutralize_dative(Chem.MolFromSmiles(replacement_smiles)))))
    except Exception:
        return None
    taut_query = fragment_query(Chem.MolToSmiles(taut_frag))
    if taut_query is None:
        return None
    hits = taut_drug.GetSubstructMatches(taut_query, uniquify=True)
    if not hits:
        return None
    # Tautomer canonicalization moves bonds and hydrogens, so an index from the
    # canonical copy may not name the same atom in the drug as drawn. Report the
    # match with no highlight rather than highlighting the wrong atoms.
    return []


def classify(drug_smiles: str, entry: dict):
    """How a named drug relates to this row: ("carrier"|"parent"|None, atoms).

    carrier - the drug contains this row's replacement group. The success case
              is self-proving: here is the molecule, here is the group in it.
    parent  - the drug contains the ORIGINAL group instead. That is not an
              error. The "escape from flatland" rows exist because somebody
              took a marketed drug and swapped its benzene for a cage, so the
              marketed drug is expected to carry the benzene. Worth drawing,
              with the group that got replaced highlighted.
    None    - neither group is in it. Then the sentence is asserting a link the
              structures do not support, and no picture is shown.
    """
    hit = match_fragment(drug_smiles, entry["replacement_smiles"])
    if hit is not None:
        return "carrier", hit
    hit = match_fragment(drug_smiles, entry["original_smiles"])
    if hit is not None:
        return "parent", hit
    return None, []


def load_cache() -> dict:
    if not CACHE.exists():
        return {}
    return json.loads(CACHE.read_text(encoding="utf-8"))


def case_texts():
    """(entry, field, text) for every case sentence in the shipped library.

    Success/failure cases live in kb_cases.py and are merged into entries by
    build_hub.enrich_kb(); the raw KB rows carry only `drug_case`. Read all
    three so a drug named in any of them gets checked.
    """
    from build_hub import ALL_KB
    from kb_cases import CASES_BY_ID

    for entry in ALL_KB:
        cases = CASES_BY_ID.get(entry["id"], ("", ""))
        for field, text in (("success_case", cases[0]),
                            ("failure_case", cases[1]),
                            ("drug_case", entry.get("drug_case") or "")):
            if text:
                yield entry, field, text


def collect_names() -> list[str]:
    """Every drug named in any case sentence across the whole KB."""
    names = set()
    for _entry, _field, text in case_texts():
        names.update(mentions_in(text))
    return sorted(names)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="fail if the cache is stale")
    ap.add_argument("--audit", action="store_true", help="report fragment matches per row")
    args = ap.parse_args()

    if args.audit:
        return audit()

    names = collect_names()
    print(f"{len(names)} drug names mentioned across the library")
    resolved = resolve(names)

    missing = [n for n in names if n not in resolved]
    for name in sorted(resolved):
        rec = resolved[name]
        print(f"  ✓ {name:<22} {rec['chembl_id']:<16} {rec['pref_name']}")
    for name in missing:
        print(f"  ✗ {name:<22} not in ChEMBL -- no structure will be shown")

    if args.check:
        if load_cache() != resolved:
            print("\n✗ drug_structures.json is stale; re-run without --check")
            return 1
        print("\n✓ cache matches ChEMBL")
        return 0

    CACHE.write_text(json.dumps(resolved, indent=1, ensure_ascii=False, sort_keys=True),
                     encoding="utf-8")
    print(f"\n✓ wrote {CACHE.name} ({len(resolved)} structures)")
    return 0


def audit() -> int:
    """Check every case sentence's drug against the row's replacement group."""
    cache = load_cache()
    if not cache:
        print("No cache; run `python3 drug_structures.py` first.")
        return 1

    carrier, parent, bad, skipped, seen = [], [], [], [], set()
    for entry, _field, text in case_texts():
        for name in mentions_in(text):
            if (entry["id"], name) in seen:
                continue
            seen.add((entry["id"], name))
            rec = cache.get(name)
            if not rec:
                skipped.append((entry["id"], name))
                continue
            role, _atoms = classify(rec["smiles"], entry)
            row = (entry["id"], name, entry["original_name"], entry["replacement_name"])
            {"carrier": carrier, "parent": parent, None: bad}[role].append(row)

    print(f"✓ 含本行等排体        {len(carrier)}")
    print(f"◐ 母体药物（含原基团） {len(parent)}")
    for rid, name, orig, _repl in parent:
        print(f"    {rid:<10} {name:<16} 含「{orig[:26]}」")
    print(f"✗ 两个基团都不含       {len(bad)}  ← 案例声称的关联，结构不支持")
    for rid, name, orig, repl in bad:
        print(f"    {rid:<10} {name:<16} 既无「{orig[:16]}」也无「{repl[:24]}」")
    if skipped:
        print(f"– 无结构 {len(skipped)}: " + ", ".join(f"{a}/{b}" for a, b in skipped))
    return 0


if __name__ == "__main__":
    sys.exit(main())
