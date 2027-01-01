# -*- coding: utf-8 -*-
"""Liability index: enter with what is wrong with your molecule, not with a functional group.

WHY THIS FILE EXISTS
--------------------
The library was indexed by functional-group family (1. carboxylic acid, 2. amide,
...). That is how a chemist would *file* these rows, not how they would *reach*
for one. A chemist arrives holding a problem -- "this thing is cleared in 4
minutes", "logD is 4.2", "it is 3 fused arenes and it will not dissolve" -- and
the functional group is what they are willing to change, not what they are
looking up.

WHY NOT JUST REUSE `goals`
--------------------------
Every row already carries a `goals` list, and indexing straight off it was the
obvious move. It does not survive contact with the numbers:

  * 146 of 214 rows claim 阻断代谢 (blocks metabolism). Only 22 of those 146 carry
    a measured microsomal number anywhere in pros/cons -- 15%. An index entry
    holding 146 rows in no particular order is the category list again under a
    new name.
  * 146 of 214 rows claim 专利突破 (patent novelty). That is not a property of a
    molecule. This library holds no patent data of any kind and cannot grade it.
  * 86 rows claim 降cLogP. 12 of them have a *positive* computed ΔcLogP.
  * 43 rows claim 逃离平面/提Fsp3. 9 of them have ΔFsp³ of exactly 0.000.

So `goals` is an intent, not a finding, and an index has to say which it is.

WHAT THIS FILE DOES INSTEAD
---------------------------
Every (row, liability) edge gets a grade that is DERIVED, never typed:

  measured  -- the row's own pros/cons/evidence_note carry a measured number for
               THIS liability specifically, from the cited paper. Each liability
               names its own metric words, so a solubility figure does not count
               as metabolic evidence.
  computed  -- this library's own RDKit delta supports it, in the right
               direction, and can be recomputed from the SMILES by anyone.
  claimed   -- only `goals` says so. Shown last, and labelled.

A liability with no computed rule says so in `computed_rule: None` and admits it
in `caveat`. Three of the eight cannot be computed here at all. Saying that is
the point; a filter that silently ranks claims as findings is the thing this
repository exists to not do.

TWO TRAPS THE GRADING RULES ARE BUILT AROUND
--------------------------------------------
1. ΔFsp³ IS THE WRONG METRIC FOR "ESCAPE FROM FLATLAND", and it fails silently.
   It is computed fragment-to-fragment, so any saturated -> saturated swap gives
   exactly 0.000 however much the 3D character changes: piperidine ->
   1-azaspiro[3.3]heptane (FLAT-18), morpholine -> 8-oxa-3-azabicyclo[3.2.1]-
   octane (RING-04), piperazine -> 2,6-diazaspiro[3.3]heptane (RING-09),
   cyclopentane -> 2,5-BCHex (RING-11) all read 0.000. Meanwhile methoxy ->
   OCF3 (HAL-07) and iPr -> cPr (ALK-01) carry the 逃离平面 tag while neither
   side was ever flat. So the computed rule here is DE-AROMATISATION -- the
   original fragment contains an aromatic ring and the replacement contains
   none -- which is mechanical, checkable, and actually the claim being made.

2. CRIPPEN cLogP IS UNTRAINED ON S(VI) AND P(V), and this library's newest rows
   are exactly those groups. FRNT-12 (NH-sulfimine) ships ΔcLogP +1.50 while the
   paper it cites measures logD dropping from 1.5 (sulfoximine) to 0.5
   (sulfimine), ΔlogD -1.0 to -2.3 against the sulfone. FRNT-03 (DMPO) ships
   +0.80 against a measured ~-1.0. The computed column is wrong-signed for the
   best answers in the library, so a chemist filtering "what lowers logD" by it
   would be shown the weakest rows and not the strongest. Hence: for
   lipophilicity a measured figure OUTRANKS the computed delta, and where the
   two disagree the edge is flagged `conflict` and the UI shows both.
"""

