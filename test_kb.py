#!/usr/bin/env python3
"""Regression tests for the KB's computed layer. Run: python3 test_kb.py

These exist because a capping bug silently poisoned 57 ΔcLogP values, 52 ΔFsp³
values and 52 exit-vector distances for months: `cap_fragment` promised to cap
attachment points with methyl, but bracketed dummies ([1*], [2*]) parse with
noImplicit=True, so they became bare `[C]` radicals. Single-attachment rows
using plain `*` were fine, which is exactly why nobody noticed.
"""
import csv
import re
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


def test_no_shadowed_registry_keys():
    """A repeated key in a dict literal is silently shadowed by the later one.

    references.py is hand-maintained and grew in passes, so an upgrade pass can
    re-add a key that is already there. Python accepts it: the dict just takes
    the last value, and nothing in the runtime data looks wrong. The earlier
    block stays in the file as dead text that reads like live policy.

    This actually happened: the 2026 upgrade pass left 11 shadowed EVIDENCE
    entries plus one for FLAT-12 -- the shipped tiers were the intended ones,
    but the file claimed two different things about the same row. ast is the
    only way to see it, because by the time the module is imported the
    duplicate is already gone.
    """
    import ast
    import collections
    src = (Path(__file__).resolve().parent / "references.py").read_text("utf-8")
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if not isinstance(node, ast.Assign):
            continue
        name = getattr(node.targets[0], "id", "")
        if name not in ("CITATIONS", "EVIDENCE", "QUARANTINED", "TIERS",
                        "DEFAULT_BY_PREFIX"):
            continue
        if not isinstance(node.value, ast.Dict):
            continue
        keys = [k.value for k in node.value.keys if isinstance(k, ast.Constant)]
        dupes = sorted(k for k, n in collections.Counter(keys).items() if n > 1)
        check(not dupes, f"{name} has shadowed key(s): {dupes}")


def test_liability_grades_are_derived_not_typed():
    """Regenerate the liability index and demand the shipped page matches it.

    Every (row, liability) grade in index.html has to fall out of liabilities.py
    run against the shipped rows. If someone hand-edits a grade into the page,
    or edits a row's pros/cons so its evidence changes, the two drift apart and
    this fails. The grade is the whole value of the index -- "measured" next to
    a row is a claim about a paper -- so it is not allowed to be typed.
    """
    import json

    from liabilities import build_index

    html = (BASE_DIR / "index.html").read_text(encoding="utf-8")
    shipped = json.loads(re.search(r"const HUB_DATA = (\{.*?\});\n", html, re.S).group(1))
    rebuilt = build_index(shipped["kb"])

    for liability in shipped["liabilities"]:
        fresh = {rid: edge["grade"] for rid, edge in rebuilt[liability["id"]]}
        for row in liability["rows"]:
            check(
                row["id"] in fresh,
                f"{liability['id']}: {row['id']} is on the page but not derivable",
            )
            check(
                fresh.get(row["id"]) == row["grade"],
                f"{liability['id']}/{row['id']}: page says {row['grade']}, "
                f"the data says {fresh.get(row['id'])}",
            )
        check(
            len(liability["rows"]) == len(fresh),
            f"{liability['id']}: page has {len(liability['rows'])} rows, "
            f"derivation gives {len(fresh)}",
        )


def test_measured_exclusions_still_fire():
    """Each hand exclusion must still be excluding something.

    MEASURED_EXCLUDE holds the false positives that survived the strict
    patterns, each with the reason. An entry whose row text has since changed
    stops matching, and then it is dead text that reads like live policy -- the
    same failure as a shadowed registry key, which this repo has already been
    bitten by once. So: every exclusion must name a real row, and that row must
    still match the pattern it is being excluded from.
    """
    import json

    from liabilities import MEASURED_EXCLUDE, MEASURED_RE, _row_text

    # The shipped rows, not ALL_KB: the index grades enriched rows, which carry
    # evidence_note, and the raw authored rows do not. Reading the raw ones here
    # made this test report FLAT-11's exclusion as dead when it fires every
    # build -- the Caco-2 text it excludes lives in that note.
    html = (BASE_DIR / "index.html").read_text(encoding="utf-8")
    shipped = json.loads(re.search(r"const HUB_DATA = (\{.*?\});\n", html, re.S).group(1))
    rows = {item["id"]: item for item in shipped["kb"]}
    for (row_id, liability_id), reason in MEASURED_EXCLUDE.items():
        check(row_id in rows, f"MEASURED_EXCLUDE names unknown row {row_id}")
        check(bool(reason.strip()), f"{row_id}/{liability_id}: exclusion has no reason")
        if row_id not in rows:
            continue
        pattern = MEASURED_RE.get(liability_id)
        check(pattern is not None,
              f"MEASURED_EXCLUDE names unknown liability {liability_id}")
        if pattern:
            check(
                re.search(pattern, _row_text(rows[row_id])) is not None,
                f"{row_id}/{liability_id}: exclusion no longer matches anything — "
                f"the row text changed, so this entry is dead. Reason was: {reason}",
            )


