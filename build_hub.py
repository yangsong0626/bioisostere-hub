#!/usr/bin/env python3
"""
Build the Comprehensive MedChem Bioisostere Hub (110+ curated bioisosteres):
1. Curated Bioisostere Knowledge Base (RDKit-verified deltas + 2D SVGs)
   -> bioisostere_kb.csv, bioisostere_kb.xlsx (3 sheets), bioisostere_kb.md
2. Enriched Lead Compound Enumeration Demos (Ibuprofen + Aryl-Amide Lead)
   -> lead_enumeration_summary.csv, lead_enumeration_summary.md
3. Data bundle (hub_data.json) for the offline interactive web app (index.html)
"""

from __future__ import annotations

import csv
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path
from rdkit import Chem
from rdkit.Chem import Descriptors, Crippen, rdMolDescriptors, QED
from rdkit.Chem.Draw import rdMolDraw2D
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

from kb_catalog import CURATED_KB
from kb_literature_mined import LITERATURE_MINED_KB
from kb_denovo import DENOVO_KB
from kb_curated_2026 import CURATED_2026_KB
from kb_frontier_2026 import FRONTIER_2026_KB
from kb_cases import CASES_BY_ID
from geom3d import build_3d_data
from liabilities import LIABILITIES, build_index
from references import NARRATIVE_DISCLAIMER, QUARANTINED, TIERS, evidence_for

_ALL_AUTHORED = (CURATED_KB + LITERATURE_MINED_KB + CURATED_2026_KB
                 + FRONTIER_2026_KB + DENOVO_KB)

# Rows whose claimed bioisosterism has no findable primary literature are kept
# on disk but excluded from the library the app and the exports present.
ALL_KB = [e for e in _ALL_AUTHORED if e["id"] not in QUARANTINED]
QUARANTINED_ENTRIES = [e for e in _ALL_AUTHORED if e["id"] in QUARANTINED]
_missing = set(QUARANTINED) - {e["id"] for e in _ALL_AUTHORED}
assert not _missing, f"QUARANTINED names rows that do not exist: {sorted(_missing)}" 

# Outputs land next to this script, inside the repo, so a fresh clone rebuilds.
BASE_DIR = Path(__file__).resolve().parent
RESOLVED_REFS = BASE_DIR / "references_resolved.json"


def load_resolved_refs() -> dict:
    """Crossref-resolved bibliography written by verify_refs.py."""
    if not RESOLVED_REFS.exists():
        raise SystemExit(
            f"{RESOLVED_REFS.name} is missing.\n"
            "Run `python3 verify_refs.py` first: it resolves every DOI in "
            "references.py against Crossref so no bibliographic detail is hand-typed."
        )
    return json.loads(RESOLVED_REFS.read_text(encoding="utf-8"))


REFS = load_resolved_refs()


def mol_to_svg(smiles: str, width: int = 180, height: int = 115) -> str:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES for SVG: {smiles}")
    rdMolDraw2D.PrepareMolForDrawing(mol)
    drawer = rdMolDraw2D.MolDraw2DSVG(width, height)
    opts = drawer.drawOptions()
    opts.clearBackground = False
    opts.bondLineWidth = 1.6
    opts.padding = 0.14
    opts.addStereoAnnotation = True
    for atom in mol.GetAtoms():
        if atom.GetAtomicNum() == 0:
            iso = atom.GetIsotope()
            label = f"R{iso}" if iso > 0 else "R"
            opts.atomLabels[atom.GetIdx()] = label
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText()
    if svg.startswith("<?xml"):
        svg = svg.split("?>", 1)[1].strip()
    return svg