from __future__ import annotations

import re

from rdkit import Chem


# Each liability: what the chemist is actually holding, what this library can and
# cannot say about it, and the words that count as a measurement FOR IT.
LIABILITIES = [
    {
        "id": "metabolism",
        "name": "代谢太快 / 有软点",
        "arrives_as": "体外清除太快，或你已经把软点定位到某个基团上",
        "goal_tags": ["阻断代谢"],
        "computed_rule": None,
        "measured_metric": r"(HLM|MLM|RLM|微粒体|肝细胞|hepatocyte|CL ?int|CLint|"
                       r"t½|t1/2|半衰期|固有清除|代谢稳定性|代谢软点|CYP\d)",
        "caveat": "**本库无法计算这一项。** 代谢稳定性没有可靠的结构代理，"
                  "声称「阻断代谢」的 {claimed} 行里，只有 {measured} 行带实测微粒体数字。"
                  "更要紧的是：有数的那几行里有**反例** —— "
                  "六篇苯环等排体论文中有四篇报告代谢稳定性往错误方向走。"
                  "先看实测那一档，再看声称那一档。",
    },
    {
        "id": "lipophilicity",
        "name": "logD / logP 太高",
        "arrives_as": "logD 超过 3，或者一轮优化下来脂溶性一路往上爬",
        "goal_tags": ["降cLogP"],
        "computed_rule": ("delta_clogp", "<=", -0.3),
        # The only liability where the computed rule and the measurement are the
        # SAME quantity, so the only one where they can contradict each other.
        "computed_is_same_quantity": True,
        "measured_metric": r"(log ?[DP]\b|logD|logP|分配系数|脂溶性)",
        "caveat": "计算用的是 RDKit 的 Crippen cLogP，**它在 S(VI)、P(V) 上是失灵的** —— "
                  "本库最新那批硫/磷基团正好落在这里。"
                  "FRNT-12 算出 +1.50，而它引的论文实测 logD 从 1.5 掉到 0.5。"
                  "所以这一项里**实测压过计算**，两者打架的行标红并同时显示两个数。",
    },
    {
        "id": "solubility",
        "name": "溶解度不够",
        "arrives_as": "动力学溶解度做不上去，或者配方已经在硬撑",
        "goal_tags": ["提水溶性"],
        "computed_rule": None,
        "measured_metric": r"(溶解度|solubility|µM|μM|uM|mg/mL|mg/ml|FaSSIF|动力学溶解)",
        "caveat": "**本库无法计算这一项。** 没有收溶解度数据，cLogP 和 TPSA 都不是它的代理。"
                  "这一项下 {total} 行里，只有 {measured} 行带实测溶解度数字。",
    },
    {
        "id": "permeability",
        "name": "透膜差 / 外排 / 进不了脑",
        "arrives_as": "Caco-2 或 PAMPA 通不过，外排比很高，或者要做 CNS",
        "goal_tags": ["提透膜性/BBB", "去除HBD"],
        "computed_rule": ("delta_hbd", "<=", -1),
        "measured_metric": r"(Caco-2|Caco2|PAMPA|MDCK|Papp|外排|efflux|P-gp|Pgp|"
                       r"EPSA|B/P|Kp,?uu|脑血比)",
        "caveat": "计算那一档只看 ΔHBD（少一个氢键供体，可靠且可复算）。"
                  "渗透性本身本库不计算。注意反例：FRNT-12 物理化学极漂亮，"
                  "但伊马替尼类似物 Caco-2 Papp < 0.1、外排比 27 —— "
                  "降 logD 不等于能透膜。",
    },
    {
        "id": "basicity_herg",
        "name": "碱性太强 / hERG",
        "arrives_as": "有个 pKa 9 以上的胺，hERG 或 phospholipidosis 开始响",
        "goal_tags": ["调pKa/降hERG"],
        "computed_rule": None,
        "measured_metric": r"(pKa|pKaH|hERG|IKr|QT)",
        "caveat": "**本库不计算 pKa，也不计算 hERG。** `pka_note` 是定性记录，"
                  "带数字的那些来自论文实测。可用的是一把实测梯度："
                  "胺的 β-氟化每个 F 约降 1.7 个单位，硫的碱性 2.5 → 4.8 → 10.1。"
                  "要降 1.5 个单位还是 5 个单位，刻度不一样。",
    },
    {
        "id": "flatland",
        "name": "太平 / 芳环太多",
        "arrives_as": "分子是几个稠合芳环，Fsp³ 很低，什么都不溶、什么都结合",
        "goal_tags": ["逃离平面/提Fsp3", "提高三维性"],
        "computed_rule": ("dearomatised", "==", True),
        "measured_metric": r"(X-ray|晶体结构|单晶|出口向量|exit vector|夹角|二面角|torsion)",
        "caveat": "计算判据是**去芳构化**（原基团含芳环、替换后不含），不是 ΔFsp³。"
                  "片段级 ΔFsp³ 在这里是哑的：任何饱和→饱和替换都恒为 0.000，"
                  "哌啶→氮杂螺[3.3]庚烷、环戊烷→2,5-BCHex 全读 0；"
                  "反过来甲氧基→OCF₃、异丙基→环丙基挂着「逃离平面」标签，"
                  "而两边本来都不平。",
    },
    {
        "id": "chem_stability",
        "name": "化学不稳 / 水解",
        "arrives_as": "胃酸里分解、血浆里水解，或者放置就降解",
        "goal_tags": [],
        "computed_rule": None,
        "measured_metric": r"(pH ?1|胃酸|水解|分解|降解|稳定性试验|血浆稳定|"
                       r"hydroly|degrad|半衰期\s*<)",
        "caveat": "**没有目标标签对应这一项** —— 它只能从各行自陈的失败模式里挑出来，"
                  "所以这一档没有「声称」，只有实测。这正是它有用的原因："
                  "FRNT-12 的 S-甲基/S-苯基版本在 pH 1 下 3 天分解 82–95%，"
                  "所以本库只发 S-环丙基。",
    },
    {
        "id": "patent",
        "name": "专利被占",
        "arrives_as": "骨架落在别人的权利要求里",
        "goal_tags": ["专利突破"],
        "computed_rule": None,
        "measured_metric": None,
        "not_a_property": True,
        "caveat": "**这不是分子的性质，本库也没有任何专利数据。** "
                  "{claimed} 行挂着「专利突破」标签，那是写行的人的动机，不是一个可核的发现。"
                  "这一项不排序、不分级，只是把那些行列出来，并提醒你去做真正的 FTO 检索。",
    },
]

