#!/usr/bin/env python3
"""
Citation registry + evidence tiering for the Bioisostere Hub.

Design rule (the whole point of this file):
    We store ONLY a DOI per citation. Authors / journal / year / volume / pages
    are NEVER hand-typed here -- `verify_refs.py` resolves them from Crossref
    and writes `references_resolved.json`, which the build consumes.

Why: the previous KB hand-typed bibliographic details, and 2 of the 3 citations
that were precise enough to check had wrong article identifiers:
    * FLAT-13 cited "Nat. Commun. 2023, 14, 2418" -> real article is 14, 5608
    * FLAT-14 cited "Angew. Chem. Int. Ed. 2023, 62, e202305022" -> real is e202304246
A hand-typed bibliography rots silently. A DOI either resolves or it does not.

Evidence tiers
--------------
A  一手文献   该等排体本身的合成 / 物性 / SAR 一手数据，DOI 已核。
B  综述锚定   权威综述收录了该等排体，但本库未锚定到报道它的一手文献。
               Δ 性质仍是 RDKit 实算，可信；"用过它的具体分子"请自行回溯综述内引文。
C  存疑       原引文无法复核，或指向的是另一个化学结构。使用前必须自己查。
D  概念提案   de novo 设计构想，无任何文献支撑，未经实验验证。
"""

