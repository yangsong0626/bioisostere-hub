#!/usr/bin/env python3
"""
Bioisostere Hub Local Server (Python stdlib + RDKit)
Usage:
    python3 server.py
Then open: http://127.0.0.1:8765

Features:
- Serves index.html directly
- POST /api/enumerate : Live RDKit bioisostere enumeration for any SMILES + PAINS/Brenk alerts + 2D SVGs
- POST /api/export_sdf: Generate downloadable .sdf with SD properties for Schrodinger / MOE / DataWarrior
- GET  /api/health    : Engine status check
"""

from __future__ import annotations

import csv
import io
import json
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from rdkit import Chem, __version__ as RDKIT_VERSION
from rdkit.Chem import AllChem, Crippen, Descriptors, FilterCatalog, QED, rdMolDescriptors
from rdkit.Chem.Draw import rdMolDraw2D

BASE_DIR = Path(__file__).resolve().parent

from build_hub import enrich_kb

# Build RDKit PAINS + Brenk Structural Alert FilterCatalog once at startup
_fc_params = FilterCatalog.FilterCatalogParams()
_fc_params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.PAINS)
_fc_params.AddCatalog(FilterCatalog.FilterCatalogParams.FilterCatalogs.BRENK)
ALERT_CATALOG = FilterCatalog.FilterCatalog(_fc_params)


def check_alerts(mol) -> list:
    if mol is None:
        return []
    matches = ALERT_CATALOG.GetMatches(mol)
    seen = []
    for m in matches:
        desc = m.GetDescription()
        if desc not in seen:
            seen.append(desc)
    return seen


def mol_to_svg(mol, width: int = 230, height: int = 138) -> str:
    m = Chem.Mol(mol)
    rdMolDraw2D.PrepareMolForDrawing(m)
    drawer = rdMolDraw2D.MolDraw2DSVG(width, height)
    opts = drawer.drawOptions()
    opts.clearBackground = False
    opts.bondLineWidth = 1.6
    opts.padding = 0.14
    opts.addStereoAnnotation = True
    drawer.DrawMolecule(m)
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText()
    if svg.startswith("<?xml"):
        svg = svg.split("?>", 1)[1].strip()
    return svg


def calc_props(mol) -> dict:
    return {
        "MW": round(Descriptors.MolWt(mol), 2),
        "cLogP": round(Crippen.MolLogP(mol), 2),
        "TPSA": round(rdMolDescriptors.CalcTPSA(mol), 2),
        "HBD": int(rdMolDescriptors.CalcNumHBD(mol)),
        "HBA": int(rdMolDescriptors.CalcNumHBA(mol)),
        "RotB": int(rdMolDescriptors.CalcNumRotatableBonds(mol)),
        "Fsp3": round(rdMolDescriptors.CalcFractionCSP3(mol), 3),
        "QED": round(QED.qed(mol), 3),
    }


def run_live_enumeration(smiles: str, categories: list | None = None) -> dict:
    smiles = (smiles or "").strip()
    if not smiles:
        raise ValueError("请输入有效的 SMILES 字符串")
    parent_mol = Chem.MolFromSmiles(smiles)
    if parent_mol is None:
        raise ValueError(f"无法解析 SMILES: {smiles}")

    canonical_parent = Chem.MolToSmiles(parent_mol)
    parent_props = calc_props(parent_mol)
    parent_alerts = check_alerts(parent_mol)
    parent_svg = mol_to_svg(parent_mol, 250, 150)

    # Enumerate in-process with the library's own transformation engine.
    #
    # This used to shell out to scripts/bioisosteres.py, which imports a
    # module (_chem_io) that is not in the repository -- so this endpoint,
    # the only "paste your molecule" path the project had, failed on every
    # clone. Worse, the subprocess reported the failure as "RDKit is
    # required. Install with: pip install rdkit", which sent anyone who hit
    # it off to reinstall a package that was already there.
    #
    # suggest.py drives the same 174 rows and is covered by
    # test_every_transformation_round_trips, so there is no second
    # enumeration path to keep in step with this one.
    from suggest import apply_all

    _canonical, _parent_props, hits = apply_all(canonical_parent, enrich_kb())
    if categories:
        wanted = set(categories)
        hits = [h for h in hits if h["entry"]["category"] in wanted]

    analogs = []
    for idx, hit in enumerate(hits, start=1):
        m = Chem.MolFromSmiles(hit["smiles"])
        if m is None:
            continue
        entry = hit["entry"]
        props = calc_props(m)
        alerts = check_alerts(m)
        analogs.append({
            "id": f"LIVE-{idx:02d}",
            "bioisostere_id": entry["id"],
            "smiles": hit["smiles"],
            "category": entry["category"],
            "replacement": entry["replacement_name"],
            "source_fragment": entry["original_smiles"],
            "target_fragment": entry["replacement_smiles"],
            "rationale": entry.get("pros", ""),
            "evidence_tier": entry["evidence_tier"],
            "doi": entry.get("doi", ""),
            "reference": entry.get("reference", ""),
            "sa_difficulty": entry.get("sa_difficulty", ""),
            "MW": props["MW"],
            "cLogP": props["cLogP"],
            "TPSA": props["TPSA"],
            "HBD": props["HBD"],
            "HBA": props["HBA"],
            "RotB": props["RotB"],
            "Fsp3": props["Fsp3"],
            "QED": props["QED"],
            "delta_mw": round(props["MW"] - parent_props["MW"], 2),
            "delta_clogp": round(props["cLogP"] - parent_props["cLogP"], 2),
            "delta_tpsa": round(props["TPSA"] - parent_props["TPSA"], 2),
            "delta_fsp3": round(props["Fsp3"] - parent_props["Fsp3"], 3),
            "delta_qed": round(props["QED"] - parent_props["QED"], 3),
            "alerts": alerts,
            "svg": mol_to_svg(m, 225, 135),
        })

    return {
        "parent_smiles": canonical_parent,
        "parent_props": parent_props,
        "parent_alerts": parent_alerts,
        "parent_svg": parent_svg,
        "analogs": analogs,
    }