LIABILITY_BY_ID = {l["id"]: l for l in LIABILITIES}

GRADE_ORDER = {"measured": 0, "computed": 1, "claimed": 2}
GRADE_LABEL = {
    "measured": "实测",
    "computed": "本库可复算",
    "claimed": "仅为声称",
}


def _has_aromatic_ring(smiles: str) -> bool:
    """True if the fragment contains an aromatic ring.

    Capping is irrelevant here -- a dummy never joins an aromatic ring -- so the
    raw fragment is read, with dummies turned into carbon only to let it parse.
    """
    mol = Chem.MolFromSmiles(smiles.replace("[1*]", "C").replace("[2*]", "C")
                                   .replace("[3*]", "C").replace("*", "C"))
    if mol is None:
        return False
    return any(
        all(mol.GetAtomWithIdx(i).GetIsAromatic() for i in ring)
        for ring in mol.GetRingInfo().AtomRings()
    )


def _goal_set(row) -> set:
    goals = row.get("goals")
    if isinstance(goals, str):
        return {g.strip() for g in goals.split(" / ") if g.strip()}
    return {str(g).strip() for g in (goals or [])}


def _row_text(row) -> str:
    return " ".join(str(row.get(k) or "") for k in
                    ("pros", "cons", "evidence_note", "success_case", "failure_case"))