# ---------------------------------------------------------------------------
# Citation registry: key -> DOI (+ a human label used only for display ordering)
# Every DOI below was resolved against Crossref on 2026-12-31. Run
# `python3 verify_refs.py` to re-check; CI runs it on every push.
# ---------------------------------------------------------------------------
CITATIONS = {
    # --- Anchor reviews -----------------------------------------------------
    "meanwell2011": {
        "doi": "10.1021/jm1013693",
        "kind": "review",
        "note": "生物电子等排体总论，经典条目的主锚点",
    },
    "meanwell2018f": {
        "doi": "10.1021/acs.jmedchem.7b01788",
        "kind": "review",
        "note": "氟与含氟基团专论，卤素/氟代条目的主锚点",
    },
    "meanwell2023": {
        "doi": "10.1021/acs.jafc.3c00765",
        "kind": "review",
        "note": "等排体应用综述（农化/药化通用）",
    },
    "ballatore2013": {
        "doi": "10.1002/cmdc.201200585",
        "kind": "review",
        "note": "羧酸(生物)等排体专论",
    },
    "subbaiah2021": {
        "doi": "10.1021/acs.jmedchem.1c01215",
        "kind": "review",
        "note": "苯环等排体专论，FLAT 家族主锚点",
    },
    "lovering2009": {
        "doi": "10.1021/jm901241e",
        "kind": "primary",
        "note": "Escape from Flatland — Fsp3 与临床成功率",
    },
    "carreira2014": {
        "doi": "10.1021/cr500127b",
        "kind": "review",
        "note": "含四元环螺环合成策略",
    },
    "hernandez2025": {
        "doi": "10.1021/acs.jmedchem.5c01641",
        "kind": "review",
        "note": "数据驱动的苯环等排体全景评估（2025，最新横向对比）",
    },

    # --- FLAT: 3D benzene / pyridine / piperidine isosteres ------------------
    "frank2022": {
        "doi": "10.1038/s41586-022-05290-z",
        "kind": "primary",
        "note": "[3.1.1]propellane -> 间位苯环等排体 BCHep",
    },
    "levterov2023": {
        "doi": "10.1038/s41467-023-41298-3",
        "kind": "primary",
        "note": "2-氧杂双环[2.2.2]辛烷作为苯环等排体（原 KB 文章号 2418 有误，实为 5608）",
    },
    "dibchak2023": {
        "doi": "10.1002/anie.202304246",
        "kind": "primary",
        "note": "3-氮杂双环[3.1.1]庚烷通用合成与性质（原 KB 文章号 e202305022 有误）",
    },
    "kirichok2023": {
        "doi": "10.1002/anie.202311583",
        "kind": "primary",
        "note": "1-氮杂螺[3.3]庚烷作为哌啶等排体",
    },
    "prysiazhniuk2024": {
        "doi": "10.1002/anie.202316557",
        "kind": "primary",
        "note": "螺[3.3]庚烷作为饱和苯环等排体",
    },
    "stashkevych2025": {
        "doi": "10.1002/anie.202517814",
        "kind": "review",
        "note": "吡啶/哌啶双环等排体：合成到应用",
    },
    "denisenko2023": {
        "doi": "10.1039/d3sc05121h",
        "kind": "primary",
        "note": "1,2-双环[2.1.1]己烷作为邻位苯环等排体 —— 注意是 BCHex 而非 BCHep",
    },
    "eaton1970": {
        "doi": "10.1021/ja00724a061",
        "kind": "primary",
        "note": "Ag(I)/Pd(II) 催化立方烷异构化为楔烷（cuneane 唯一合成来源）",
    },
    "wuitschik2006": {
        "doi": "10.1002/anie.200602343",
        "kind": "primary",
        "note": "氧杂环丁烷作为药物发现模块",
    },

    # --- FRNT: main-group / S(VI) frontier ----------------------------------
    "baker2006": {
        "doi": "10.1021/jm0603724",
        "kind": "primary",
        "note": "苯并氧杂硼戊环抗真菌药 AN2690（他伐硼罗）发现",
    },
    "lucking2022": {
        "doi": "10.1002/chem.202201993",
        "kind": "review",
        "note": "砜亚胺类 S(VI) 基团在药化中的机会",
    },
    "tacke1986": {
        "doi": "10.1016/0160-9327(86)90093-1",
        "kind": "review",
        "note": "Sila-substitution 药物设计策略原始论述",
    },

    # --- 2026 curation pass: primary papers for the kb_curated_2026 entries --
    "giraudo2018": {
        "doi": "10.1016/j.ejmech.2018.08.094",
        "kind": "primary",
        "note": "4-羟基-1,2,3-三氮唑作为羧酸等排体骨架",
    },
    "chiodi2026": {
        "doi": "10.1021/acs.jmedchem.6c02769",
        "kind": "primary",
        "note": "gem-二甲基甲醇：显著降脂性的叔丁基等排体",
    },
    "westphal2015": {
        "doi": "10.1002/cmdc.201402502",
        "kind": "primary",
        "note": "叔丁基等排体的物性与 PK 系统评估",
    },
    "mukherjee2017": {
        "doi": "10.1002/cmdc.201700333",
        "kind": "primary",
        "note": "三氟甲基氧杂环丁烷：合成与叔丁基等排体评估",
    },
    "paul2023": {
        "doi": "10.1039/d3sc02695g",
        "kind": "primary",
        "note": "2,5-双环[2.1.1]己烷作为刚性化环戊烷变体",
    },
    "dibchak2025": {
        "doi": "10.1002/anie.202505519",
        "kind": "primary",
        "note": "3-氧杂双环[3.1.1]庚烷作为间位苯环等排体（本库曾误标为 AI 原创提案）",
    },
    "morgenthaler2007": {
        "doi": "10.1002/cmdc.200700059",
        "kind": "primary",
        "note": "氟取代对胺碱性的定量调控，ΔpKa 可外推数据集",
    },
    "zafrani2017": {
        "doi": "10.1021/acs.jmedchem.6b01691",
        "kind": "primary",
        "note": "CF2H 作为「亲脂性氢键供体」，给出 Abraham A 参数",
    },
    "qiu1998": {
        "doi": "10.1021/jm980435l",
        "kind": "primary",
        "note": "2,6-二氟苯酚作为羧酸等排体（GABA 类似物）",
    },
    "burkhard2010": {
        "doi": "10.1002/anie.200907155",
        "kind": "review",
        "note": "氧杂环丁烷在药物发现中的应用综述",
    },
    "fang2024": {
        "doi": "10.1055/s-0043-1775395",
        "kind": "review",
        "note": "BCP 作为苯环等排体的应用综述",
    },

    # --- C 级清查（2026）：为原本无法复核的条目找到的一手文献 -----------------
    "jackson2023": {
        "doi": "10.1021/acs.jmedchem.3c01517",
        "kind": "primary",
        "note": "咪唑啉酮作为酰胺等排体（B3GNT2 抑制剂）",
    },
    "wei2002": {
        "doi": "10.1016/s0960-894x(02)00527-9",
        "kind": "primary",
        "note": "二氟亚甲基膦酸：磷酸酶稳定的磷酸酪氨酸模拟物（Burke 组）",
    },
    "combs2006": {
        "doi": "10.1021/jm0600904",
        "kind": "primary",
        "note": "异噻唑烷酮(IZD)作为磷酸酪氨酸模拟物，PTP1B 抑制剂",
    },
    "huang2016": {
        "doi": "10.1021/acs.jmedchem.6b00306",
        "kind": "primary",
        "note": "布加替尼发现：含二甲基氧化膦的 ALK 抑制剂",
    },
    "kim2002": {
        "doi": "10.1016/s0960-894x(02)00804-1",
        "kind": "primary",
        "note": "硅二醇作为水合酮过渡态模拟：嗜热菌蛋白酶抑制剂（Sieburth 组）",
    },
    "credille2018": {
        "doi": "10.1021/acs.jmedchem.8b01363",
        "kind": "primary",
        "note": "金属结合药效团构效关系（Cohen 组，含羟基吡啶酮）",
    },
    "seo2022": {
        "doi": "10.1021/acs.inorgchem.2c00891",
        "kind": "primary",
        "note": "8-羟基喹啉的金属结合等排体（Cohen 组）",
    },
    "suzuki1999": {
        "doi": "10.1021/jm980565u",
        "kind": "primary",
        "note": "邻氨基苯甲酰胺类 HDAC 抑制剂（MS-275/恩替诺特谱系的源头）",
    },
    "chinthakindi2017": {
        "doi": "10.1002/anie.201610456",
        "kind": "review",
        "note": "磺酰亚胺酰胺在药化与农化中的应用专论",
    },
    "plescia2020": {
        "doi": "10.1016/j.ejmech.2020.112270",
        "kind": "review",
        "note": "硼酸类药物的设计与发现综述",
    },
    "liu2009pdb": {
        "doi": "10.2210/pdb3hh3/pdb",
        "kind": "structure",
        "note": "1,2-二氢-1,2-氮杂硼烷结合于 T4 溶菌酶 L99A 疏水腔的晶体结构"
                "（同组 3HH4 以苯为对照）——这是结构证据，不是药化 SAR 论文",
    },
    "soll1993": {
        "doi": "10.1016/s0960-894x(01)81269-5",
        "kind": "primary",
        "note": "3-羟基环丁烯-1,2-二酮（方酸）作为羧酸等排体",
    },
}