def test_liability_caveats_are_fully_formatted():
    """No {placeholder} may reach the page."""
    import json

    html = (BASE_DIR / "index.html").read_text(encoding="utf-8")
    shipped = json.loads(re.search(r"const HUB_DATA = (\{.*?\});\n", html, re.S).group(1))
    for liability in shipped["liabilities"]:
        check(
            "{" not in liability["caveat"],
            f"{liability['id']}: caveat still holds an unfilled placeholder",
        )


def test_no_duplicate_pairs_including_quarantine():
    """No two authored rows may share an (original, replacement) pair.

    The check has to span the QUARANTINED rows too, and that is the whole
    point of it. A dedup pass that compares new candidates against
    bioisostere_kb.csv is comparing against the SHIPPED rows -- and the
    shipped set excludes everything quarantined. So a group that was
    quarantined for lack of evidence can be re-added later as a brand new row
    the moment a paper turns up, instead of being restored, and the library
    ends up asserting the same replacement twice under two ids with two
    different evidence notes.

    This happened in the 2026 pass: FLAT-26 (1,2-BCP) was added as new while
    the identical pair sat in quarantine as FLAT-16. FLAT-16 was restored and
    FLAT-26 dropped. quarantine.md already documents restoring as the right
    move; nothing enforced it.

    FLAT-21 supersedes NOVEL-02 deliberately and declares it, so a row with a
    "supersedes" key is allowed to collide with exactly the row it names.
    """
    import collections
    from build_hub import QUARANTINED_ENTRIES

    def canon(smiles):
        mol = Chem.MolFromSmiles(smiles)
        return Chem.MolToSmiles(mol) if mol else None

    pairs = collections.defaultdict(list)
    for item in list(ALL_KB) + list(QUARANTINED_ENTRIES):
        key = (canon(item["original_smiles"]), canon(item["replacement_smiles"]))
        check(None not in key, f"{item['id']}: unparsable SMILES in pair")
        pairs[key].append(item)

    for key, group in pairs.items():
        if len(group) < 2:
            continue
        ids = sorted(e["id"] for e in group)
        declared = {e["id"] for e in group if e.get("supersedes") in ids}
        superseded = {e.get("supersedes") for e in group if e.get("supersedes")}
        check(
            set(ids) <= declared | superseded,
            f"rows share an (original, replacement) pair without declaring it: {ids}",
        )


def test_every_row_has_evidence():
    from references import TIERS, evidence_for
    for item in ALL_KB:
        src = "AI原创概念" if item.get("is_denovo") else (
            "前沿文献挖掘" if item.get("is_frontier") else "经典药化")
        ev = evidence_for(item["id"], src)
        check(ev["tier"] in TIERS, f"{item['id']}: bad tier {ev['tier']!r}")
        check(ev["tier"] != "A" or ev["citation_keys"],
              f"{item['id']}: tier A with no citation")