def drug_to_svg(smiles: str, highlight: list, role: str = "carrier",
                width: int = 300, height: int = 190) -> str:
    """Draw a whole drug, with the bioisostere fragment picked out.

    `highlight` is the atom-index match from drug_structures.match_fragment.
    Highlighting the bonds as well as the atoms is what makes the group read as
    a group rather than as scattered coloured dots.
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid drug SMILES: {smiles}")
    rdMolDraw2D.PrepareMolForDrawing(mol)
    atoms = list(highlight or [])
    bonds = [b.GetIdx() for b in mol.GetBonds()
             if b.GetBeginAtomIdx() in atoms and b.GetEndAtomIdx() in atoms]
    drawer = rdMolDraw2D.MolDraw2DSVG(width, height)
    opts = drawer.drawOptions()
    opts.clearBackground = False
    opts.bondLineWidth = 1.5
    opts.padding = 0.10
    opts.highlightRadius = 0.32
    # Amber for the group this row installs, blue for the group it replaces:
    # the two mean opposite things and must not look alike.
    colour = (0.99, 0.80, 0.33) if role == "carrier" else (0.62, 0.78, 0.99)
    drawer.DrawMolecule(
        mol,
        highlightAtoms=atoms,
        highlightBonds=bonds,
        highlightAtomColors={i: colour for i in atoms},
        highlightBondColors={i: colour for i in bonds},
    )
    drawer.FinishDrawing()
    svg = drawer.GetDrawingText()
    if svg.startswith("<?xml"):
        svg = svg.split("?>", 1)[1].strip()
    return svg


@lru_cache(maxsize=1)
def _drug_cache() -> dict:
    from drug_structures import load_cache

    return load_cache()


def build_case_structures(entry: dict, cases: tuple) -> list:
    """Resolved structures for the drugs this row's cases name.

    A drug is only attached once its structure is shown to contain this row's
    replacement group. That check is the point: the case sentences were written
    by a model, and a named drug that does not contain the claimed fragment is
    a fabricated case, not a rendering problem. Those are dropped here and
    reported by `python3 drug_structures.py --audit`.
    """
    from drug_structures import classify, mentions_in

    cache = _drug_cache()
    if not cache:
        return []

    out, seen = [], set()
    fields = (("success", cases[0]), ("failure", cases[1]),
              ("drug", entry.get("drug_case") or ""))
    for kind, text in fields:
        for name in mentions_in(text):
            rec = cache.get(name)
            if not rec or name in seen:
                continue
            seen.add(name)
            # role None means neither group is in the molecule, so the case
            # sentence asserts a link the structures do not support: show
            # nothing. An empty atom list means the match needed tautomer
            # canonicalization, after which indices no longer map back, so the
            # drug is drawn without a highlight rather than with a wrong one.
            role, atoms = classify(rec["smiles"], entry)
            if role is None:
                continue
            out.append({
                "name": name,
                "kind": kind,
                "role": role,
                "group": entry["replacement_name"] if role == "carrier"
                         else entry["original_name"],
                "chembl_id": rec["chembl_id"],
                "pref_name": rec["pref_name"],
                "max_phase": rec.get("max_phase"),
                "smiles": rec["smiles"],
                "svg": drug_to_svg(rec["smiles"], atoms, role=role),
            })
    return out


def calc_props(smiles: str) -> dict:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES for props: {smiles}")
    return {
        "MW": round(Descriptors.MolWt(mol), 2),
        "cLogP": round(Crippen.MolLogP(mol), 2),
        "TPSA": round(rdMolDescriptors.CalcTPSA(mol), 2),
        "HBD": int(rdMolDescriptors.CalcNumHBD(mol)),
        "HBA": int(rdMolDescriptors.CalcNumHBA(mol)),
        "Fsp3": round(rdMolDescriptors.CalcFractionCSP3(mol), 3),
        "RotB": int(rdMolDescriptors.CalcNumRotatableBonds(mol)),
        "QED": round(QED.qed(mol), 3),
    }


def cap_fragment(frag_smiles: str) -> str:
    """Replace dummy atoms (*, [1*], [2*]) with methyl carbons for matched delta calculation."""
    mol = Chem.MolFromSmiles(frag_smiles)
    if mol is None:
        raise ValueError(f"Invalid fragment SMILES: {frag_smiles}")
    rw = Chem.RWMol(mol)
    for atom in rw.GetAtoms():
        if atom.GetAtomicNum() == 0:
            atom.SetAtomicNum(6)
            atom.SetIsotope(0)
            # A bracketed dummy ([1*], [2*]) parses with noImplicit=True, so
            # SetAtomicNum alone yields a bare `[C]` with ZERO hydrogens -- a
            # carbon radical, not the methyl this function promises. Plain `*`
            # happens to pick up its hydrogens, so single-attachment fragments
            # looked fine while every [1*]/[2*] linker and 1,2-/1,4-ring row was
            # capped as a radical. That skewed ΔcLogP by up to 0.71 log units
            # and ΔFsp³ by up to 0.33 across 57 and 52 rows respectively.
            atom.SetNoImplicit(False)
            atom.SetNumExplicitHs(0)
    capped = rw.GetMol()
    Chem.SanitizeMol(capped)
    return Chem.MolToSmiles(capped)


OPTIMIZATION_MATRIX = [
    {
        "goal": "降低 cLogP / 提高水溶性",
        "top_swaps": [
            "苯基 → 吡啶 / 5-嘧啶 / 吡嗪 / 哒嗪 / N-甲基吡唑",
            "哌啶 → 吗啉 / 硫代吗啉二氧化物",
            "环己基 → 4-THP；叔丁基 → 3-甲基氧杂环丁烷",
            "仲酰胺 → 1,3,4-噁二唑 / 仲磺酰胺",
            "对位苯环 → 2-oxa-BCH / 1,4-哌嗪",
            "氯 → 氰基 (-CN)；酮 → 砜 / 磺酰亚胺",
        ],
        "avoid": "避免盲目堆叠 HBD（会伤透膜与 P-gp）；4-吡啶注意 CYP 抑制",
        "filter_tag": "降cLogP",
    },
    {
        "goal": "提高透膜性 / BBB 穿透（降 TPSA / 去 HBD）",
        "top_swaps": [
            "仲酰胺 → 1,2,4-噁二唑 / 异噁唑 / 氟代烯烃 / 三氟乙胺",
            "羧酸 → 1,2,4-噁二唑-5-酮 / 3-羟基异噁唑 / 2,6-二氟苯酚",
            "醇羟基 → 二氟甲基 (-CHF2 亲脂性 HBD) / 氟 (-F)",
            "胍基 → 2-氨基吡啶",
            "脲 → 2-氨基噁唑",
        ],
        "avoid": "确认去除 HBD 后是否损失关键靶点氢键；三氟乙胺引入手性中心",
        "filter_tag": "提透膜性/BBB",
    },
    {
        "goal": "阻断代谢软点（提升肝微粒体稳定性 / 半衰期）",
        "top_swaps": [
            "酯键 → 仲酰胺 / 1,2,4-噁二唑；酚羟基 → 吲唑 / 芳基甲磺酰胺",
            "甲基 → -CD3（氘代）/ -CF3；甲氧基 → -OCHF2 / -OCF3",
            "异丙基 → 环丙基；叔丁基 → 1-BCP / 1-CF3-环丙基",
            "亚甲基 → -CF2-；哌啶 → 4,4-二氟哌啶；吗啉 → 桥环吗啉",
            "芳环对位 H/Cl → -F；吲哚 → 7-氮杂吲哚 / 吲唑",
        ],
        "avoid": "-CF3 / -OCF3 会拉高 cLogP；注意 N-环丙基、噻吩、呋喃、裸苯胺的 RM 风险",
        "filter_tag": "阻断代谢",
    },
    {
        "goal": "逃离平面（提升 Fsp³ / 降低熔点与晶体堆积）",
        "top_swaps": [
            "对位苯环 → 1,3-BCP / 1,4-BCO / 1,4-立方烷 / 2-oxa-BCH / 1,4-环己烷",
            "间位/邻位苯环 → 1,5-BCH / 1,2-BCH",
            "酮羰基 → 3,3-氧杂环丁烷 / 磺酰亚胺 / 1,1-环丙基",
            "仲酰胺 → 三氟乙胺；乙撑 → 反式环丙基",
            "吗啉/哌嗪 → 螺环或桥环等排体",
        ],
        "avoid": "确认原芳环是否参与关键 π-π 堆积；提前评估 3D 笼状砌块成本与工艺放大量",
        "filter_tag": "逃离平面/提Fsp3",
    },
    {
        "goal": "调节 pKa / 降低 hERG 心脏毒性",
        "top_swaps": [
            "哌啶 → 吗啉（pKa ↓ ~2）/ 4,4-二氟哌啶（↓ ~2.5）/ 硫代吗啉二氧化物（↓ ~4）",
            "N-甲基哌嗪 → N-(氧杂环丁烷-3-基)哌嗪（pKa ↓ ~1.5–2）",
            "亚甲基 → -CF2-（邻位胺 pKa ↓ ~3）；邻位引入 -F（↓ ~1.5）",
            "胍基 → 2-氨基吡啶；羧酸 → 噁二唑酮 / 酰基磺酰胺",
        ],
        "avoid": "降碱性过头若破坏靶点盐桥会掉活性，建议阶梯式微调 pKa",
        "filter_tag": "调pKa/降hERG",
    },
    {
        "goal": "专利突破（Scaffold Hopping）",
        "top_swaps": [
            "仲酰胺 → 反向酰胺 / 1,2,3-三氮唑 / 1,2,4-噁二唑 / 异噁唑",
            "对位/间位/邻位苯环 → BCP / BCH / 立方烷",
            "苯基 → 吡啶 / 嘧啶 / 哒嗪 / 噻唑 / 吡唑",
            "吲哚 → 7-氮杂吲哚 / 吲唑；喹啉 → 喹唑啉",
            "脲 → 方酸二酰胺 / 氰基胍；酮/砜 → 磺酰亚胺；CF3 → SF5",
        ],
        "avoid": "骨架跃迁后务必核查 3D 出口向量（Exit Vector）与 SAR 是否平移",
        "filter_tag": "专利突破",
    },
]


def enrich_kb():
    enriched = []
    seen_ids = set()
    # Sort by leading category number (1..15) while preserving order within each category
    def cat_num(item):
        try:
            return int(item["category"].split(".")[0])
        except Exception:
            return 99
    ordered = sorted(ALL_KB, key=cat_num)
    for item in ordered:
        assert item["id"] not in seen_ids, f"Duplicate ID: {item['id']}"
        seen_ids.add(item["id"])
        orig_cap = cap_fragment(item["original_smiles"])
        repl_cap = cap_fragment(item["replacement_smiles"])
        p_orig = calc_props(orig_cap)
        p_repl = calc_props(repl_cap)

        entry = dict(item)
        entry.setdefault("is_frontier", False)
        entry.setdefault("is_denovo", False)

        # --- Evidence layer -------------------------------------------------
        # No placeholder default here. A row either carries citations resolved
        # from a DOI, or it is explicitly marked as unanchored (tier C/D).
        # The old `setdefault("reference", "Meanwell J. Med. Chem. / 经典药化文献")`
        # asserted provenance for 112 rows that had none.
        source_type = "AI原创概念" if entry["is_denovo"] else (
            "前沿文献挖掘" if entry["is_frontier"] else "经典药化")
        ev = evidence_for(item["id"], source_type)
        cites = [REFS[k] for k in ev["citation_keys"]]
        entry["evidence_tier"] = ev["tier"]
        entry["evidence_label"] = TIERS[ev["tier"]]["label"]
        entry["evidence_note"] = ev["note"] or ""
        entry["citations"] = [
            {"citation": c["citation"], "title": c["title"], "doi": c["doi"],
             "url": c["url"], "kind": c["kind"]}
            for c in cites
        ]
        entry["doi"] = "; ".join(c["doi"] for c in cites)
        entry["reference"] = "; ".join(c["citation"] for c in cites) or "（本库未锚定可复核文献）"
        if entry["evidence_tier"] == "A" and not cites:
            raise AssertionError(f"{item['id']} is tier A with no resolved citation")

        assert item["id"] in CASES_BY_ID, f"Missing success/failure case for {item['id']}"
        entry["success_case"], entry["failure_case"] = CASES_BY_ID[item["id"]]
        entry["case_structures"] = build_case_structures(entry, CASES_BY_ID[item["id"]])
        entry["delta_mw"] = round(p_repl["MW"] - p_orig["MW"], 1)
        entry["delta_clogp"] = round(p_repl["cLogP"] - p_orig["cLogP"], 2)
        entry["delta_tpsa"] = round(p_repl["TPSA"] - p_orig["TPSA"], 1)
        entry["delta_hbd"] = p_repl["HBD"] - p_orig["HBD"]
        entry["delta_hba"] = p_repl["HBA"] - p_orig["HBA"]
        entry["delta_fsp3"] = round(p_repl["Fsp3"] - p_orig["Fsp3"], 3)
        entry["orig_svg"] = mol_to_svg(item["original_smiles"], 170, 110)
        entry["repl_svg"] = mol_to_svg(item["replacement_smiles"], 170, 110)
        entry["orig_3d"] = build_3d_data(item["original_smiles"])
        entry["repl_3d"] = build_3d_data(item["replacement_smiles"])
        enriched.append(entry)
    return enriched


def export_kb_csv(entries, path: Path):
    fields = [
        "id", "category", "source_type", "original_name", "original_smiles",
        "replacement_name", "replacement_smiles", "goals",
        "delta_mw", "delta_clogp", "delta_tpsa", "delta_hbd", "delta_hba", "delta_fsp3",
        "pka_note", "exit_vector", "sa_difficulty", "pros", "cons", "success_case", "failure_case",
        "evidence_tier", "evidence_label", "doi", "reference", "evidence_note",
    ]
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for e in entries:
            row = {k: e.get(k, "") for k in fields}
            row["source_type"] = "AI原创概念" if e["is_denovo"] else ("前沿文献挖掘" if e["is_frontier"] else "经典药化")
            row["goals"] = " / ".join(e["goals"])
            w.writerow(row)


def export_kb_xlsx(entries, path: Path):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "生物电子等排体全库"

    headers = [
        "编号", "大类", "来源类型", "原官能团", "原片段 SMILES", "等排体替换", "替换片段 SMILES",
        "适用优化目标", "ΔMW", "ΔcLogP", "ΔTPSA", "ΔHBD", "ΔHBA", "ΔFsp³",
        "pKa 说明", "3D 出口向量 / 几何", "合成难度", "核心优势", "风险与 Trade-off", "✅ 成功案例", "❌ 失败 / 失灵案例",
        "证据等级", "DOI", "文献出处（Crossref 已核）", "证据说明"
    ]
    header_fill = PatternFill("solid", fgColor="1E3A5F")
    header_font = Font(name="Arial", size=10, bold=True, color="FFFFFF")
    body_font = Font(name="Arial", size=10)
    mono_font = Font(name="Menlo", size=9)
    thin_border = Border(
        left=Side(style="thin", color="D9E1E8"),
        right=Side(style="thin", color="D9E1E8"),
        top=Side(style="thin", color="D9E1E8"),
        bottom=Side(style="thin", color="D9E1E8"),
    )

    ws.append(headers)
    for col_idx in range(1, len(headers) + 1):
        c = ws.cell(row=1, column=col_idx)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        c.border = thin_border
    ws.row_dimensions[1].height = 28

    cat_palette = [
        "FFF4E5", "EBF3FE", "EEF2FF", "FDF2F8", "FEF3C7", "EAF7EE",
        "F4EEFA", "FEF0F0", "ECFDF5", "EFF6FF", "FFF7ED", "EEF8F8",
    ]
    cat_list = list(dict.fromkeys(e["category"] for e in entries))
    cat_color_map = {c: cat_palette[i % len(cat_palette)] for i, c in enumerate(cat_list)}

    for row_idx, e in enumerate(entries, start=2):
        src_label = "💡 AI原创" if e["is_denovo"] else ("🔥 前沿文献" if e["is_frontier"] else "经典")
        vals = [
            e["id"], e["category"], src_label, e["original_name"], e["original_smiles"],
            e["replacement_name"], e["replacement_smiles"], " | ".join(e["goals"]),
            e["delta_mw"], e["delta_clogp"], e["delta_tpsa"], e["delta_hbd"], e["delta_hba"], e["delta_fsp3"],
            e["pka_note"], e["exit_vector"], e["sa_difficulty"], e["pros"], e["cons"],
            e["success_case"], e["failure_case"],
            f'{e["evidence_tier"]} · {e["evidence_label"]}', e["doi"], e["reference"], e["evidence_note"]
        ]
        ws.append(vals)
        cat_fill = PatternFill("solid", fgColor=cat_color_map.get(e["category"], "FFFFFF"))
        for col_idx in range(1, len(headers) + 1):
            cell = ws.cell(row=row_idx, column=col_idx)
            cell.border = thin_border
            if col_idx in (5, 7):
                cell.font = mono_font
                cell.alignment = Alignment(vertical="center", wrap_text=True)
            elif col_idx in (1, 3, 9, 10, 11, 12, 13, 14, 17):
                cell.font = body_font
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.font = body_font
                cell.alignment = Alignment(vertical="center", wrap_text=True)
            if col_idx == 2:
                cell.fill = cat_fill
            if col_idx == 3:
                if e["is_denovo"]:
                    cell.fill = PatternFill("solid", fgColor="EDE9FE")
                elif e["is_frontier"]:
                    cell.fill = PatternFill("solid", fgColor="FEF3C7")
            if col_idx == 10:
                if e["delta_clogp"] <= -0.3:
                    cell.fill = PatternFill("solid", fgColor="DCFCE7")
                elif e["delta_clogp"] >= 0.5:
                    cell.fill = PatternFill("solid", fgColor="FEE2E2")
            if col_idx == 14 and e["delta_fsp3"] >= 0.2:
                cell.fill = PatternFill("solid", fgColor="EDE9FE")
            if col_idx == 20:
                cell.fill = PatternFill("solid", fgColor="F0FDF4")
            if col_idx == 21:
                cell.fill = PatternFill("solid", fgColor="FFF1F2")
        ws.row_dimensions[row_idx].height = 54

    widths = [10, 22, 12, 20, 20, 26, 24, 28, 8, 9, 9, 7, 7, 8, 26, 32, 9, 36, 36, 40, 40, 32]
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "C2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(headers))}{len(entries)+1}"

    # Sheet 2: Optimization Matrix
    ws2 = wb.create_sheet("优化目标决策矩阵")
    m_headers = ["药化优化目标", "首选生物电子等排体策略", "常见避坑与 Trade-off"]
    ws2.append(m_headers)
    for col_idx in range(1, 4):
        c = ws2.cell(row=1, column=col_idx)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = thin_border
    ws2.row_dimensions[1].height = 26

    for r_idx, m in enumerate(OPTIMIZATION_MATRIX, start=2):
        ws2.append([m["goal"], "\n".join(f"• {s}" for s in m["top_swaps"]), m["avoid"]])
        for col_idx in range(1, 4):
            cell = ws2.cell(row=r_idx, column=col_idx)
            cell.font = body_font
            cell.border = thin_border
            cell.alignment = Alignment(vertical="center", wrap_text=True)
        ws2.row_dimensions[r_idx].height = 76
    ws2.column_dimensions["A"].width = 30
    ws2.column_dimensions["B"].width = 62
    ws2.column_dimensions["C"].width = 46
    ws2.freeze_panes = "A2"

    # Sheet 3: Category Summary
    ws3 = wb.create_sheet("分类统计总览")
    ws3.append(["大类名称", "收录数量", "合成难度：易", "合成难度：中", "合成难度：难"])
    for col_idx in range(1, 6):
        c = ws3.cell(row=1, column=col_idx)
        c.fill = header_fill
        c.font = header_font
        c.alignment = Alignment(horizontal="center", vertical="center")
        c.border = thin_border
    ws3.row_dimensions[1].height = 26

    for r_idx, cat in enumerate(cat_list, start=2):
        sub = [e for e in entries if e["category"] == cat]
        sa_cnt = Counter(e["sa_difficulty"] for e in sub)
        ws3.append([cat, len(sub), sa_cnt["易"], sa_cnt["中"], sa_cnt["难"]])
        for col_idx in range(1, 6):
            cell = ws3.cell(row=r_idx, column=col_idx)
            cell.font = body_font
            cell.border = thin_border
            cell.alignment = Alignment(horizontal="left" if col_idx == 1 else "center", vertical="center")
    ws3.append(["合计", len(entries),
                sum(1 for e in entries if e["sa_difficulty"] == "易"),
                sum(1 for e in entries if e["sa_difficulty"] == "中"),
                sum(1 for e in entries if e["sa_difficulty"] == "难")])
    for col_idx in range(1, 6):
        c = ws3.cell(row=len(cat_list) + 2, column=col_idx)
        c.font = Font(name="Arial", size=10, bold=True)
        c.fill = PatternFill("solid", fgColor="F1F5F9")
        c.border = thin_border
        c.alignment = Alignment(horizontal="left" if col_idx == 1 else "center", vertical="center")
    ws3.column_dimensions["A"].width = 28
    for col in ("B", "C", "D", "E"):
        ws3.column_dimensions[col].width = 14

    wb.save(path)


def export_kb_md(entries, path: Path):
    lines = [
        f"# 药化生物电子等排体全景速查手册（共 {len(entries)} 组 · 16 大类 · 含前沿文献挖掘与 AI 原创概念提案）",
        "",
        "> 涵盖经典与现代药化生物电子等排体（参考 Meanwell *J. Med. Chem.*、Lovering 逃离平面、Mykhailiuk 3D 苯环等排体、Carreira 氧杂环丁烷/螺环策略）。所有 $\\Delta$ 理化性质均由 RDKit 在匹配模型骨架上实时计算验证。",
        "",
        "## 〇、怎么读这张表：证据分级",
        "",
        "**结构式与所有 $\\Delta$ 性质是 RDKit 实算的，可信。文献出处与成败案例不是同一回事，请按等级读。**",
        "",
        "| 等级 | 含义 | 说明 |",
        "| :---: | :--- | :--- |",
    ] + [
        f"| **{t}** | {TIERS[t]['label']} | {TIERS[t]['desc']} |" for t in ("A", "B", "C", "D")
    ] + [
        "",
        f"⁑ {NARRATIVE_DISCLAIMER}",
        "",
        "所有 A/B 级引文的作者、期刊、年卷页均由 `verify_refs.py` 从 Crossref 按 DOI 解析，"
        "本仓库不手写任何书目信息。跑 `python3 verify_refs.py` 可随时复核。",
        "",
        "## 一、按优化目标速查矩阵",
        "",
        "| 优化目标 | 推荐替换策略 | 注意事项 / Trade-off |",
        "| :--- | :--- | :--- |",
    ]
    for m in OPTIMIZATION_MATRIX:
        lines.append(f"| **{m['goal']}** | {'；'.join(m['top_swaps'])} | {m['avoid']} |")

    lines.append("")
    lines.append("## 二、12 大类生物电子等排体详表")
    lines.append("")

    by_cat = {}
    for e in entries:
        by_cat.setdefault(e["category"], []).append(e)

    for cat, items in by_cat.items():
        lines.append(f"### {cat}（{len(items)} 组）")
        lines.append("")
        lines.append("| 编号 | 原基团 → 等排体 | 替换 SMILES | 优化目标 | ΔcLogP | ΔTPSA | ΔFsp³ | 证据 | ✅ 成功案例⁑ | ❌ 失败案例⁑ | 文献出处（DOI 已核） |")
        lines.append("| :--- | :--- | :--- | :--- | ---: | ---: | ---: | :---: | :--- | :--- | :--- |")
        for e in items:
            goals = "、".join(e["goals"])
            badge = "💡 " if e["is_denovo"] else ("🔥 " if e["is_frontier"] else "")
            cite = "；".join(
                f"[{c['citation']}]({c['url']})" for c in e["citations"]
            ) or "—（本库未锚定可复核文献）"
            lines.append(
                f"| `{e['id']}` | {badge}{e['original_name']} → **{e['replacement_name']}** | `{e['replacement_smiles']}` | {goals} | "
                f"{e['delta_clogp']:+.2f} | {e['delta_tpsa']:+.1f} | {e['delta_fsp3']:+.3f} | **{e['evidence_tier']}** | "
                f"{e['success_case']} | {e['failure_case']} | {cite} |"
            )
        lines.append("")

    path.write_text("\n".join(lines), encoding="utf-8")


def load_demo_rows(name: str, raw_csv: Path) -> list[dict]:
    """Rows for one lead demo.

    Prefers the (gitignored) enumerator output; falls back to the committed
    `lead_enumeration_summary.csv` so a fresh clone can rebuild without first
    re-running the enumerator.
    """
    if raw_csv.exists():
        with open(raw_csv, "r", encoding="utf-8") as f:
            return list(csv.DictReader(f))

    summary = BASE_DIR / "lead_enumeration_summary.csv"
    if not summary.exists():
        raise SystemExit(
            f"Neither {raw_csv.name} nor {summary.name} is present; cannot build lead demos."
        )
    prefix = name.upper() + "-"
    rows = []
    with open(summary, "r", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            if not row["analog_id"].startswith(prefix):
                continue
            rows.append({
                "smiles": row["smiles"],
                "category": row["category"],
                "replacement": row["target_fragment"],
                "source_fragment": row["source_fragment"],
                "target_fragment": row["target_fragment"],
                "rationale": row["rationale"],
            })
    if not rows:
        raise SystemExit(f"No rows for lead {name!r} in {summary.name}.")
    return rows


def process_lead_demo(name: str, title: str, description: str, parent_smiles: str, raw_csv: Path):
    parent_props = calc_props(parent_smiles)
    parent_svg = mol_to_svg(parent_smiles, 240, 145)
    analogs = []
    for idx, row in enumerate(load_demo_rows(name, raw_csv), start=1):
        smi = row["smiles"]
        props = calc_props(smi)
        analogs.append({
            "id": f"{name.upper()}-{idx:02d}",
            "smiles": smi,
            "category": row["category"],
            "replacement": row["replacement"],
            "source_fragment": row["source_fragment"],
            "target_fragment": row["target_fragment"],
            "rationale": row["rationale"],
            "MW": props["MW"],
            "cLogP": props["cLogP"],
            "TPSA": props["TPSA"],
            "HBD": props["HBD"],
            "HBA": props["HBA"],
            "Fsp3": props["Fsp3"],
            "QED": props["QED"],
            "delta_mw": round(props["MW"] - parent_props["MW"], 2),
            "delta_clogp": round(props["cLogP"] - parent_props["cLogP"], 2),
            "delta_tpsa": round(props["TPSA"] - parent_props["TPSA"], 2),
            "delta_fsp3": round(props["Fsp3"] - parent_props["Fsp3"], 3),
            "delta_qed": round(props["QED"] - parent_props["QED"], 3),
            "svg": mol_to_svg(smi, 225, 135),
        })
    return {
        "key": name,
        "title": title,
        "description": description,
        "parent_smiles": parent_smiles,
        "parent_props": parent_props,
        "parent_svg": parent_svg,
        "analogs": analogs,
    }


def build_liability_index(entries):
    """The liability-first index: what is wrong with the molecule -> which rows.

    Shipped as part of hub_data so the web app needs no second fetch, and so the
    grades are fixed at build time by the same code the tests run against. Each
    liability carries its own caveat, including the three that say outright that
    this library cannot compute the thing being asked about.
    """
    index = build_index(entries)
    out = []
    for liability in LIABILITIES:
        edges = index[liability["id"]]
        buckets = Counter(edge["grade"] for _, edge in edges)
        out.append({
            "id": liability["id"],
            "name": liability["name"],
            "arrives_as": liability["arrives_as"],
            # Counts inside the caveat text are filled from the index that was
            # just built, never typed. A hand-typed one had already gone stale:
            # it said 22 rows carried measured microsomal data, a number from an
            # earlier loose scan that turned out to be mostly false positives.
            "caveat": liability["caveat"].format(
                measured=buckets.get("measured", 0),
                computed=buckets.get("computed", 0),
                claimed=buckets.get("claimed", 0),
                total=len(edges),
            ),
            "computable": liability["computed_rule"] is not None,
            "not_a_property": liability.get("not_a_property", False),
            "counts": {
                "measured": buckets.get("measured", 0),
                "computed": buckets.get("computed", 0),
                "claimed": buckets.get("claimed", 0),
                "total": len(edges),
            },
            "rows": [
                {
                    "id": row_id,
                    "grade": edge["grade"],
                    "why": edge.get("computed_why"),
                    "conflict": edge.get("conflict"),
                }
                for row_id, edge in edges
            ],
        })
    return out


def export_quarantine_md(path: Path):
    """Document what was taken out of the library and why."""
    lines = [
        "# 隔离区：已从主库移出的条目",
        "",
        f"共 {len(QUARANTINED_ENTRIES)} 条。它们原为 C 级——原引文无法复核——随后的专项文献检索"
        "**也没能找到任何一手论文报道该替换**。",
        "",
        "结构本身有效、Δ 性质也能复算，但本库不会断言它们是已知的生物电子等排体，",
        "因此不出现在 `index.html`、`bioisostere_kb.csv` / `.xlsx` / `.md` 里。",
        "",
        "数据仍保留在 `kb_*.py` 中。若日后找到可复核的出处：把它加进 `references.py` 的 "
        "`EVIDENCE` 并从 `QUARANTINED` 里删掉，即可恢复。",
        "",
        "| 编号 | 原基团 → 等排体 | 替换 SMILES | 移出理由 |",
        "| :--- | :--- | :--- | :--- |",
    ]
    for e in sorted(QUARANTINED_ENTRIES, key=lambda x: x["id"]):
        reason = QUARANTINED[e["id"]].replace("\n", " ")
        lines.append(
            f"| `{e['id']}` | {e['original_name']} → **{e['replacement_name']}** | "
            f"`{e['replacement_smiles']}` | {reason} |"
        )
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def main():
    export_quarantine_md(BASE_DIR / "quarantine.md")
    kb_entries = enrich_kb()
    export_kb_csv(kb_entries, BASE_DIR / "bioisostere_kb.csv")
    export_kb_xlsx(kb_entries, BASE_DIR / "bioisostere_kb.xlsx")
    export_kb_md(kb_entries, BASE_DIR / "bioisostere_kb.md")

    demos = [
        process_lead_demo(
            name="ibuprofen",
            title="布洛芬（Ibuprofen）— 羧酸 + 苯环 + 异丁基优化",
            description="经典非甾体抗炎药，同时命中羧酸（acid）、连接子（linker）与逃离平面（flatland：对位苯环→1,3-BCP、异丙基→环丙基）三大类规则。",
            parent_smiles="CC(C)Cc1ccc(C(C)C(=O)O)cc1",
            raw_csv=BASE_DIR / "lead_enumeration_ibuprofen_raw.csv",
        ),
        process_lead_demo(
            name="amide_lead",
            title="芳基酰胺先导物（4-MeO-N-(4-Cl-Ph)benzamide）— 酰胺 + 卤素 + 苯环优化",
            description="典型小分子激酶/受体先导骨架，覆盖仲酰胺（amide）、卤素与甲氧基（halogen）及对位苯环（flatland）共 15 个生物电子等排体。",
            parent_smiles="COc1ccc(C(=O)Nc2ccc(Cl)cc2)cc1",
            raw_csv=BASE_DIR / "lead_enumeration_amide_lead_raw.csv",
        ),
    ]

    liability_index = build_liability_index(kb_entries)
    hub_data = {
        "kb": kb_entries,
        "matrix": OPTIMIZATION_MATRIX,
        "demos": demos,
        "liabilities": liability_index,
    }
    (BASE_DIR / "hub_data.json").write_text(
        json.dumps(hub_data, ensure_ascii=False), encoding="utf-8"
    )
    cats = Counter(e["category"] for e in kb_entries)
    print(f"OK: {len(kb_entries)} KB entries across {len(cats)} categories, {sum(len(d['analogs']) for d in demos)} lead analogs.")
    for c, n in cats.items():
        print(f"  - {c}: {n}")


if __name__ == "__main__":
    main()