# ---------------------------------------------------------------------------
# Tier definitions (rendered in the UI legend)
# ---------------------------------------------------------------------------
TIERS = {
    "A": {
        "label": "一手文献",
        "badge": "A",
        "color": "#15803d",
        "desc": "有 DOI 的一手文献直接报道了该等排体的合成 / 物性 / SAR，引文已用 Crossref 复核。",
    },
    "B": {
        "label": "综述锚定",
        "badge": "B",
        "color": "#0369a1",
        "desc": "权威综述收录该等排体，但本库未锚定到报道它的一手文献。Δ 性质为 RDKit 实算，仍可信；"
                "具体分子案例请自行回溯综述内引文。",
    },
    "C": {
        "label": "存疑 / 未锚定",
        "badge": "C",
        "color": "#b45309",
        "desc": "原引文无法在 Crossref 复核，或指向的是另一个化学结构。使用前必须自己查文献。",
    },
    "D": {
        "label": "概念提案",
        "badge": "D",
        "color": "#7c3aed",
        "desc": "de novo 设计构想，无文献支撑、未经实验验证。合成前建议先做 DFT 与稳定性评估。",
    },
}


# ---------------------------------------------------------------------------
# Per-row evidence. Rows absent here fall back to DEFAULT_BY_PREFIX.
#   id -> (tier, [citation keys], note or None)
# ---------------------------------------------------------------------------
EVIDENCE = {
    # ---- FLAT (3D benzene isosteres): the set that had real citations ------
    "FLAT-11": ("A", ["frank2022", "subbaiah2021"], None),
    "FLAT-12": (
        "C",
        ["eaton1970"],
        "原 KB 引「Smith, Barbasiewicz / Uchiyama et al., J. Am. Chem. Soc. 2023」，"
        "在 Crossref 未检索到对应文献。楔烷(cuneane)本身的合成可回溯 Eaton 1970 的立方烷异构化；"
        "但「楔烷作为苯环等排体」的药化数据本库未锚定到一手文献。",
    ),
    "FLAT-13": (
        "A",
        ["levterov2023"],
        "原 KB 文章号「Nat. Commun. 2023, 14, 2418」有误，正确为 14, 5608（已修正）。",
    ),
    "FLAT-14": (
        "A",
        ["dibchak2023"],
        "原 KB 文章号「Angew. Chem. Int. Ed. 2023, 62, e202305022」有误，正确为 e202304246（已修正）。",
    ),
    "FLAT-15": ("B", ["stashkevych2025", "subbaiah2021"], None),
    "FLAT-16": (
        "C",
        ["subbaiah2021"],
        "原 KB 引「Mykhailiuk et al., Angew. Chem. Int. Ed. 2025 / Baran et al.」，"
        "未能在 Crossref 定位到报道 1,2-双取代 BCP 的具体文献。骨架与出口向量由 RDKit 实算，"
        "但「1,2-BCP 作为邻位苯环等排体」的文献依据待补。",
    ),
    "FLAT-17": ("A", ["prysiazhniuk2024", "carreira2014"], None),
    "FLAT-18": ("A", ["kirichok2023"], None),
    "FLAT-19": (
        "C",
        ["denisenko2023"],
        "⚠️ 结构与引文不匹配：原 KB 引「Mykhailiuk et al., Chem. Sci. 2023」，该文"
        "（Denisenko et al., 10.1039/d3sc05121h）报道的是 1,2-双环[2.1.1]己烷 (BCHex)，"
        "不是本行的双环[3.1.1]庚烷 (BCHep)。本行等于把 BCHex 的文献依据挪用给了 BCHep。"
        "若你要的是有文献支撑的邻位苯环等排体，请改用 BCHex；BCHep 的 1,2-取代型请自行查证。",
    ),
    "FLAT-20": ("A", ["lovering2009", "meanwell2023"], None),

    # ---- Frontier rows that actually cite the Meanwell fluorine review -----
    "ACID-16": ("B", ["meanwell2018f"], None),
    "HAL-13": ("B", ["meanwell2018f"], None),
    "HAL-14": ("B", ["meanwell2018f"], None),
    "FRNT-10": ("B", ["meanwell2018f"], None),
    "PHOS-03": ("B", ["meanwell2018f"], None),

    "ACID-15": ("B", ["meanwell2011", "meanwell2023"], None),
    "ACID-18": ("B", ["ballatore2013", "meanwell2023"], None),
    "ACID-19": ("B", ["meanwell2011", "ballatore2013"], None),
    "ACID-20": ("B", ["meanwell2011", "meanwell2023"], None),
    "AMIDE-16": ("B", ["meanwell2011", "meanwell2023"], None),
    "AMIDE-17": ("A", ["wuitschik2006"], None),
    "CAT-02": ("B", ["meanwell2011", "meanwell2023"], None),
    "PHOS-02": ("B", ["meanwell2011"], None),

    # ---- Frontier rows whose "citation" was never a citation --------------
    "ACID-17": (
        "C", ["ballatore2013"],
        "原 KB 引「J. Med. Chem. 2023–2025 (Carboxylic Acid Bioisosteres)」——"
        "这是一个年份区间加主题词，不是一条可复核的引文。",
    ),
    "AMIDE-14": (
        "C", ["meanwell2023"],
        "原 KB 引「J. Med. Chem. 2023–2024 (Non-Classical Amide Bioisosteres)」，无法复核。"
        "注：Crossref 中确有一篇 10.1021/acs.jmedchem.3c01517 报道咪唑啉酮作为酰胺等排体，"
        "但本库未核实其与本行描述是否一致，故不升级为 A。",
    ),
    "AMIDE-15": (
        "C", ["meanwell2023"],
        "原 KB 引「J. Med. Chem. 2023–2024」，无卷期页号或作者，无法复核。",
    ),
    "PHOS-04": (
        "C", [], "原 KB 引「J. Med. Chem. (Monoanionic Phosphate Mimics)」，无年份无作者，无法复核。",
    ),
    "CAT-05": (
        "C", [], "原 KB 引「J. Med. Chem. (Non-Hydroxamate HDAC Inhibitors)」，无年份无作者，无法复核。",
    ),

    # ---- FRNT / PHOS / CAT: author named but citation not pinned ----------
    "FRNT-01": (
        "C", [],
        "原 KB 引「Chinthakindi / Lücking, ChemMedChem & ACS Med. Chem. Lett. 2020–2024」，"
        "跨期刊年份区间，未能定位到单篇。",
    ),
    "FRNT-02": ("B", ["lucking2022"], None),
    "FRNT-03": (
        "C", [],
        "原 KB 引「Huang et al., J. Med. Chem. 2016; Finkbeiner et al., J. Med. Chem. 2020」，"
        "Crossref 检索未命中对应的二甲基氧化膦等排体文献。",
    ),
    "FRNT-04": ("A", ["baker2006"], None),
    "FRNT-05": (
        "C", ["meanwell2023"],
        "原 KB 引「Meanwell, J. Med. Chem. 2023; Diaz & Yudin, Nat. Chem.」，后者无年卷页，未复核。",
    ),
    "FRNT-06": (
        "C", [],
        "原 KB 引「Sieburth et al., J. Med. Chem. / Acc. Chem. Res.」，无年卷页。"
        "硅二醇蛋白酶抑制剂确有其事（可见 PDB 1Y3G），但本库未锚定到具体论文。",
    ),
    "FRNT-07": ("B", ["tacke1986"], None),
    "FRNT-08": (
        "C", ["hernandez2025"],
        "原 KB 引「Liu et al., J. Am. Chem. Soc. & J. Med. Chem. (BN-Arene Bioisosteres)」，无法复核。",
    ),
    "FRNT-09": (
        "C", ["carreira2014"],
        "原 KB 引「Bull, Croft & Carreira, Chem. Rev. / J. Med. Chem.」，无年卷页，未定位到单篇。",
    ),
    "PHOS-01": (
        "C", [], "原 KB 引「Burke / Elliott et al., J. Med. Chem. (Phosphate Bioisosteres Review)」，无法复核。",
    ),
    "PHOS-05": (
        "C", [], "原 KB 引「Winum / Supuran, J. Med. Chem. (Sulfamates as Phosphate Bioisosteres)」，无法复核。",
    ),
    "PHOS-06": (
        "C", [], "原 KB 引「Combs et al., J. Med. Chem. 2006 / 2010」，两个年份无卷页，未定位到单篇。",
    ),
    "PHOS-07": (
        "C", [], "原 KB 引「Elliott et al., J. Med. Chem.」，无年卷页，无法复核。",
    ),
    "CAT-01": (
        "C", [], "原 KB 引「Cohen et al., J. Med. Chem. (Metalloenzyme Bioisosteres)」，无年卷页，无法复核。",
    ),
    "CAT-03": (
        "C", ["meanwell2011"], "原 KB 引「Classic MedChem / Meanwell J. Med. Chem.」，为占位符而非引文。",
    ),
    "CAT-04": (
        "C", [], "原 KB 引「Cohen et al., J. Med. Chem.」，无年卷页，无法复核。",
    ),

    # ---- 2026 curation pass: upgrades, now anchored to primary papers -----
    "ACID-12": ("A", ["qiu1998"], "原为占位符出处；2,6-二氟苯酚作为羧酸等排体的一手文献已锚定。"),
    "FLAT-07": ("A", ["denisenko2023"],
                "原为占位符出处。Denisenko et al., Chem. Sci. 2023 报道的正是 1,2-双取代"
                "双环[2.1.1]己烷——即本行结构。注意 FLAT-19（双环[3.1.1]庚烷）此前错误地"
                "挪用了这同一篇文献，那一行仍为 C 级。"),
    "OH-05":   ("A", ["zafrani2017"],
                "CF2H 不只是「小一号的 OH」：Zafrani 等测定其 Abraham 氢键酸度 A 参数，"
                "证明它是一个亲脂性氢键供体——在保留 HBD 功能的同时提高 logD，"
                "这正是 OH 换 CF2H 能同时改善透膜与保活性的原因。"),
    "HAL-12":  ("A", ["zafrani2017", "meanwell2018f"], None),
    "ALK-02":  ("B", ["fang2024", "meanwell2011"], None),
    "ALK-03":  ("B", ["westphal2015"], None),
    "ALK-04":  ("B", ["westphal2015", "burkhard2010"], None),
    "ALK-05":  ("B", ["westphal2015"], None),
    "ALK-06":  ("B", ["westphal2015"], None),
    "ALK-07":  ("B", ["burkhard2010"], None),
    "KET-01":  ("B", ["burkhard2010"], None),
    "RING-10": ("B", ["burkhard2010"], None),
    "FLAT-01": ("B", ["fang2024", "subbaiah2021"], None),

    # ---- 2026 curation pass: new tier-A rows ------------------------------
    "ACID-21": ("A", ["giraudo2018", "ballatore2013"], None),
    "ALK-09":  ("A", ["chiodi2026", "westphal2015"], None),
    "ALK-10":  ("A", ["mukherjee2017", "westphal2015"], None),
    "RING-11": ("A", ["paul2023", "subbaiah2021"], None),
    "FLAT-21": ("A", ["dibchak2025", "frank2022"], None),
    "RING-12": ("A", ["morgenthaler2007"], None),
    "RING-13": ("A", ["morgenthaler2007"], None),

    # ---- de novo claims that turned out to be published --------------------
    "NOVEL-02": ("D", ["dibchak2025"],
                 "⚠️ 这条此前标为「AI 原创概念提案」，但它并非原创：Dibchak et al., "
                 "Angew. Chem. Int. Ed. 2025 已报道 3-氧杂双环[3.1.1]庚烷作为间位苯环等排体。"
                 "已另建 FLAT-21 作为有文献支撑的 A 级条目，本行保留仅为记录这次更正。"),
    # ---- C 级清查（2026）：查到一手文献，升级 -------------------------------
    "AMIDE-14": ("A", ["jackson2023"],
                 "原引文「J. Med. Chem. 2023–2024 (Non-Classical Amide Bioisosteres)」无法复核；"
                 "已锚定到 Jackson et al., J. Med. Chem. 2023, 66, 16120 —— 标题即"
                 "「Imidazolone as an Amide Bioisostere」，与本行完全对应。"),
    "PHOS-01": ("A", ["wei2002"],
                "原引文「Burke / Elliott et al., J. Med. Chem.」无年卷页；"
                "已锚定到 Burke 组 Wei et al., Bioorg. Med. Chem. Lett. 2002, 12, 2781。"),
    "PHOS-06": ("A", ["combs2006"],
                "原引文「Combs et al., J. Med. Chem. 2006 / 2010」无卷页；"
                "已定位到 Combs et al., J. Med. Chem. 2006, 49, 3774。"),
    "FRNT-03": ("A", ["huang2016"],
                "原引文「Huang et al., J. Med. Chem. 2016; Finkbeiner et al., 2020」此前未命中；"
                "实为布加替尼（Brigatinib）发现论文，标题即点明「Phosphine Oxide-Containing」。"),
    "FRNT-06": ("A", ["kim2002"],
                "原引文「Sieburth et al., J. Med. Chem. / Acc. Chem. Res.」无年卷页；"
                "已锚定到 Sieburth 组 Kim et al., Bioorg. Med. Chem. Lett. 2002, 12, 3625"
                "（对应晶体结构 PDB 1Y3G）。"),
    "CAT-01": ("A", ["credille2018"],
               "原引文「Cohen et al., J. Med. Chem.」无年卷页；"
               "已锚定到 Cohen 组 Credille et al., J. Med. Chem. 2018, 61, 10206。"),
    "CAT-04": ("A", ["seo2022"],
               "原引文「Cohen et al., J. Med. Chem.」无年卷页；"
               "已锚定到 Cohen 组 Seo et al., Inorg. Chem. 2022, 61, 7631 —— "
               "标题即「Developing Metal-Binding Isosteres of 8-Hydroxyquinoline」。"),
    "CAT-05": ("A", ["suzuki1999"],
               "原引文「J. Med. Chem. (Non-Hydroxamate HDAC Inhibitors)」无年份无作者；"
               "已锚定到 Suzuki et al., J. Med. Chem. 1999, 42, 3001 —— "
               "邻氨基苯甲酰胺类 HDAC 抑制剂的源头，恩替诺特/西达本胺均出自这一谱系。"),
    "FRNT-01": ("B", ["chinthakindi2017"],
                "原引文是跨期刊年份区间；已锚定到 Chinthakindi & Arvidsson, "
                "Angew. Chem. Int. Ed. 2017, 56, 4100 —— 该官能团的专论综述，非一手 SAR，故为 B 级。"),
    "FRNT-05": ("B", ["plescia2020", "meanwell2023"],
                "原引文「Diaz & Yudin, Nat. Chem.」无年卷页；改锚定到 Plescia & Dömling, "
                "Eur. J. Med. Chem. 2020, 195, 112270（硼酸药物综述）。综述级，故为 B。"),
    "FRNT-08": ("B", ["liu2009pdb", "hernandez2025"],
                "原引文「Liu et al., JACS & J. Med. Chem.」无法复核。现锚定到 Liu 组的晶体结构 "
                "PDB 3HH3：1,2-二氢-1,2-氮杂硼烷结合于 T4 溶菌酶 L99A 疏水腔，同组 3HH4 以苯为对照 —— "
                "这是「BN 替换后仍占同一疏水腔」的直接结构证据，但不是药化 SAR 数据，故为 B 级。"),
    "FLAT-12": ("B", ["hernandez2025", "eaton1970"],
                "「楔烷作为苯环等排体」目前只见于会议摘要，未检索到同行评议的一手论文；"
                "现锚定到 2025 年苯环等排体全景评估综述 + Eaton 1970 的立方烷异构化（楔烷唯一合成来源）。"
                "骨架与几何可信，药化数据请自行查证。"),
    "ACID-08": ("B", ["soll1993", "ballatore2013"],
                "顺带补上：方酸作为羧酸等排体的一手文献为 Soll et al., "
                "Bioorg. Med. Chem. Lett. 1993, 3, 757（3-羟基环丁烯-1,2-二酮）。"
                "该文报道的是方酸本体，本行为其单酰胺衍生物，故列 B。"),

    "NOVEL-17": ("D", ["mukherjee2017"],
                 "本行（3-二氟甲基氧杂环丁烷）仍无文献；但其三氟甲基类似物已由 "
                 "Mukherjee et al., ChemMedChem 2017 合成并评估（见 ALK-10），"
                 "合成可行性因此有旁证，设计思路并不新。"),
}


