#!/usr/bin/env python3
"""
Resolve and verify every DOI in references.CITATIONS against Crossref.

    python3 verify_refs.py            # resolve + verify, write references_resolved.json
    python3 verify_refs.py --check    # verify only; fail if the cache is stale/missing
    python3 verify_refs.py --offline  # no network; just validate the cache's shape

Exit code is non-zero if any DOI fails to resolve, so this can gate CI.

This is the file that keeps the bibliography honest: `references.py` stores only
DOIs, and the authors / journal / year / volume / pages the UI shows come from
here. Nobody hand-types a volume number, so nobody can mistype one.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from references import CITATIONS

BASE_DIR = Path(__file__).resolve().parent
CACHE = BASE_DIR / "references_resolved.json"
API = "https://api.crossref.org/works/"
UA = "bioisostere-hub-refcheck/1.0 (https://github.com/yangsong0626/bioisostere-hub)"

# Short journal names for display; anything unlisted falls back to Crossref's
# container-title verbatim.
ABBREV = {
    "Journal of Medicinal Chemistry": "J. Med. Chem.",
    "Journal of the American Chemical Society": "J. Am. Chem. Soc.",
    "Journal of Agricultural and Food Chemistry": "J. Agric. Food Chem.",
    "Angewandte Chemie International Edition": "Angew. Chem. Int. Ed.",
    "Nature Communications": "Nat. Commun.",
    "Chemical Science": "Chem. Sci.",
    "Chemical Reviews": "Chem. Rev.",
    "Chemistry – A European Journal": "Chem. Eur. J.",
    "Chemistry - A European Journal": "Chem. Eur. J.",
    "Bioorganic & Medicinal Chemistry Letters": "Bioorg. Med. Chem. Lett.",
    "Bioorganic & Medicinal Chemistry": "Bioorg. Med. Chem.",
    "European Journal of Medicinal Chemistry": "Eur. J. Med. Chem.",
    "Journal of Biological Chemistry": "J. Biol. Chem.",
    "Inorganic Chemistry": "Inorg. Chem.",
    "Worldwide Protein Data Bank": "PDB",
}


def fetch(doi: str, retries: int = 3) -> dict:
    req = urllib.request.Request(API + doi, headers={"User-Agent": UA})
    last = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=30) as fh:
                return json.load(fh)["message"]
        except urllib.error.HTTPError as exc:
            if exc.code == 404:
                raise LookupError(f"DOI does not resolve: {doi}") from exc
            last = exc
        except Exception as exc:  # network flake
            last = exc
        time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Crossref unreachable for {doi}: {last}")


def _strip_tags(text: str) -> str:
    """Crossref titles carry <i>/<sub> markup; the UI renders them as plain text."""
    return re.sub(r"<[^>]+>", "", text)


def normalise(doi: str, msg: dict) -> dict:
    authors = msg.get("author") or []
    first = authors[0].get("family", "?") if authors else "?"
    if len(authors) > 1:
        author_str = f"{first} et al."
    else:
        author_str = first
    journal_full = html.unescape((msg.get("container-title") or ["?"])[0])
    year = (msg.get("issued", {}).get("date-parts") or [[None]])[0][0]
    locator = msg.get("page") or msg.get("article-number") or ""
    title = " ".join(html.unescape(_strip_tags((msg.get("title") or ["?"])[0])).split())
    return {
        "doi": doi,
        "authors": author_str,
        "author_count": len(authors),
        "journal": ABBREV.get(journal_full, journal_full),
        "journal_full": journal_full,
        "year": year,
        "volume": msg.get("volume", ""),
        "pages": locator,
        "title": title,
        "url": f"https://doi.org/{doi}",
        "citation": _format(author_str, ABBREV.get(journal_full, journal_full),
                            year, msg.get("volume", ""), locator),
    }


def _format(authors: str, journal: str, year, volume: str, pages: str) -> str:
    bits = [authors, journal]
    if year:
        bits.append(str(year))
    tail = ", ".join(x for x in (volume, pages) if x)
    out = ", ".join(bits)
    return f"{out}, {tail}" if tail else out


def resolve_all(verbose: bool = True) -> dict:
    resolved, failures = {}, []
    for key, meta in CITATIONS.items():
        doi = meta["doi"]
        try:
            entry = normalise(doi, fetch(doi))
        except Exception as exc:
            failures.append((key, doi, str(exc)))
            if verbose:
                print(f"  ✗ {key:<18} {doi}  {exc}")
            continue
        entry["kind"] = meta.get("kind", "")
        entry["note"] = meta.get("note", "")
        resolved[key] = entry
        if verbose:
            print(f"  ✓ {key:<18} {entry['citation']}")
        time.sleep(0.3)  # be polite to the public API
    if failures:
        print(f"\n{len(failures)} citation(s) failed to resolve:", file=sys.stderr)
        for key, doi, err in failures:
            print(f"  {key} ({doi}): {err}", file=sys.stderr)
    return resolved


def check_coverage() -> list[str]:
    """Every citation key referenced by a KB row must exist in CITATIONS."""
    from references import DEFAULT_BY_PREFIX, EVIDENCE

    problems = []
    used = set()
    for entry_id, (tier, keys, _note) in EVIDENCE.items():
        for k in keys:
            used.add(k)
            if k not in CITATIONS:
                problems.append(f"EVIDENCE[{entry_id}] cites unknown key {k!r}")
        if tier not in {"A", "B", "C", "D"}:
            problems.append(f"EVIDENCE[{entry_id}] has bad tier {tier!r}")
        if tier == "A" and not keys:
            problems.append(f"EVIDENCE[{entry_id}] is tier A but cites nothing")
    for prefix, (tier, keys) in DEFAULT_BY_PREFIX.items():
        for k in keys:
            used.add(k)
            if k not in CITATIONS:
                problems.append(f"DEFAULT_BY_PREFIX[{prefix}] cites unknown key {k!r}")
        if tier == "A":
            problems.append(f"DEFAULT_BY_PREFIX[{prefix}] must not default to tier A")
    for key in CITATIONS:
        if key not in used:
            problems.append(f"CITATIONS[{key!r}] is never used by any row")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true",
                    help="verify the cache covers every citation; no rewrite")
    ap.add_argument("--offline", action="store_true",
                    help="skip Crossref entirely; validate cache shape only")
    args = ap.parse_args()

    problems = check_coverage()
    if problems:
        print("Evidence registry problems:", file=sys.stderr)
        for p in problems:
            print(f"  ✗ {p}", file=sys.stderr)
        return 1
    print(f"✓ evidence registry consistent ({len(CITATIONS)} citations)")

    if args.offline:
        if not CACHE.exists():
            print(f"✗ {CACHE.name} missing; run without --offline once", file=sys.stderr)
            return 1
        cached = json.loads(CACHE.read_text(encoding="utf-8"))
        missing = sorted(set(CITATIONS) - set(cached))
        if missing:
            print(f"✗ cache is missing {len(missing)} citation(s): {missing}", file=sys.stderr)
            return 1
        print(f"✓ cache covers all {len(cached)} citations (offline check)")
        return 0

    print(f"Resolving {len(CITATIONS)} DOIs against Crossref…")
    resolved = resolve_all()
    if len(resolved) != len(CITATIONS):
        return 1

    if args.check:
        if not CACHE.exists():
            print(f"✗ {CACHE.name} missing", file=sys.stderr)
            return 1
        cached = json.loads(CACHE.read_text(encoding="utf-8"))
        drift = [k for k in resolved
                 if cached.get(k, {}).get("citation") != resolved[k]["citation"]]
        if drift:
            print(f"✗ {len(drift)} citation(s) drifted from the cache: {drift}", file=sys.stderr)
            print("  run `python3 verify_refs.py` to refresh, then rebuild", file=sys.stderr)
            return 1
        print("✓ cache matches Crossref")
        return 0

    CACHE.write_text(json.dumps(resolved, ensure_ascii=False, indent=2) + "\n",
                     encoding="utf-8")
    print(f"✓ wrote {CACHE.name} ({len(resolved)} citations)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
