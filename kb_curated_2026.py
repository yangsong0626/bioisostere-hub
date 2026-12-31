#!/usr/bin/env python3
"""
Tier-A additions (2026 curation pass).

Every entry here was added under one rule: a primary paper reports this exact
replacement, its DOI resolves on Crossref, and the chemistry is actually
makeable with published routes or catalogue building blocks. Nothing in this
file is a concept proposal -- those live in kb_denovo.py and are tier D.

Each entry names its citation key from references.py; `evidence_for()` assigns
the tier, so the DOI is the single source of truth for the bibliography.

Selection angles, for the record:
  * 药化   — does it fix a named liability (logP, pKa, metabolic soft spot,
             acyl glucuronidation, hERG) that the existing library leaves open?
  * 有机   — is there a published, scalable route, or a catalogue building block?
  * 计算   — does it change exit-vector geometry / Fsp3 / pKa in a way RDKit can
             quantify, so the card carries a number rather than an adjective?
"""

CURATED_2026_KB = [
    # =========================================================================
    # 羧酸：库里 20 个等排体没有一个是 click 化学可及的芳香酸性杂环
    # =========================================================================
    {
        "id": "ACID-21", "category": "1. 羧酸 (-COOH)", "is_frontier": True,
        "original_name": "羧酸 (-COOH)", "original_smiles": "*C(=O)O",
        "replacement_name": "4-羟基-1,2,3-三氮唑 (4-Hydroxytriazole)",
        "replacement_smiles": "*n1nnc(O)c1",
        "goals": ["阻断代谢", "专利突破", "提透膜性/BBB"],
        "pka_note": "酸性 OH，pKa 落在羧酸区间（环上 N 使 C4-OH 显著酸化）；酸性来自羟基而非环 NH",
        "exit_vector": "平面五元杂环，酸性中心（C4-OH）相对连接点的向量比四氮唑更接近羧酸的 C–OH",
        "pros": "可由叠氮-炔 click 一步装配，区域选择性由催化剂控制，砌块易得；"
                "避免四氮唑合成所需的叠氮化物/高温条件；彻底规避酰基葡萄糖醛酸化",
        "cons": "N1 取代位点决定酸性与构象，异构体需分离确证；"
                "三氮唑本身是高频代谢惰性骨架，但 4-OH 可能被硫酸化/葡萄糖醛酸化（酚式结合）",
        "sa_difficulty": "易",
        "drug_case": "Giraudo 等在 EJMC 2018 中作为羧酸等排体骨架系统评估",
        "citation_keys": ["giraudo2018", "ballatore2013"],
    },

    # =========================================================================
    # 叔丁基：库里有 BCP / 1-Me-cPr / 3-Me-oxetane / 1-CF3-cPr / SiMe3，
    # 缺最便宜的一个（叔醇）和 CF3-氧杂环丁烷
    # =========================================================================
    {
        "id": "ALK-09", "category": "9. 烷基与支链基团", "is_frontier": True,
        "original_name": "叔丁基 (-tBu)", "original_smiles": "*C(C)(C)C",
        "replacement_name": "gem-二甲基甲醇 (-C(CH3)2OH)", "replacement_smiles": "*C(C)(C)O",
        "goals": ["提水溶性", "降cLogP", "阻断代谢"],
        "pka_note": "中性叔醇（pKa ~18），非离子化；提供一个 HBD + 一个 HBA",
        "exit_vector": "与叔丁基近乎等体积等形状（C→O 键长差 ~0.1 Å），空间占位几乎不变",
        "pros": "体积几乎不变（本库片段模型 ΔMW +2.0）而脂性显著下降（片段 ΔcLogP −1.27），是库里「降脂性 / 体积改变」比值最高的叔丁基替换；"
                "直接封堵叔丁基最常见的 CYP 羟化软点（tBu→CH2OH→COOH 代谢级联）；"
                "格氏/有机锂加成到酮或酯即可，一步到位，原料最便宜",
        "cons": "引入一个 HBD，可能抵消部分透膜增益；叔醇在强酸条件下有脱水风险；"
                "若口袋本来靠叔丁基的纯疏水接触，加羟基会损失结合能",
        "sa_difficulty": "易",
        "drug_case": "Chiodi 等 2026 年 J. Med. Chem. 系统评估：保持形状、显著降脂性的叔丁基等排体",
        "citation_keys": ["chiodi2026", "westphal2015"],
    },
    {
        "id": "ALK-10", "category": "9. 烷基与支链基团", "is_frontier": True,
        "original_name": "叔丁基 (-tBu)", "original_smiles": "*C(C)(C)C",
        "replacement_name": "3-(三氟甲基)氧杂环丁烷-3-基 (3-CF3-Oxetanyl)",
        "replacement_smiles": "*C1(C(F)(F)F)COC1",
        "goals": ["阻断代谢", "降cLogP", "专利突破"],
        "pka_note": "中性；氧杂环丁烷氧为弱 HBA（碱性低于四氢呋喃，被 CF3 进一步拉低）",
        "exit_vector": "四元环 + CF3 组合出与叔丁基相当的三维占位，但环氧原子指向侧面",
        "pros": "把氧杂环丁烷的降脂性/增溶与 CF3 的代谢惰性叠在同一个碳上；"
                "CF3 吸电子显著压低氧杂环丁烷氧的碱性，缓解其酸性条件下开环的老问题",
        "cons": "合成比 3-甲基氧杂环丁烷难，砌块贵；"
                "四元环张力仍使其在强酸/路易斯酸条件下不如 tBu 稳健",
        "sa_difficulty": "中",
        "drug_case": "Mukherjee 等 ChemMedChem 2017 合成并作为叔丁基等排体评估",
        "citation_keys": ["mukherjee2017", "westphal2015"],
    },

    # =========================================================================
    # 环戊烷：库里 10 类饱和环等排体里，环戊烷一个替换都没有
    # =========================================================================
    {
        "id": "RING-11", "category": "10. 饱和脂环与含氮环", "is_frontier": True,
        "original_name": "环戊烷 (1,3-Cyclopentylene)", "original_smiles": "[1*]C1CCC([2*])C1",
        "replacement_name": "2,5-双环[2.1.1]己烷 (2,5-BCHex)",
        "replacement_smiles": "C12C([1*])CC(C1[2*])C2",
        "goals": ["逃离平面/提Fsp3", "阻断代谢", "专利突破"],
        "pka_note": "中性烃骨架",
        "exit_vector": "两个取代基分别落在二碳桥与一碳桥上（均非桥头），"
                       "把环戊烷的假旋转构象锁死成单一刚性取向",
        "pros": "环戊烷的假旋转（pseudorotation）让取代基方向在溶液里不断翻转，结合时要付构象熵代价；"
                "2,5-BCHex 把同样的出口向量固定下来，是少数直接针对「柔性环」而非「平面环」的等排体；"
                "桥环骨架同时抬高 Fsp³ 并封堵环戊烷易被 CYP 羟化的亚甲基",
        "cons": "两个立体中心，需控制 exo/endo 与对映纯度；"
                "刚性是双刃剑——方向锁错就彻底失活，上之前最好先做构象叠合",
        "sa_difficulty": "难",
        "drug_case": "Paul 等 Chem. Sci. 2023 作为「刚性化环戊烷变体」报道并测定物性",
        "citation_keys": ["paul2023", "subbaiah2021"],
    },

    # =========================================================================
    # 间位苯环：3-氧杂-BCHep 此前被本库标为「AI 原创提案」，其实 2025 年已发表
    # =========================================================================
    {
        "id": "FLAT-21", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "间位苯环 (1,3-Phenylene)", "original_smiles": "[1*]c1cccc([2*])c1",
        "replacement_name": "3-氧杂双环[3.1.1]庚烷 (3-oxa-BCHep)",
        "replacement_smiles": "[1*]C12CC([2*])(C1)COC2",
        "goals": ["逃离平面/提Fsp3", "提水溶性", "阻断代谢", "专利突破"],
        "pka_note": "中性；环醚氧为 HBA，碱性弱于四氢呋喃",
        "exit_vector": "在 BCHep 的间位出口向量上再嵌一个氧，既保持 ~120° 几何又把 TPSA 抬上来",
        "pros": "兼得 BCHep 的间位几何与醚氧的增溶；相对全碳 BCHep 明显降脂性；"
                "2025 年已有通用合成路线，不再是概念",
        "cons": "缩醛样 C–O–C 位于张力桥环中，强酸条件稳定性需确认；砌块仍属新品，成本高",
        "sa_difficulty": "难",
        "drug_case": "Dibchak 等 Angew. Chem. Int. Ed. 2025 报道合成并评估为间位苯环等排体",
        "citation_keys": ["dibchak2025", "frank2022"],
        "supersedes": "NOVEL-02",
    },

    # =========================================================================
    # 胺碱性调控：库里有 4,4-二氟哌啶，但没有把「氟的位置 = ΔpKa」这条定量规则做出来
    # =========================================================================
    {
        "id": "RING-12", "category": "10. 饱和脂环与含氮环", "is_frontier": True,
        "original_name": "哌啶 (Piperidine)", "original_smiles": "*N1CCCCC1",
        "replacement_name": "3-氟哌啶 (3-Fluoropiperidine)", "replacement_smiles": "*N1CC(F)CCC1",
        "goals": ["调pKa/降hERG", "阻断代谢", "降cLogP"],
        "pka_note": "β-位氟经诱导效应把哌啶 pKa 拉低约 1.5–2 个单位（4-位氟约 −1.5，3-位更强）；"
                    "氟离氮越近降得越多，这是可预先算、可定量设计的一条规则",
        "exit_vector": "环几何不变，仅轴向/平伏氟改变偶极与局部静电势",
        "pros": "在不改变分子形状的前提下精确下调碱性——降 hERG、降磷脂沉积、降碱性胺的组织蓄积；"
                "ΔpKa 可由氟的位置连续调节，比「换成吗啉」这种粗粒度操作可控得多；"
                "3-氟哌啶砌块是大宗商品，外消旋与单一对映体都买得到",
        "cons": "引入一个立体中心，两个对映体 pKa 相同但构象偏好与靶点契合可能差很多；"
                "降太多碱性会丢掉原本靠质子化盐桥的结合力",
        "sa_difficulty": "易",
        "drug_case": "Morgenthaler 等 ChemMedChem 2007 的胺碱性调控系统研究，给出可外推的 ΔpKa 数据集",
        "citation_keys": ["morgenthaler2007"],
    },
    {
        "id": "RING-13", "category": "10. 饱和脂环与含氮环", "is_frontier": True,
        "original_name": "吡咯烷 / 氮杂环丁烷 (Pyrrolidine)", "original_smiles": "*N1CCCC1",
        "replacement_name": "3,3-二氟氮杂环丁烷 (3,3-Difluoroazetidine)",
        "replacement_smiles": "*N1CC(F)(F)C1",
        "goals": ["调pKa/降hERG", "降cLogP", "阻断代谢"],
        "pka_note": "两个 β-氟叠加，把环胺 pKa 压到近中性（较吡咯烷低约 4 个单位），"
                    "生理 pH 下基本不质子化",
        "exit_vector": "四元环，比吡咯烷更小更平；偕二氟把该碳彻底变成代谢惰性点",
        "pros": "一步把强碱性仲胺变成几乎中性的氮——对 hERG 与 Ames 阳性胺是最直接的解；"
                "同时封堵氮杂环丁烷 3-位这个 CYP 羟化热点；砌块商品化",
        "cons": "碱性几乎全失，若盐桥是主要结合贡献就会塌；"
                "四元环胺的化学稳定性与亲核性都弱于吡咯烷，后续官能团化更难",
        "sa_difficulty": "易",
        "drug_case": "Morgenthaler 等 ChemMedChem 2007：偕二氟对环胺碱性的定量压制",
        "citation_keys": ["morgenthaler2007"],
    },
]