# Fallback anchors for the 112 "经典药化" rows, which previously all carried the
# auto-filled placeholder "Meanwell J. Med. Chem. / 经典药化文献".
# These are tier B: the review genuinely covers the family, but this KB does not
# claim to have anchored each individual pair to a primary paper.
DEFAULT_BY_PREFIX = {
    "ACID": ("B", ["meanwell2011", "ballatore2013"]),
    "AMIDE": ("B", ["meanwell2011", "meanwell2023"]),
    "EST": ("B", ["meanwell2011"]),
    "KET": ("B", ["meanwell2011"]),
    "UREA": ("B", ["meanwell2011", "meanwell2023"]),
    "FLAT": ("B", ["subbaiah2021", "hernandez2025"]),
    "ARYL": ("B", ["meanwell2011", "subbaiah2021"]),
    "HAL": ("B", ["meanwell2018f"]),
    "ALK": ("B", ["meanwell2011", "meanwell2018f"]),
    "RING": ("B", ["lovering2009", "carreira2014"]),
    "OH": ("B", ["meanwell2011"]),
    "LINK": ("B", ["meanwell2011", "meanwell2023"]),
    "PHOS": ("C", []),
    "FRNT": ("C", []),
    "CAT": ("C", []),
    "NOVEL": ("D", []),
}

