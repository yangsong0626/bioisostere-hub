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
    # --- 2026 swarm pass: acidic / phosphate -------------------------------
    "alle2023": {"doi": "10.1016/j.bmcl.2023.129363", "kind": "primary",
                 "note": "含氟羧酸等排体的构效-性质关系；HFIP 与双CHF2甲醇的配对实测"},
    "wang2024": {"doi": "10.1002/anie.202410699", "kind": "primary",
                 "note": "FSO2NCO 双击：羧酸→N-酰基磺酰胺，96 孔板建库（方法学，无性质配对）"},
    "wilding2021": {"doi": "10.1016/j.bmcl.2021.128050", "kind": "primary",
                    "note": "次膦酸三肽 ERAP1 抑制剂，立体选择性路线"},
    "zhuang2022": {"doi": "10.1039/d2cc01783k", "kind": "primary",
                   "note": "次膦酸作四面体过渡态模拟：TTLL 聚甘氨酸化酶"},
    "datta2025": {"doi": "10.1039/d5cc00348b", "kind": "primary",
                  "note": "siRNA 5'-乙烯基膦酸：E 可以 Z 不行，6'-同系物令两者等效"},
    "brickute2021": {"doi": "10.1039/d1ra00205h", "kind": "primary",
                     "note": "5'-方酸单酯作磷酸等排体；进得去但扣不住"},
    "berney2021": {"doi": "10.1016/j.bmc.2021.116369", "kind": "primary",
                   "note": "硫代方酰胺抑制锌依赖核酸酶 SNM1A，系列最强"},
    "kiani2025": {"doi": "10.1002/cbic.202400938", "kind": "primary",
                  "note": "L-OMT 结合 SHP2 C-SH2，而 F2Pmp（PHOS-01）在同位点完全失效"},
    "borhade2015": {"doi": "10.1002/cmdc.201402497", "kind": "primary",
                    "note": "酰基磺酰亚胺酰胺：实测 pKa 5.9-7.6 的羧酸等排体"},

    # --- 2026 swarm pass: amide / ester / ketone ---------------------------
    "kang2023": {"doi": "10.1039/d2ra06988a", "kind": "primary",
                 "note": "N-氰基亚砜亚胺作非经典酰胺等排体：氢键受体升级（NMR + FT-IR）"},
    "rahman2024": {"doi": "10.1021/acsmedchemlett.4c00009", "kind": "primary",
                   "note": "咪唑作酰胺等排体：唯一保住供体的那一个；A50 7.0→2.0 µM"},
    "kim2025": {"doi": "10.1002/asia.202500925", "kind": "primary",
                "note": "神经酰胺配对 1,4/1,5-三氮唑：读出靶点要反式还是顺式"},
    "lampkin2021": {"doi": "10.1021/acs.joc.1c02373", "kind": "primary",
                    "note": "硫代酰胺骨架修饰的氢键与几何效应量化"},
    "verma2018": {"doi": "10.1039/c7sc04671e", "kind": "primary",
                  "note": "硫代酰胺大环：血清 t½ 36 h vs 西仑吉肽 12 h"},
    "fiore2022": {"doi": "10.1039/d1cb00229e", "kind": "primary",
                  "note": "硫代酰胺进 β-发夹的结构后果是位点依赖的（硫代酰胺的限制来源）"},
    "tan2025": {"doi": "10.1038/s41557-024-01730-7", "kind": "primary",
                "note": "催化二氟卡宾插入环氧 → α,α-二氟氧杂环丁烷（等排性主张基于计算）"},
    "zhang2022": {"doi": "10.1002/chem.202200280", "kind": "primary",
                  "note": "X-H 直接 gem-二氟烯基化：曲美布汀酯羰基定点替换"},
    "finkbeiner2020": {"doi": "10.1021/acs.jmedchem.0c00407", "kind": "review",
                       "note": "氧化膦的药化视角（Perspective，含含磷伊马替尼配对数据）"},
    "ecker2022": {"doi": "10.1021/acsmedchemlett.2c00114", "kind": "primary",
                  "note": "默克全库配对分子对实测 EPSA：若干常用酰胺等排体「几乎没有好处」"},

    # --- 2026 swarm pass: metabolic blockers / F pKa tuning ----------------
    "wu2021": {"doi": "10.1021/acs.accounts.1c00252", "kind": "review",
               "note": "二氟甲硫基化试剂工具箱（Account）；SCF2H 是亲脂性氢键供体"},
    "rodriguez2020": {"doi": "10.1021/acs.jmedchem.0c00909", "kind": "primary",
                      "note": "γ-分泌酶调节剂 RO7101556：三氟乙氧基作非常规苯环等排体"},
    "johnson2020": {"doi": "10.1021/acs.jmedchem.9b01877", "kind": "review",
                    "note": "含氟化合物的代谢与药剂学（氟代条目的辅锚点）"},
    "schneider2021": {"doi": "10.1007/s00228-021-03202-0", "kind": "primary",
                      "note": "氘代丁苯那嗪在强 CYP2D6 抑制下的临床 PK（氘代的硬数据）"},
    "dimartino2023": {"doi": "10.1038/s41573-023-00703-8", "kind": "review",
                      "note": "氘在药物发现中的进展（DKIE 敏感度排序的来源，开放获取）"},
    "wrobleski2019": {"doi": "10.1021/acs.jmedchem.9b00444", "kind": "primary",
                      "note": "地夫可替尼（BMS-986165）发现；酰胺氮 CD3 的选择性理由见 dimartino2023"},
    "anderson2012": {"doi": "10.1021/jm300491y", "kind": "primary",
                     "note": "UT-B 抑制剂 3k 带 1,1-二氟乙基；40 倍是化合物层面不是基团层面"},
    "eidam2018": {"doi": "10.1021/acsmedchemlett.8b00035", "kind": "primary",
                  "note": "GSK3179106 肠道限制型 RET 抑制剂，携带 CF3-叔丁基（无 Clint 数据）"},

    # --- 2026 swarm pass: saturated 3D arene surrogates --------------------
    "wiesenfeldt2023": {"doi": "10.1038/s41586-023-06021-8", "kind": "primary",
                        "note": "通用立方烷合成：首次实现邻位/间位/对位苯环的立方烷替换"},
    "adak2026": {"doi": "10.1021/jacs.6c05064", "kind": "primary",
                 "note": "[2]梯烷作邻位苯环等排体（位号模式本库为推断，见 FLAT-24 的 cons）"},
    "smyrnov2023": {"doi": "10.1002/chem.202302454", "kind": "primary",
                    "note": "星烷-1,5-二羧酸二甲酯多克级合成（单次 50 g）"},
    "smyrnov2024": {"doi": "10.1021/acs.orglett.4c01645", "kind": "primary",
                    "note": "星烷作邻位苯环模拟的拓扑精确性与笼稳定性"},
    "macallister2026": {"doi": "10.1039/d6sc04786f", "kind": "primary",
                        "note": "1,3-金刚烷间位芳环等排体（GSK 合作）；溶解度改善但代谢稳定性未改善"},
    "ren2026": {"doi": "10.1002/anie.7845758", "kind": "primary",
                "note": "光催化跨环迁移到 1,2,4-三取代 BCH；BCH-奥拉帕利优选对映体超过奥拉帕利"},
    "denisenko2023nc": {"doi": "10.1038/s41557-023-01222-0", "kind": "primary",
                        "note": "2-氧杂双环[2.1.1]己烷作邻位苯基等排体；四个配对分子对（洛美他派那对走反）"},
    "smith2023": {"doi": "10.1021/jacs.3c03207", "kind": "primary",
                  "note": "Ag(I) 催化立方烷→楔烷；logP/溶解度/pKa 三者对比"},
    "fujiwara2024": {"doi": "10.1002/chem.202303548", "kind": "primary",
                     "note": "1,3-楔烷作间位苯环的生物学评价"},
    "epplin2022": {"doi": "10.1038/s41467-022-33827-3", "kind": "primary",
                   "note": "[2]梯烷作间位芳环与刚性化环己烷；配对 ADME 无可观察差异"},
    "diepers2024": {"doi": "10.3762/bjoc.20.78", "kind": "review",
                    "note": "邻位与间位苯环等排体的出口向量几何 + 配对 ADME 汇总表（开放获取）"},

    # --- 2026 swarm pass: linkers / conformational control -----------------
    "letsios2026": {"doi": "10.1039/d6cb00127k", "kind": "primary",
                    "note": "丁二炔 PROTAC 连接子：DC50 35 nM vs MZ1 200 nM，SPR α=31.1，自带拉曼标签"},
    "pierri2024": {"doi": "10.1016/j.bmcl.2024.129861", "kind": "primary",
                   "note": "1,4-环己基 PROTAC 连接子的立体翻转：反式更协同，二元 SPR 会挑错赢家"},

    # --- 2026 swarm pass: heteroatom frontier ------------------------------
    "greenwood2025": {"doi": "10.1021/acs.jmedchem.4c02714", "kind": "primary",
                      "note": "硫亚胺物理化学与体外参数全景（开放获取）；硫的碱性阶梯 2.5/4.8/10.1"},
    "deng2023": {"doi": "10.1021/acs.joc.3c01614", "kind": "primary",
                 "note": "CF3SF4 对标准胺 pKa 与 logD 的影响（付费，本库未读到数值）"},
    "wallach2026": {"doi": "10.1021/acs.jmedchem.5c02700", "kind": "primary",
                    "note": "SePP 含硒多药理学分子；硫族行走 呋喃→噻吩→硒吩"},
    "giovannuzzi2024": {"doi": "10.1021/acs.jmedchem.4c01516", "kind": "primary",
                        "note": "苯并氧硼杂环己烯 hCA 加合物晶体：同锌结合模式、不同取向"},
    "kazmi2023": {"doi": "10.1021/acs.jmedchem.3c01194", "kind": "primary",
                  "note": "半硼萘类：硼 pKa 5.5/7.4/>14 旋钮；注意其「无口服含硼药」表述有误（伊沙佐米）"},
    "liu2020": {"doi": "10.1021/acs.jmedchem.9b01518", "kind": "primary",
                "note": "Taniborbactam（VNRX-5133）发现"},
    "krajnc2019": {"doi": "10.1021/acs.jmedchem.9b00911", "kind": "primary",
                   "note": "双环硼酸酯 VNRX-5133 同时抑制金属型与丝氨酸型 β-内酰胺酶"},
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
    "FLAT-09": ("A", ["pierri2024"],
                "C→A 升级（2026 swarm）。此前走 DEFAULT_BY_PREFIX 的默认档。"
                "Pierri et al., BMCL 2024 在 LRRK2 降解剂 XL01126 上做了本基团最干净的构象配对："
                "**反式异构体是更好、也更协同的降解剂，尽管二元亲和力明显更弱**；"
                "机制由高分辨共晶解出 —— 反式采取刚性的「伸出」构象，顺式则**塌回成折叠构象**，"
                "带一套分子内接触加上与 VHL 的长程接触。沿着截短系列一路到裸 VHL 配体，反式在 VHL 上**始终更弱**。"
                "所以：一个立体中心翻转、原子数与分子式都不变，就能翻转连接子构象并颠倒二元/三元的排序。"
                "**结论是这个连接子选择不能靠二元数据排序** —— 二元 SPR 会挑中输家。"
                "限制：单一靶点（LRRK2/VHL）；定量 α 与 DC50 在 Elsevier 付费墙后，本库只采信摘要 + 晶体学主张。"),
    "FLAT-11": ("A", ["frank2022", "subbaiah2021"],
                "**方向修正（2026 swarm）：这个基团常被当作「刚性化」来卖，实测恰恰相反。**"
                "Frank et al., Nature 2022 测得绕 BCHep-取代基键的转动位垒 ΔG‡ = **1.5 kcal/mol**，"
                "而母体芳环是 **12 kcal/mol** —— BCHep **保住出射矢量、同时抹掉了构象偏好**。"
                "想要适应性结合时这是优点；原来那个芳环转子在干活时这是灾难。"
                "几何（vs 计算间位芳环）：Δφ = 0-7°、Δθ = 3-11°，近乎精确匹配，"
                "这是 BCP/立方烷（只能做对位）做不到的。"
                "同篇另有：人与小鼠肝微粒体 CLint 降低、Caco-2 改善、"
                "BCHep-URB597 对 CYP1A2 弱 7 倍、对 CYP2C9 弱 3 倍。"
                "凡本库标为「构象控制」的条目都该带一个方向字段（限制 / 释放 / 仅保矢量），否则会教错东西。"),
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
        "B",
        ["stashkevych2025", "subbaiah2021"],
        "**已从隔离区恢复（2026 swarm）。**原 KB 引「Mykhailiuk et al., Angew. Chem. Int. Ed. 2025 "
        "/ Baran et al.」无卷页，v2.3 隔离它的理由是「检索到的 BCP 文献全部是 1,3-双取代」—— "
        "那在当时是对的，但那条引文其实指向了一篇真实论文。"
        "Stashkevych et al., Angew. Chem. Int. Ed. 2025, 64, e202517814 明确报道了"
        "「此前**几乎无法获得**的 1,2-二取代双环[1.1.1]戊烷 —— 邻位苯环的饱和类似物」，"
        "经 KOtBu/I2/CO2 对环状烯基胺的环化（氮杂系列可放大到 20 g）结合**氮删除**策略获得。"
        "记 B 而不是 A：该文的**生物学验证做在 2-氮杂双环[2.2.2]辛烷上（本库已有 FLAT-15，同一引文）**，"
        "1,2-BCP 在文中只是一个合成可及性结果，**本库未找到它的任何实测性质**。"
        "几何（本库 40 构象 MMFF94 实算）：1.56 Å / 3.67 Å / **98.9°**，"
        "明显宽于 cis-2,3-[2]梯烷（64.2°）与星烷-1,5（63.5°）—— 这是较松的邻位模拟，"
        "为**合成便利与 BCP 供应链复用**而选，不为几何保真而选；"
        "若邻位夹角是承重的，先试 FLAT-24 或 FLAT-25。",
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
    "AMIDE-15": (
        "C", ["meanwell2023"],
        "原 KB 引「J. Med. Chem. 2023–2024」，无卷期页号或作者，无法复核。",
    ),
    "PHOS-04": (
        "C", [], "原 KB 引「J. Med. Chem. (Monoanionic Phosphate Mimics)」，无年份无作者，无法复核。",
    ),

    # ---- FRNT / PHOS / CAT: author named but citation not pinned ----------
    "FRNT-02": ("A", ["lucking2022", "greenwood2025"],
                "B→A 升级（2026 swarm）。Greenwood et al., J. Med. Chem. 2025, 68, 4079（开放获取）"
                "给出本基团全套实测：pKaH **4.8**（磺酰亚胺 2.4-2.5，硫亚胺 10.1 —— "
                "三者构成一把可调碱性阶梯）、hNE 类似物 logD 1.7、溶解度 94 µg/mL、"
                "hPPB **46.9%**（系列最低）、PAMPA **0.046**（该对比中最透膜）、"
                "pH 1/4/7.4/10 下 3 天 40 °C **<0.5% 分解**。"
                "定位：**NH-硫亚胺（FRNT-12）那个更稳、碱性更弱、更透膜的兄弟**。"
                "（另记：本库没有「磺酰二亚胺酰胺 sulfondiimidamide」这一行；"
                "该基团目前唯一可及的来源是 Ball, Chem 2022 的 3 页评论，无任何定量数据，按本库规则不收。）"),
    "FRNT-04": ("A", ["baker2006"], None),
    "FRNT-07": ("B", ["tacke1986"], None),
    "FRNT-09": (
        "C", ["carreira2014"],
        "原 KB 引「Bull, Croft & Carreira, Chem. Rev. / J. Med. Chem.」，无年卷页，未定位到单篇。",
    ),
    "PHOS-05": (
        "C", [], "原 KB 引「Winum / Supuran, J. Med. Chem. (Sulfamates as Phosphate Bioisosteres)」，无法复核。",
    ),
    "PHOS-07": (
        "C", [], "原 KB 引「Elliott et al., J. Med. Chem.」，无年卷页，无法复核。",
    ),
    "CAT-03": (
        "C", ["meanwell2011"], "原 KB 引「Classic MedChem / Meanwell J. Med. Chem.」，为占位符而非引文。",
    ),

    # ---- 2026 curation pass: upgrades, now anchored to primary papers -----
    "ACID-12": ("A", ["qiu1998"], "原为占位符出处；2,6-二氟苯酚作为羧酸等排体的一手文献已锚定。"),
    "FLAT-07": ("A", ["denisenko2023", "diepers2024"],
                "原为占位符出处。Denisenko et al., Chem. Sci. 2023 报道的正是 1,2-双取代"
                "双环[2.1.1]己烷——即本行结构。注意 FLAT-19（双环[3.1.1]庚烷）此前错误地"
                "挪用了这同一篇文献，那一行已隔离。"
                "**配对数据补全（2026 swarm，两路独立检索收敛到同一篇，也反证了本次改挂是对的）**："
                "X-ray 对缬沙坦/替米沙坦晶体中的邻位苯环：取代碳间距 **3.05-3.19 Å** vs 邻位苯 3.04-3.10 Å（几乎相同）、"
                "出口向量碳间距 1.56 Å vs 1.39-1.41 Å、平面角 φ **61-65°** vs 55-57°、"
                "二面角 |θ| **56-59°** vs **7-8°** —— 保住邻位向量同时离开平面，这正是全部意义。"
                "五个药物/农药配对的 cLogP 降 **0.7-1.2**；溶解度 5→14 µM（考尼伐坦）、3→18 µM（洛美他派）、11→35 µM（啶酰菌胺）。"
                "**失败数据同样要写**：代谢稳定性在 5 对里有 4 对**变差**（联苯吡菌胺与氟唑菌酰胺 t½ 降 2-3 倍）；"
                "联苯吡菌胺溶解度 30→4 µM；三个杀菌剂类似物对黑曲霉效价均**低于**母体；化合物以外消旋体测试；"
                "几何主张只基于 3 个 BCH 晶体结构。作者明言：**靠 π-堆积的苯环不耐受这个替换**。"),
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
    "PHOS-01": ("A", ["wei2002", "kiani2025"],
                "原引文「Burke / Elliott et al., J. Med. Chem.」无年卷页；"
                "已锚定到 Burke 组 Wei et al., Bioorg. Med. Chem. Lett. 2002, 12, 2781。"
                "**适用范围警告（2026 swarm）**：Kiani et al., ChemBioChem 2025 报道 F2Pmp "
                "在 SHP2 的 C-SH2 结构域上**把结合完全消除**，而 O-丙二酰酪氨酸（本库 PHOS-12）有效；"
                "作者据此指出 F2Pmp「不是 SH2 结构域的通用结合体，这挑战了既有认知」。"
                "**A 级指「有一手文献支撑该替换」，不指「普遍适用」。**"),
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
    "FLAT-12": ("C", ["hernandez2025", "eaton1970"],
                "**已隔离**：本库把楔烷的 SMILES 画成了立方烷（六个环全是四元环），"
                "取代模式与向量类别也随之错，Δ 性质和 3D 出口向量都是按错的骨架算出来发布的。"
                "它实际画的结构现为 FLAT-22，它想要的结构现为 FLAT-30。详见 quarantine.md。"),
    "ACID-08": ("B", ["soll1993", "ballatore2013"],
                "顺带补上：方酸作为羧酸等排体的一手文献为 Soll et al., "
                "Bioorg. Med. Chem. Lett. 1993, 3, 757（3-羟基环丁烯-1,2-二酮）。"
                "该文报道的是方酸本体，本行为其单酰胺衍生物，故列 B。"),

    "NOVEL-17": ("D", ["mukherjee2017"],
                 "本行（3-二氟甲基氧杂环丁烷）仍无文献；但其三氟甲基类似物已由 "
                 "Mukherjee et al., ChemMedChem 2017 合成并评估（见 ALK-10），"
                 "合成可行性因此有旁证，设计思路并不新。"),
    # ---- 2026 swarm pass (41 rows) ----------------------------------------
    "ACID-22": ("A", ["alle2023", "ballatore2013"], None),
    "ACID-23": ("A", ["alle2023"], None),
    "ACID-24": ("B", ["wang2024"],
                "化学证据是一手且强（FSO2NCO 双击建库），但该文**未测 pKa / logD 配对**，"
                "等排性的性质主张是由酰基磺酰胺类推的，不是本篇实测。化学 A 级、性质 B 级，故整体记 B。"),
    "ACID-25": ("A", ["borhade2015"], "2015 年，在本库偏好的 2020-2026 窗口外；九个芳基化合物，无体内数据。"),
    "PHOS-08": ("A", ["wilding2021", "zhuang2022"], None),
    "PHOS-09": ("A", ["datta2025"], None),
    "PHOS-10": ("A", ["brickute2021"], None),
    "PHOS-11": ("A", ["berney2021"], None),
    "PHOS-12": ("A", ["kiani2025"],
                "这一条直接挑战本库 PHOS-01（F2Pmp，A 级）：同一位点上 F2Pmp 把结合完全消除。"
                "A 级指「有一手文献支撑该替换」，不指「普遍适用」。"),
    "AMIDE-18": ("A", ["kang2023"], None),
    "AMIDE-19": ("A", ["rahman2024"],
                 "论文内部不一致：引言写酰胺先导血浆 t½ = 30 min，表 3 写 248.25 min。"
                 "「代谢稳定性提升」的量级以表 3 为准但仍宜复核 SI。"),
    "AMIDE-20": ("A", ["kim2025"], None),
    "AMIDE-21": ("A", ["lampkin2021", "verma2018", "fiore2022", "ecker2022"],
                 "经典基团，列入只因本库确实缺失且 2021 年那篇量化了每个性质的走向。"
                 "本行的 TPSA −17 是承重主张，故一并挂上 Ecker et al., ACS Med. Chem. Lett. 2022 —— "
                 "默克在全库范围跑了酰胺/羧酸/酚等排体的配对分子对并**实测 EPSA**，"
                 "结论是若干被广泛使用的酰胺等排体在极性表面积上「几乎没有好处」。"
                 "**凡要按计算 TPSA 判断透膜收益的条目，都该先拿这篇校准。**"),
    "AMIDE-22": ("A", ["wrobleski2019", "dimartino2023"],
                 "BMS 原文书目经核、摘要已读，但摘要未提氘；CD3/非选择性代谢物的理由来自 "
                 "Nat. Rev. 综述正文（dimartino2023，开放获取，已读全文）。"),
    "KET-07": ("B", ["tan2025"],
               "一手论文、DOI 已核，但等排性主张建立在**计算性质与静电势图**上，"
               "作者措辞为「potential surrogates」；Nature Chemistry 付费、ChemRxiv 返 403，"
               "本库**未读到实测 logP / t½**，故不给数字、记 B。"),
    "KET-08": ("B", ["finkbeiner2020"],
               "J. Med. Chem. Perspective（综述），含原始配对数据但属示例性而非系统 MMP；"
               "本库经摘要读结论，表中测定值未核实。"),
    "EST-07": ("B", ["zhang2022"],
               "方法学论文：曲美布汀类似物无实测 ADME、无效价、无水解稳定性数据，"
               "代谢稳定性论证为机理推断。"),
    "FRNT-11": ("B", ["wu2021", "meanwell2018f"],
                "主锚点是 Acc. Chem. Res. 的 Account（综述），不是配对分子对论文。"),
    "HAL-15": ("A", ["rodriguez2020", "johnson2020"], None),
    "HAL-16": ("A", ["schneider2021", "dimartino2023"], None),
    "HAL-17": ("A", ["anderson2012"],
               "2012 年，在本库偏好窗口外；且 40 倍是**化合物层面**的数字，"
               "3k 与命中物 1 的差别不止二氟乙基，该基团是被牵连进来而非被单独分离。"),
    "ALK-11": ("B", ["eidam2018"],
               "一手论文确认该基团用于一个临床候选物，但 GSK3179106 被设计为**肠道限制**、"
               "刻意不做全身暴露，摘要无 Clint 数字 —— 这不是 CF3-tBu 降低肝清除的证明，故记 B。"),
    "RING-14": ("B", ["morgenthaler2007", "johnson2020"],
                "引文经 Crossref 核过（标题/作者/卷/页全对），但 pKa 增量是归属于该汇编的标准文献值，"
                "**本次未重读其表格**。若要让这些数字在设计决策上承重，先把表拉出来复核。"),
    "FLAT-22": ("A", ["wiesenfeldt2023"], "本库未读到 logP / 溶解度实测。"),
    "FLAT-23": ("A", ["wiesenfeldt2023"], "本库未读到 logP / 溶解度实测。"),
    "FLAT-24": ("B", ["adak2026", "diepers2024"],
                "书目/作者/摘要已核，正文未读到，**确切位号模式（2,3- 还是 1,2-）是推断**；"
                "「[2]梯烷 = 双环[2.2.0]己烷」的映射亦为按定义推断。投合成前请对 JACS 的 SI。"),
    "FLAT-25": ("A", ["smyrnov2023", "smyrnov2024"],
                "本库 SMILES 经规范秩对称性验证 1,5 模式唯一；但另一路独立检索因无法从付费正文"
                "确认环骨架而主动放弃给 SMILES —— 两路把握度不同，使用前宜再核。"),
    "FLAT-27": ("A", ["denisenko2023nc", "diepers2024"], None),
    "FLAT-28": ("A", ["macallister2026"], None),
    "FLAT-29": ("A", ["ren2026"],
                "该文 DOI 后缀形式异常（10.1002/anie.7845758），本库已直接向 Crossref 核实可解析、元数据吻合。"),
    "FLAT-30": ("A", ["smith2023", "fujiwara2024", "diepers2024"],
                "酮洛芬楔烷需约 100 倍浓度、反向区域异构体无活性这两点取自 Diepers & Walker 综述，"
                "属二手，本库未读原表。"),
    "FLAT-31": ("A", ["epplin2022", "diepers2024"],
                "作者自陈配对 ADME「所评价的各项参数没有可观察到的差异」—— 实测收益为零，理由纯几何。"),
    "LINK-08": ("A", ["letsios2026"], None),
    "FRNT-12": ("A", ["greenwood2025"],
                "本行只发 S-环丙基 SMILES：论文证明 S-甲基/S-苯基在 pH 1 下 3 天 40 °C 分解 82-95%，"
                "只有 S-环丙基/环丁基稳定。一条不带环丙基约束的通用 [1*]S(=N)[2*] 会主动误导人。"),
    "FRNT-13": ("B", ["deng2023"],
                "论文付费无 OA（OpenAlex: closed）。摘要称确立了 pKa 与 logD 的影响，"
                "但**本库未读到那些数值**，故本行不给任何数字。另：N-SF4CF3 水解不稳的说法来自"
                "未核实的 2025 ChemRxiv 预印本，按未确认处理。"),
    "ARYL-14": ("A", ["wallach2026"],
                "主张是多药理学 + 体内疗效，**不是 ADME 改善** —— 文中无 Se-vs-S 头对头 ADME 比较。"),
    "FRNT-14": ("B", ["giovannuzzi2024"],
                "晶体学与效价是一手且强，但本篇**完全没有 DMPK**（无 logD / 溶解度 / 微粒体 / hERG / 体内）。"),
    "FRNT-15": ("A", ["kazmi2023"], None),
    "FRNT-16": ("A", ["kazmi2023"],
                "该文正文一处表述本库核实为错误：写「FDA 批准的含硼药物无一口服」，"
                "而伊沙佐米（Ninlaro，2015）就是口服硼酸酯。引用该句前须改。"),
    "FRNT-17": ("A", ["liu2020", "krajnc2019"],
                "临床范围要写准：cUTI 三期 NCT03840148 已完成，但 VABP/HABP 三期 NCT06168734 为 WITHDRAWN。"
                "NDM-1 K224 变体耐药的说法来自二手来源（10.1128/aac.01332-23），本库未核实该 DOI。"),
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
    "FLAT-12": (
        "这一行错了三处，而且是本库自己的错，不是引文的错。"
        "（1）**骨架画错**：它名为「2,6-楔烷 (Cuneane)」，但 SMILES "
        "`[1*]C12C3C4C1C5C4C3C25[2*]` 的六个环全是四元环 —— 那是**立方烷**。"
        "真楔烷的环大小为 [3,3,4,4,5,5]。"
        "（2）**取代模式标错**：两个取代碳相隔 1 键（棱相邻），即 1,2-，不是 2,6-。"
        "（3）**因此向量类别也错**：1,2（棱）向量夹角约 80°，是**邻位**模拟，"
        "而本行挂在间位苯环下。Δ 性质与 3D 出口向量都是按立方烷算出来并发布的。"
        "原引文「Smith, Barbasiewicz / Uchiyama et al., J. Am. Chem. Soc. 2023」在第一轮审计中查无此文；"
        "现已查清它是真实论文 Smith et al., JACS 2023, 145, 16365（10.1021/jacs.3c03207）的讹误形式 —— "
        "行的**意图**是对的。"
        "替代：它实际画的那个结构现为 FLAT-22（1,2-立方烷，Nature 2023，10.1038/s41586-023-06021-8）；"
        "它**想要**的那个结构 —— 作间位苯环等排体的楔烷，正确区域化学是 1,3（134°）—— 现为 FLAT-30，"
        "引同一篇 Smith JACS 2023 加 Fujiwara Chem. Eur. J. 2024 的生物学评价。"
        "（另记：真正的 2,6-楔烷相隔 3 键、夹角约 164°，Smith 等提议它模拟的是"
        "双平伏式反式-1,4-环己烷，不是间位苯环 —— 所以就算骨架画对，这一行挂的位置也是错的。）"
    ),

}