# A measurement for a liability is a number carrying that liability's OWN unit or
# comparator, sitting right next to its metric word. Anything looser does not
# work, and the failure is not subtle.
#
# The first attempt asked whether the metric word appeared and whether the text
# held a digit anywhere. Spot-checking five of the 51 rows it graded as having
# measured metabolic data, all five were false: the digits came from a CYP
# isoform (CYP3A4/2D6), a molecular weight (+58 Da), a year I had written myself
# (2026), and a locant in a chemical name (3-aminooxetane). Medicinal-chemistry
# prose is full of digits and almost none of them are measurements. A grade that
# looks confident and is mostly wrong is worse than no grade.
#
# So each pattern below demands metric -> (optional comparator) -> number ->
# unit, within a dozen characters. That cuts metabolism from 51 rows to 5, which
# is about right: the rows carrying real figures are the ones whose papers were
# read while writing them.
MEASURED_RE = {
    "metabolism": r"(HLM|MLM|RLM|微粒体|肝细胞|CL ?int|CLint|t½|t1/2|半衰期)"
                  r"[^。；，]{0,12}?\d+(\.\d+)?\s*(min|分钟|h|小时|µL|uL|mL|%)",
    "lipophilicity": r"(log ?[DP])[^。；，]{0,10}?[−\-+]?\d+\.\d+",
    "solubility": r"(溶解度|solubility)[^。；，]{0,14}?\d+(\.\d+)?\s*"
                  r"(µM|μM|uM|mg/mL|mg/ml|倍)",
    "permeability": r"(Papp|Caco-2|PAMPA|外排比|efflux ratio)"
                    r"[^。；，]{0,14}?[<>]?\s*\d+(\.\d+)?",
    "basicity_herg": r"(pKaH?|hERG IC50)[^。；，]{0,10}?[~约]?\s*\d+(\.\d+)?",
    # Both orders: Chinese puts the figure before the verb as often as after
    # ("83-94% decomposed" vs "decomposed to 20%"), and requiring one order
    # silently lost FRNT-15.
    "chem_stability": r"(分解|降解|水解)[^。；，]{0,14}?\d+(\.\d+)?\s*(%|天|h|小时)"
                      r"|\d+(\.\d+)?\s*[–\-~]\s*\d+(\.\d+)?\s*%[^。；，]{0,10}?(分解|降解|水解)"
                      r"|\d+(\.\d+)?\s*%[^。；，]{0,10}?(分解|降解|水解)",
}

# Even a strict pattern catches some prose. These were found by reading every
# hit, and each is excluded with the reason, not quietly dropped.
#
# An exclusion that stops matching is deleted, not left sitting here: dead text
# that reads like live policy is the same failure as a shadowed registry key.
# test_measured_exclusions_still_fire enforces that, and has already removed
# one -- AMIDE-19/chem_stability, whose "282-318%" is an Amax (efficacy) figure
# and not a decomposition rate. Requiring the percentage to sit within ten
# characters of 分解/降解/水解 stopped it matching at all, so the exclusion
# became unnecessary and was dropped.
MEASURED_EXCLUDE = {
    ("FLAT-11", "permeability"):
        "命中的数字来自药物名 URB597，不是渗透性数值。该行的 Caco-2 与 CLint 都只有定性描述"
        "（「改善」「降低」），没有数。它真正的实测是几何：Δφ = 0-7°、Δθ = 3-11°。",
}


def _has_measurement(row_id: str, text: str, liability_id: str) -> bool:
    """Does this row carry a measured figure for THIS liability?"""
    if (row_id, liability_id) in MEASURED_EXCLUDE:
        return False
    pattern = MEASURED_RE.get(liability_id)
    return bool(pattern and re.search(pattern, text))