PLACEHOLDER_NOTE = (
    "本行原出处为自动填充的占位符（build_hub.py 曾对所有未标注条目 setdefault "
    "「Meanwell J. Med. Chem. / 经典药化文献」），并非真实引文。现锚定到确实涵盖该家族的综述，"
    "等级 B：Δ 性质为 RDKit 实算可信，但「哪个上市药用过这一对」请自行回溯综述内引文。"
)

DENOVO_NOTE = (
    "de novo 概念提案，无文献支撑。Δ 性质与 3D 出口向量为 RDKit 实算，"
    "但成药性、化学稳定性与可合成性均未经验证。投入合成前建议先做 DFT 与代谢稳定性评估。"
)


def evidence_for(entry_id: str, source_type: str) -> dict:
    """Return {tier, citation_keys, note} for a KB row."""
    if entry_id in EVIDENCE:
        tier, keys, note = EVIDENCE[entry_id]
        return {"tier": tier, "citation_keys": list(keys), "note": note}

    prefix = entry_id.rsplit("-", 1)[0]
    tier, keys = DEFAULT_BY_PREFIX.get(prefix, ("C", []))
    if tier == "D":
        note = DENOVO_NOTE
    elif source_type == "经典药化":
        note = PLACEHOLDER_NOTE
    else:
        note = "本库未锚定到可复核的一手文献，使用前请自行查证。"
    return {"tier": tier, "citation_keys": list(keys), "note": note}