def build_sdf_bytes(parent_smiles: str, analogs: list) -> bytes:
    buf = io.StringIO()
    writer = Chem.SDWriter(buf)

    if parent_smiles:
        pm = Chem.MolFromSmiles(parent_smiles)
        if pm is not None:
            AllChem.Compute2DCoords(pm)
            pm.SetProp("_Name", "PARENT_LEAD")
            pm.SetProp("Category", "parent")
            pm.SetProp("SMILES", Chem.MolToSmiles(pm))
            p = calc_props(pm)
            for k, v in p.items():
                pm.SetProp(k, str(v))
            pm.SetProp("PAINS_Brenk_Alerts", "; ".join(check_alerts(pm)) or "None")
            writer.write(pm)

    for a in analogs:
        m = Chem.MolFromSmiles(a.get("smiles", ""))
        if m is None:
            continue
        AllChem.Compute2DCoords(m)
        m.SetProp("_Name", str(a.get("id", "ANALOG")))
        m.SetProp("Category", str(a.get("category", "")))
        m.SetProp("Source_Fragment", str(a.get("source_fragment", "")))
        m.SetProp("Target_Fragment", str(a.get("target_fragment", "")))
        m.SetProp("SMILES", str(a.get("smiles", "")))
        for k in ("MW", "cLogP", "delta_clogp", "TPSA", "delta_tpsa", "HBD", "HBA", "Fsp3", "delta_fsp3", "QED"):
            if k in a:
                m.SetProp(k, str(a[k]))
        alerts = a.get("alerts")
        if alerts is None:
            alerts = check_alerts(m)
        m.SetProp("PAINS_Brenk_Alerts", "; ".join(alerts) if alerts else "None")
        m.SetProp("Rationale", str(a.get("rationale", "")))
        writer.write(m)

    writer.close()
    return buf.getvalue().encode("utf-8")


class HubHandler(BaseHTTPRequestHandler):
    def _send_json(self, payload: dict, status: int = 200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self.path == "/api/health":
            self._send_json({
                "ok": True,
                "rdkit": RDKIT_VERSION,
                "script_exists": BIOISOSTERE_SCRIPT.exists(),
            })
            return
        if self.path in ("/", "/index.html"):
            html_path = BASE_DIR / "index.html"
            if not html_path.exists():
                self._send_json({"error": "index.html not found"}, 404)
                return
            data = html_path.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        self._send_json({"error": "Not found"}, 404)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8"))
        except Exception as exc:
            self._send_json({"error": f"Invalid JSON: {exc}"}, 400)
            return

        if self.path == "/api/enumerate":
            try:
                res = run_live_enumeration(payload.get("smiles", ""), payload.get("categories"))
                self._send_json(res, 200)
            except Exception as exc:
                self._send_json({"error": str(exc)}, 400)
            return

        if self.path == "/api/export_sdf":
            try:
                sdf = build_sdf_bytes(payload.get("parent_smiles", ""), payload.get("analogs", []))
                self.send_response(200)
                self.send_header("Content-Type", "chemical/x-mdl-sdfile; charset=utf-8")
                self.send_header("Content-Disposition", 'attachment; filename="bioisosteres_enumerated.sdf"')
                self.send_header("Content-Length", str(len(sdf)))
                self.send_header("Access-Control-Allow-Origin", "*")
                self.end_headers()
                self.wfile.write(sdf)
            except Exception as exc:
                self._send_json({"error": str(exc)}, 400)
            return

        self._send_json({"error": "Not found"}, 404)

    def log_message(self, format, *args):
        # Quiet clean access logging
        sys.stderr.write(f"[BioisostereHub] {self.address_string()} - {format % args}\n")


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    server = ThreadingHTTPServer(("127.0.0.1", port), HubHandler)
    print(f"🧪 Bioisostere Hub Local RDKit Server running at http://127.0.0.1:{port}")
    print(f"   RDKit {RDKIT_VERSION} | PAINS + Brenk FilterCatalog active | Ctrl+C to stop")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")


if __name__ == "__main__":
    main()