def _computed_support(row, liability):
    """Does this library's own arithmetic back the claim? Returns (bool, why)."""
    rule = liability["computed_rule"]
    if rule is None:
        return False, None
    field, op, threshold = rule

    if field == "dearomatised":
        orig_ar = _has_aromatic_ring(row["original_smiles"])
        repl_ar = _has_aromatic_ring(row["replacement_smiles"])
        if orig_ar and not repl_ar:
            return True, "原基团含芳环，替换后不含"
        if not orig_ar:
            return False, "原基团本来就不含芳环 —— 这一行谈不上「逃离平面」"
        return False, "替换后仍含芳环"

    try:
        value = float(row.get(field))
    except (TypeError, ValueError):
        return False, None
    ok = value <= threshold if op == "<=" else value >= threshold
    pretty = {"delta_clogp": "ΔcLogP", "delta_hbd": "ΔHBD"}.get(field, field)
    return ok, f"{pretty} = {value:+g}"


def grade_edge(row, liability):
    """Grade one (row, liability) edge. Returns a dict, or None if no edge.

    The grade is read off the row; nothing here is hand-assigned. A row reaches a
    liability either because its `goals` name it, or -- for chem_stability, which
    has no goal tag -- because its own text reports a measurement for it.
    """
    claimed = bool(_goal_set(row) & set(liability["goal_tags"]))
    text = _row_text(row)
    measured = _has_measurement(row["id"], text, liability["id"])
    computed, why = _computed_support(row, liability)

    if not (claimed or measured or computed):
        return None
    # A measured figure is on its own enough to put a row under a liability, even
    # when `goals` never mentions it. This was the other way round at first --
    # an edge needed the goal tag or the computed delta, and a measurement only
    # upgraded it -- which threw away the best rows the library has: FLAT-27
    # carries a measured microsomal CLint of 26 -> 3 uL/min/mg and FRNT-12 a
    # measured hepatocyte clearance, and neither row's author ticked
    # 阻断代谢, so both were dropped from the metabolism index while 143 rows
    # that merely claim it stayed. The tags are the unreliable half here; the
    # measurement is the reliable half. Ranking by the reliable half is the
    # entire reason this index exists.

    if liability.get("not_a_property"):
        grade = "claimed"
    elif measured:
        grade = "measured"
    elif computed:
        grade = "computed"
    else:
        grade = "claimed"

    edge = {
        "grade": grade,
        "why": why if grade == "computed" else None,
        "claimed": claimed,
        "computed_ok": computed,
        "computed_why": why,
    }

    # Measured and computed disagreeing is a finding -- but only where the two
    # are measuring the SAME quantity. Raising it whenever a measured row failed
    # the computed test was wrong and the page showed it: all five measured
    # permeability rows came up "direction reversed, this library computes
    # ΔHBD = +0". ΔHBD is a weak proxy for permeability, not a measurement of
    # it, so a row can carry a real Papp and remove no hydrogen-bond donor with
    # nothing contradicted. Lipophilicity is the one place the two quantities
    # coincide -- computed ΔcLogP against measured logD -- and it is exactly
    # where Crippen breaks down on S(VI)/P(V).
    if (grade == "measured" and liability.get("computed_is_same_quantity")
            and not computed and why):
        edge["conflict"] = f"实测支持，但本库算出 {why} —— 方向相反"
    return edge


def build_index(rows):
    """rows -> {liability_id: [ (row_id, edge), ... ]}, best-supported first."""
    index = {}
    for liability in LIABILITIES:
        bucket = []
        for row in rows:
            edge = grade_edge(row, liability)
            if edge:
                bucket.append((row["id"], edge))
        bucket.sort(key=lambda pair: (GRADE_ORDER[pair[1]["grade"]], pair[0]))
        index[liability["id"]] = bucket
    return index