# ---------------------------------------------------------------------------
# Honesty flags for the narrative fields.
# success_case / failure_case were generated in bulk (commit 0943866, "Add
# tailored success and failure cases for all 176 bioisostere pairs") and carry
# specific numbers that were never sourced. They stay -- they are useful as
# hypotheses -- but they must not render at the same confidence as the
# RDKit-computed deltas.
# ---------------------------------------------------------------------------
NARRATIVE_FIELDS = ("pros", "cons", "success_case", "failure_case", "pka_note", "exit_vector")

NARRATIVE_DISCLAIMER = (
    "成败案例 / 优缺点 / pKa 批注为模型批量生成的叙述，未逐条核对一手文献，"
    "其中的具体数字（倍数、Å²、%）不应直接引用。Δ 性质、3D 出口向量与结构式为 RDKit 实算。"
)

COMPUTED_FIELDS = (
    "delta_mw", "delta_clogp", "delta_tpsa", "delta_hbd", "delta_hba", "delta_fsp3",
    "exit_distance", "svg_original", "svg_replacement", "mol3d",
)


# ---------------------------------------------------------------------------
# Quarantine: rows removed from the main library on 2026-12-31.
#
# Each was tier C -- its original citation could not be reproduced -- and a
# dedicated literature search then failed to find ANY primary paper reporting
# that specific replacement. The structures are valid and the deltas recompute,
# but this library will not assert that they are known bioisosteres.
#
# They stay in kb_*.py so nothing is lost and so a future citation can restore
# them; build_hub.py excludes them from the KB and writes them to
# quarantine.md instead. To restore one: add it to EVIDENCE with a resolvable
# citation key and delete it from here.
# ---------------------------------------------------------------------------
QUARANTINED = {
    "ACID-17": "6-氮杂尿嘧啶作为羧酸等排体：检索不到任何一手文献。6-氮杂尿嘧啶本身是已知"
               "抗代谢物，但「用它替换羧酸」这一主张本库找不到出处。",
    "AMIDE-15": "丁烯酸内酯作为酰胺/酯等排体：原引文「J. Med. Chem. 2023–2024」无作者无卷页，"
                "专项检索未命中任何报道该替换的论文。",
    "FLAT-16": "1,2-双取代双环[1.1.1]戊烷作为邻位苯环等排体：检索到的 BCP 文献全部是 1,3-双取代。"
               "1,2-取代型 BCP 的合成与等排体评估本库找不到出处。",
    "FLAT-19": "1,2-双环[3.1.1]庚烷作为邻位苯环等排体：原引文（Chem. Sci. 2023）报道的是"
               "双环[2.1.1]己烷，属另一骨架；专项检索也未找到 1,2-BCHep 的文献。"
               "若需有文献支撑的邻位苯环等排体，用 FLAT-07（1,2-BCHex，A 级）。",
    "PHOS-04": "羧甲氧基(-OCH2COOH)作为磷酸等排体：最接近的是 Tong et al., J. Biol. Chem. 1998 "
               "(doi:10.1074/jbc.273.32.20238) 的羧甲基苯丙氨酸，但那是 Ar-CH2COOH，少一个氧，与本行不是同一基团。"
               "不拿近似文献冒充出处。",
    "PHOS-05": "氨磺酸酯(-OSO2NH2)作为磷酸等排体：检索到的氨磺酸酯文献都是类固醇硫酸酯酶/碳酸酐酶"
               "抑制剂（作为不可逆弹头或锌结合基），不是「磷酸单酯等排体」这一用法。",
    "PHOS-07": "α-羟基膦酸作为磷酸等排体：原引文「Elliott et al., J. Med. Chem.」无年卷页，"
               "专项检索未命中。",
    "FRNT-09": "3,3-硫杂环丁烷-1,1-二氧化物作为酮羰基等排体：只检索到该环系的合成方法学论文，"
               "未找到将其作为羰基等排体评估的药化文献。",
    "CAT-03": "吲哚啉-2-酮作为邻苯二酚等排体：这个配对本身存疑（二者电子性质与金属螯合能力差异很大），"
              "且检索不到支持该替换的文献。",
}