def test_fragment_matcher_sees_bracketed_dummies():
    """A fragment written [1*]...[2*] must match as well as one written *.

    RDKit's makeDummiesQueries converts only dummy atoms with NO isotope
    label, so `[1*]` and `[2*]` survive as literal isotope-labelled dummies
    and match nothing -- silently, as a zero-hit result indistinguishable
    from a genuinely absent group. That made the first audit report ritonavir
    as not containing a thiazole and dapsone as not containing a sulfone.
    These are the cases that caught it.
    """
    from drug_structures import match_fragment

    present = [
        ("ritonavir", "CC(C)c1nc(CN(C)C(=O)N[C@@H](CC(C)C)C(=O)N[C@@H](Cc2ccccc2)"
                      "C[C@H](O)[C@H](Cc2ccccc2)NC(=O)OCc2cncs2)cs1",
         "[1*]c1csc([2*])n1", "thiazole"),
        ("dapsone", "Nc1ccc(S(=O)(=O)c2ccc(N)cc2)cc1", "[1*]S(=O)(=O)[2*]", "sulfone"),
        ("losartan", "CCCCc1nc(Cl)c(CO)n1Cc1ccc(-c2ccccc2-c2nnn[nH]2)cc1",
         "*c1nnn[nH]1", "tetrazole"),
        # Charge-separated sulfoxide: ChEMBL writes [S+][O-], we write S(=O).
        ("esomeprazole", "COc1ccc2[nH]c([S@@+]([O-])Cc3ncc(C)c(OC)c3C)nc2c1",
         "[1*]S(=O)[2*]", "sulfoxide"),
        # Cyanoguanidine, drawn with the double bond on the other nitrogen.
        ("cimetidine", "CN/C(=N\\CCSCc1nc[nH]c1C)NC#N", "[1*]NC(=NC#N)N[2*]", "cyanoguanidine"),
    ]
    for name, smiles, frag, label in present:
        check(match_fragment(smiles, frag) is not None,
              f"{label} should be found in {name}")

    # Negative controls: a matcher that says yes to everything proves nothing.
    absent = [
        ("celecoxib", "Cc1ccc(-c2cc(C(F)(F)F)nn2-c2ccc(S(N)(=O)=O)cc2)cc1",
         "*c1nnn[nH]1", "tetrazole"),
        ("aspirin", "CC(=O)Oc1ccccc1C(=O)O", "[1*]C12CC([2*])(C1)C2", "BCP"),
    ]
    for name, smiles, frag, label in absent:
        check(match_fragment(smiles, frag) is None,
              f"{label} must NOT be found in {name}")


def test_case_structures_are_real_matches():
    """Every drug drawn on a card must actually contain the group it claims.

    Reads the generated index.html rather than ALL_KB: case_structures is added
    by enrich_kb(), so the raw rows do not carry it and checking them would
    silently pass without testing anything.
    """
    import json
    import re
    from pathlib import Path

    from drug_structures import classify

    here = Path(__file__).resolve().parent
    page, cache_path = here / "index.html", here / "drug_structures.json"
    if not page.exists() or not cache_path.exists():
        check(False, "index.html / drug_structures.json missing; run the build first")
        return
    cache = json.loads(cache_path.read_text(encoding="utf-8"))
    match = re.search(r"const HUB_DATA = (\{.*?\});\n", page.read_text(encoding="utf-8"), re.S)
    check(match is not None, "could not find HUB_DATA in index.html")
    if match is None:
        return
    shipped = json.loads(match.group(1))["kb"]
    by_id = {item["id"]: item for item in ALL_KB}

    drawn = 0
    for row in shipped:
        for drug in row.get("case_structures") or []:
            drawn += 1
            rec = cache.get(drug["name"])
            check(rec is not None, f"{row['id']}: {drug['name']} not in cache")
            if rec is None:
                continue
            role, _atoms = classify(rec["smiles"], by_id[row["id"]])
            check(role == drug["role"],
                  f"{row['id']}/{drug['name']}: shipped as {drug['role']!r} "
                  f"but recomputes as {role!r}")
    check(drawn > 0, "no drug structures shipped at all -- did the build run?")


def test_every_transformation_round_trips():
    """Each row must work as an actual transformation, not just as two drawings.

    suggest.py compiles every row into a mapped reaction SMARTS and runs it on
    the user's molecule. A row whose SMARTS is malformed, or whose attachment
    points do not line up between the two sides, would silently produce nothing
    -- the row would just never be suggested, and nobody would notice.

    So: build the smallest molecule containing the original group (attachment
    points capped with methyl), run the transformation, and require that the
    product actually contains the replacement group.
    """
    import re

    from rdkit import Chem

    from drug_structures import fragment_query
    from suggest import reaction_for

    for item in ALL_KB:
        probe_smiles = re.sub(r"\[\d+\*\]", "C", item["original_smiles"]).replace("*", "C")
        probe = Chem.MolFromSmiles(probe_smiles)
        check(probe is not None, f"{item['id']}: probe {probe_smiles!r} does not parse")
        if probe is None:
            continue

        rxn = reaction_for(item)
        check(rxn is not None, f"{item['id']}: could not build a reaction")
        if rxn is None:
            continue

        products = []
        for group in rxn.RunReactants((probe,)):
            for product in group:
                try:
                    Chem.SanitizeMol(product)
                except Exception:
                    continue
                products.append(product)
        check(bool(products), f"{item['id']}: transformation produced nothing on {probe_smiles}")
        if not products:
            continue

        query = fragment_query(item["replacement_smiles"])
        check(query is not None, f"{item['id']}: replacement does not compile to a query")
        if query is None:
            continue
        check(any(p.HasSubstructMatch(query) for p in products),
              f"{item['id']}: product lacks the replacement group it installs")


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
