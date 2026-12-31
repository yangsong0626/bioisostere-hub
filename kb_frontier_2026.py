#!/usr/bin/env python3
"""
Frontier additions, 2026 swarm pass (41 rows).

Six parallel literature sweeps -- acidic groups, amide/ester/ketone, saturated
3D arene surrogates, heteroatom frontier (S/P/B/Se), metabolic soft-spot
blockers and fluorine pKa tuning, and linkers/conformational control -- each
required to return a primary paper, a Crossref-resolvable DOI, an RDKit-parsable
SMILES, a concrete reason the group earns a place next to what the library
already has, and an explicit failure mode. Every DOI below was then re-resolved
here before the row was written; every SMILES was canonicalized against all 174
existing rows, so no row here duplicates an existing (original, replacement)
pair.

Two rules this file follows that the earlier files did not:

  1. **No numeric claim that was not read.** Where the sweep could resolve a
     paper's bibliography but not its tables (paywall), the row says so in
     `cons` and carries no figures. FRNT-13 is the clearest case.

  2. **The failure mode is not optional.** Four of the six benzene-isostere
     papers report metabolic stability moving the WRONG way, and
     cuneane-sonidegib vs BCHep-sonidegib is the same drug, same position,
     opposite CLint direction. Those numbers are in `cons`, not omitted. A
     library that only shows wins gets closed after one use.

Tier is assigned in references.py by `evidence_for()`; `citation_keys` here is
the only link, so the DOI stays the single source of truth.
"""

FRONTIER_2026_KB = [

    # =========================================================================
    # 1. 羧酸 — 库里 20 个等排体，没有一个是「删掉电荷但保住氢键」的中性替换
    # =========================================================================
    {
        "id": "ACID-22", "category": "1. 羧酸 (-COOH)", "is_frontier": True,
        "original_name": "羧酸 (-COOH)", "original_smiles": "*C(=O)O",
        "replacement_name": "双(二氟甲基)甲醇 (-C(OH)(CHF2)2)",
        "replacement_smiles": "*C(O)(C(F)F)C(F)F",
        "goals": ["提透膜性/BBB", "阻断代谢"],
        "pka_note": "实测 pKa > 12 —— 生理 pH 下完全中性。这是电荷删除型替换，不是酸性替换",
        "exit_vector": "季碳中心带一个 OH 与两个 CHF2；OH 占据原羧基 C–OH 的位置，两个 CHF2 替代羰基氧的空间",
        "pros": "同一篇论文里做了配对分子对：母体酸 logD7.4 −2.13、PAMPA Pe 1.15E-7，"
                "换成本基团后 logD7.4 +1.46、Pe 1.01E-5（约 88 倍）、膜滞留 0.05→0.02。"
                "关键在于同篇论文里 HFIP（本库 ACID-16）实测 logD 3.04、膜滞留 0.171，"
                "而本基团拿到几乎相同的透膜性（1.01E-5 vs 1.20E-5）却少 1.6 个 log 的脂性、"
                "膜滞留低约 8 倍 —— 是「没有油腻、没有非特异结合的 HFIP」；"
                "由母体酸经酰氯 → 亲核二氟甲基化 → 氢解即得，试剂均为常规商品",
        "cons": "pKa > 12 意味着**不能用在靠羧酸盐桥结合的口袋里** —— 那里电荷本身就是药效团，"
                "换上去直接丢活性。只适合羧基实际是在当氢键供受体的场景（典型是中枢项目）。"
                "作者自陈：计算 pKa 对该系列偏离实测 1–1.7 个单位，计算 logD 对酚类偏离 >2 个单位，"
                "且**脂性不随氟数单调变化**（三氟甲基甲醇 logD 1.83 反而高于本基团的 1.46，偶极效应），"
                "所以不要靠数氟原子来预测。透膜性仅有 PAMPA，无细胞数据",
        "sa_difficulty": "易",
        "drug_case": "Alle 等（BMCL 2023）在 4-氨基苯丙酸模板上做配对分子对，给出 pKa / logD / PAMPA / 膜滞留全套实测",
        "citation_keys": ["alle2023", "ballatore2013"],
    },
    {
        "id": "ACID-23", "category": "1. 羧酸 (-COOH)", "is_frontier": True,
        "original_name": "羧酸 (-COOH)", "original_smiles": "*C(=O)O",
        "replacement_name": "α-(二氟甲基)甲醇 (-CH(OH)CHF2)",
        "replacement_smiles": "*C(O)C(F)F",
        "goals": ["提透膜性/BBB", "降cLogP"],
        "pka_note": "实测 pKa > 12，同样是电荷删除型替换",
        "exit_vector": "次甲基中心，一个 OH 一个 CHF2；比 ACID-22 少一个 CHF2，体积与脂性都更小",
        "pros": "同一组配对分子对里脂性最低的一个（logD7.4 0.92），而透膜性与 ACID-22 同档"
                "（Pe 1.03E-5，约 89 倍），膜滞留 0.015 为全系列最低。"
                "当 ACID-22 的 +1.46 已经偏油时，这是同一策略的「低脂版」；"
                "合成经硼烷还原 → DMP 氧化 → Wittig 二氟烯化 → 氢解，终产物有单晶（CCDC 2246686）",
        "cons": "与 ACID-22 同样 pKa > 12，盐桥口袋不可用。"
                "引入一个立体中心（ACID-22 的季碳没有），两个对映体需分离与分别评价。"
                "体积比羧基小，若口袋原本被羧基撑开，可能丢失接触面",
        "sa_difficulty": "中",
        "drug_case": "Alle 等（BMCL 2023）同篇：系列中 logD 最低、膜滞留最低的含氟甲醇",
        "citation_keys": ["alle2023"],
    },
    {
        "id": "ACID-24", "category": "1. 羧酸 (-COOH)", "is_frontier": True,
        "original_name": "羧酸 (-COOH)", "original_smiles": "*C(=O)O",
        "replacement_name": "N-酰基磺酰胺 (氨磺酰胺, -CONHSO2NR2)",
        "replacement_smiles": "*C(=O)NS(=O)(=O)N(C)C",
        "goals": ["专利突破", "降cLogP"],
        "pka_note": "酸性来自酰基与磺酰基之间的 NH，落在酰基磺酰胺区间；"
                "远端氮上的取代基可微调酸性 —— 但本篇未给实测 pKa",
        "exit_vector": "与酰基磺酰胺同构，但磺酰基上多一个氮，提供第二个取代向量",
        "pros": "合成故事是全库最强的一条：氟磺酰异氰酸酯（FSO2NCO）双击化学 ——"
                "**任意羧酸先酰胺化、再与任意胺做 SuFEx**，近定量收率，"
                "论文在 96 孔板上从一大批酸与胺直接建库，中间体 RCONHSO2F 可分离。"
                "也就是说，手上那个酸一步就能变成等排体。"
                "相比本库 ACID-02 酰基磺酰胺把远端位点浪费在一个甲基上，"
                "这里远端氮是**第二条多样性向量**；多出的氮也比烷基磺酰版本降 logD"
                "（本库片段模型 cLogP −1.07、TPSA 66.5 Å²）。建库后抗菌筛选对金葡菌与 MRSA 的 MIC 低至 6.25 µg/mL",
        "cons": "**这是方法学/建库论文，不是药化配对论文** —— 它声明 N-酰基磺酰胺是羧酸等排体，"
                "但没有给实测 pKa 或 logD 配对数据，性质主张是由酰基磺酰胺类推而来，不是本篇测的。"
                "化学证据等级高，性质证据等级低，卡片上必须分开写。"
                "酸性基团固有的透膜性问题依然存在",
        "sa_difficulty": "易",
        "drug_case": "Wang 等（Angew 2024）FSO2NCO 双击：羧酸 → N-酰基磺酰胺，96 孔板规模建库",
        "citation_keys": ["wang2024"],
    },
    {
        "id": "ACID-25", "category": "1. 羧酸 (-COOH)", "is_frontier": True,
        "original_name": "羧酸 (-COOH)", "original_smiles": "*C(=O)O",
        "replacement_name": "酰基磺酰亚胺酰胺 (Acyl sulfonimidamide)",
        "replacement_smiles": "*C(=O)NS(=O)(=NC)c1ccccc1",
        "goals": ["提透膜性/BBB", "专利突破"],
        "pka_note": "**实测 pKa 5.9–7.6**，由亚胺氮取代基与芳环共同调节 —— 这个窗口正是本行的意义所在",
        "exit_vector": "酰基磺酰胺骨架 + 手性硫 + 亚胺氮，两条独立的衍生化向量",
        "pros": "酰基磺酰胺（pKa ~4）与四氮唑（~4.9）在 pH 7.4 下完全电离，透膜性为此付了代价；"
                "pKa 5.9–7.6 则留有可用的中性分数，论文报告**透膜性中等到极高、且与 pKa 下降相关、"
                "外排比低到可忽略**，同时水溶性高。"
                "另带一个手性硫与两条多样性手柄 —— 酰基磺酰胺和四氮唑都给不了，"
                "所以这是拥挤酸性先导物周围干净的专利空间。"
                "与本库 FRNT-01 磺酰亚胺酰胺的区别要写清：那条是**中性**的磺酰胺替换，这条是**酸性**的羧酸替换",
        "cons": "2015 年的工作，在本库偏好的 2020–2026 窗口之外；**只有九个芳基化合物，无体内数据**。"
                "pKa 升高是双刃剑 —— 真正需要羧酸盐桥的口袋会损失离子强度。"
                "硫立体中心必须拆分。合成警告：对映富集的磺酰亚胺酰氟会被**氟离子消旋**，"
                "立体专一合成需用捕氟条件",
        "sa_difficulty": "中",
        "drug_case": "Borhade 等（ChemMedChem 2015）给出 pKa / logD / 代谢稳定性 / 血浆蛋白结合 / Caco-2 / 溶解度全套",
        "citation_keys": ["borhade2015"],
    },

    # =========================================================================
    # 2. 磷酸酯 — 库里只有 4 条，寡核苷酸 5' 端和磷酸酪氨酸都没覆盖
    # =========================================================================
    {
        "id": "PHOS-08", "category": "13. 磷酸酯等排体", "is_frontier": True,
        "original_name": "羧酸 / 磷酸过渡态", "original_smiles": "*C(=O)O",
        "replacement_name": "次膦酸 (-P(=O)(R)OH)", "replacement_smiles": "[1*]P(=O)([2*])O",
        "goals": ["专利突破", "阻断代谢"],
        "pka_note": "**单质子化**：只有一个可电离 OH，生理 pH 下带 −1；"
                "对比本库 ACID-11 膦酸在 pH 7.4 是**双负**（pKa2 ~6.5–7.5）",
        "exit_vector": "四面体磷，两个 C 取代 + 一个 OH；是羧酸过渡态的四面体模拟，且 P–C 键酶解惰性",
        "pros": "在膦酸（双负）和羧酸（单负、平面）之间补上缺的那一档："
                "**保住四面体几何与 P–C 水解惰性，电荷减半，去溶剂化代价大幅下降**。"
                "两篇独立一手文献支撑：次膦酸三肽 DG013A 对 ERAP1 低纳摩尔；"
                "次膦酸作为四面体过渡态模拟拿到对 TTLL8/TTLL10 微管聚甘氨酸化酶的低微摩尔抑制",
        "cons": "作者自己把两个失败模式写在前面：次膦酸肽骨架是「结合各类金属依赖肽酶的优势结构」"
                "（M1 家族内**广谱脱靶**），且「含高度带电的次膦酸基团」，被动透膜性存疑。"
                "合成上磷与相邻碳各有一个立体中心，次磷酸/H-亚膦酸酯化学虽成熟但立体控制难",
        "sa_difficulty": "难",
        "drug_case": "Wilding 等（BMCL 2021）立体选择性合成 ERAP1 次膦酸三肽；Zhuang 等（Chem. Commun. 2022）TTLL 聚甘氨酸化酶抑制剂",
        "citation_keys": ["wilding2021", "zhuang2022"],
    },
    {
        "id": "PHOS-09", "category": "13. 磷酸酯等排体", "is_frontier": True,
        "original_name": "磷酸单酯 (-OPO3H2)", "original_smiles": "*OP(=O)(O)O",
        "replacement_name": "(E)-乙烯基膦酸 (5'-VP)", "replacement_smiles": "*/C=C/P(=O)(O)O",
        "goals": ["阻断代谢"],
        "pka_note": "保留膦酸的双负电荷，生理 pH 下与天然 5'-单磷酸同电荷",
        "exit_vector": "把易被磷酸酶切掉的 5'-O–P 换成 C=C–P，几何上把膦酸放在原磷酸的位置；**烯烃构型是承重的**",
        "pros": "siRNA 的天然 5'-单磷酸是 Ago2 MID 口袋装载所必需的，体内被磷酸酶剥掉；"
                "5'-(E)-乙烯基膦酸是**不可水解的替代**。本库磷酸类只有 4 条，"
                "**寡核苷酸 5' 端这个场景完全没覆盖**，而它是一整个治疗模态的必需件。"
                "有已发表的碱不稳定（tBu-SATE）固相上柱法可装",
        "cons": "**Z 式不工作 —— 这是本行最重要的限制**，5'-VP 对烯烃构型敏感。"
                "作者的解法是同系化到 6'-乙烯基膦酸，E 与 Z 等效，"
                "即多一个亚甲基就能摆脱放大时的烯烃构型控制 —— 做规模时优先考虑 6' 版本。"
                "双负电荷意味着自由透膜无望，必须靠递送系统（GalNAc / LNP）",
        "sa_difficulty": "中",
        "drug_case": "Datta 等（Alnylam，Chem. Commun. 2025）：E 可以、Z 不行，6'-同系物令两者等效",
        "citation_keys": ["datta2025"],
    },
    {
        "id": "PHOS-10", "category": "13. 磷酸酯等排体", "is_frontier": True,
        "original_name": "磷酸单酯 (-OPO3H2)", "original_smiles": "*OP(=O)(O)O",
        "replacement_name": "方酸单酯 (O-Squaryl)", "replacement_smiles": "*OC1=C(O)C(=O)C1=O",
        "goals": ["提透膜性/BBB"],
        "pka_note": "乙烯基羧酸型酸性（方酸 OH），**单负**；而天然磷酸在 pH 7.4 是双负",
        "exit_vector": "平面四元环，O-连接保留了原磷酸酯的 O–C 连接方式",
        "pros": "用**单负的平面环**替换双负的磷酸，去溶剂化代价与电荷斥力都降低，"
                "作者引述方酸「已成为重要的磷酸等排体，据报道细胞透过性更好」。"
                "与本库 ACID-08 的区别必须写明：那条是 **N-连接**的方酰胺单酰胺，这条是 **O-连接**的单酯"
                "（本库片段模型 cLogP −1.00、TPSA 63.6、1 个 HBD）。"
                "方酸与方酸二酯都是商品，经二酯上的顺序亲核取代即可装上",
        "cons": "**失败模式直接来自论文本身**：放化收率仅 6.7 ± 2.5%；体外示踪剂摄取低（<0.3% ID/mg）；"
                "虽然移植瘤摄取能区分野生型与 TMPK 敲低的 HCT116，但该化合物"
                "「缺乏有效的组织滞留机制」，以现有形式不适合做增殖 PET 示踪剂。"
                "读法要准确：方酸**进去**比磷酸好，但没有被**扣住** —— "
                "凡是需要激酶把磷酸锁在细胞内的场景，这是精确的警告",
        "sa_difficulty": "易",
        "drug_case": "Brickute 等（RSC Adv. 2021）3'-[18F]FLT-5'-方酸单酯作为 5'-单磷酸等排体",
        "citation_keys": ["brickute2021"],
    },
    {
        "id": "PHOS-11", "category": "13. 磷酸酯等排体", "is_frontier": True,
        "original_name": "磷酸单酯 / 金属螯合酸", "original_smiles": "*OP(=O)(O)O",
        "replacement_name": "硫代方酰胺 (Thiosquaramide)", "replacement_smiles": "*NC1=C(O)C(=S)C1=O",
        "goals": ["专利突破"],
        "pka_note": "C=O → C=S **压低 NH 的 pKa**，同时把供体变「软」—— 这正是锌金属酶想要的",
        "exit_vector": "平面四元环，N-连接；C=S 把软供体指向金属中心",
        "pros": "机制上的推广价值大于这一个化合物：**硬的四面体磷酸模拟会过度螯合，"
                "中性方酰胺又结合不足**，把方酰胺的一个羰基换成硫代同时降低 NH 酸性并软化供体，"
                "落在锌金属酶要的那个点上。胸苷 5'-硫代方酰胺是该系列对锌依赖 DNA 修复核酸酶 SNM1A "
                "**最强**的抑制剂，优于 3'-方酸；紫外滴定对 Zn2+ 的结果解释了效价顺序；"
                "活性化合物的膜透过性有实测，「若干化合物显示出前景」",
        "cons": "硫代方酰胺比方酰胺更易氧化与水解 —— **本篇没有量化这一点**，但必须在卡片上写明。"
                "同篇还识别出一个 3'-N-羟基方酰胺（`*N(O)C1=C(O)C(=O)C1=O`），"
                "把乙烯基羧酸与羟肟酸样 N–OH 螯合向量结合起来，但它在定量 IC50 上**不在前二**，"
                "所以本库不单列（若要加应置于更低证据档）",
        "sa_difficulty": "中",
        "drug_case": "Berney 等（Bioorg. Med. Chem. 2021）SNM1A 核酸酶抑制剂系列中最强的一个",
        "citation_keys": ["berney2021"],
    },
    {
        "id": "PHOS-12", "category": "13. 磷酸酯等排体", "is_frontier": True,
        "original_name": "磷酸酪氨酸 (pTyr)", "original_smiles": "*OP(=O)(O)O",
        "replacement_name": "O-丙二酰基 (L-OMT)", "replacement_smiles": "*OC(C(=O)O)C(=O)O",
        "goals": ["专利突破"],
        "pka_note": "两个羧酸，生理 pH 下 −2，与天然磷酸酪氨酸同电荷但不含磷",
        "exit_vector": "**保留了真正磷酸酪氨酸的 O-连接**（芳基–O–CH(CO2H)2），"
                "两个羧酸落在原磷酸的位置；与本库 PHOS-02 的 C-连接丙二酸不同",
        "pros": "这是全批里对现有库最有行动意义的一条数据：把 L-OMT 装进多肽后能稳健结合 SHP2 的 "
                "**C-SH2** 结构域，而被广泛使用的模拟物**二氟亚甲基膦酸苯丙氨酸（F2Pmp，即本库 PHOS-01）"
                "在同一位点把结合完全消除**，作者据此指出 F2Pmp「不是 SH2 结构域的通用结合体，"
                "这挑战了既有认知」。所得 CSIP 肽稳定、选择性好、可透膜、无细胞毒。"
                "也就是说：**A 级不等于通用**，PHOS-01 在 C-SH2 上失效而本基团有效",
        "cons": "结果在多肽语境中、且只针对一个结构域（C-SH2）；"
                "OMT 仍是双负，透膜性是他们必须去证明的事而不是可以假设的事。"
                "作为 SPPS 砌块使用 —— 本库未核实商业库存，不要声称现货",
        "sa_difficulty": "中",
        "drug_case": "Kiani 等（ChemBioChem 2025）：L-OMT 结合 SHP2 C-SH2，而 F2Pmp 在同位点完全失效",
        "citation_keys": ["kiani2025"],
    },

    # =========================================================================
    # 3. 酰胺与肽键 — 库里有噁唑/噻唑/1,4-三氮唑，缺「保住供体」和「顺式」两档
    # =========================================================================
    {
        "id": "AMIDE-18", "category": "2. 酰胺与肽键", "is_frontier": True,
        "original_name": "仲酰胺 (-C(=O)NH-)", "original_smiles": "[1*]C(=O)N[2*]",
        "replacement_name": "N-氰基亚砜亚胺 (-S(=NCN)-)", "replacement_smiles": "[1*]S(=NC#N)[2*]",
        "goals": ["阻断代谢", "专利突破", "提高三维性"],
        "pka_note": "非碱性、非酸性的 S(IV) 叶立德；N–CN 氮是强氢键**受体**",
        "exit_vector": "硫为锥形（非平面），把平面酰胺换成三维中心；S–N 叶立德偶极强极化",
        "pros": "**多数酰胺等排体是受体降级，这一个是受体升级** —— 这是它独一无二的地方。"
                "作者用 1H NMR（按 pKa 归一的酰胺 NH 位移）与 FT-IR（酰胺 C=O 1660–1700 cm-1 与 "
                "N–H 3100–3400 cm-1 同时向低波数移动）证明 N–CN 氮接受分子内 N–H···N 氢键"
                "**比母体羰基更强**，也强于他们同时合成的配对亚砜、砜与磺酰亚胺类似物。"
                "系列中 PAMPA 透膜性最高；在 12.5 与 6.25 ppm 下对斜纹夜蛾与氯虫苯甲酰胺等效。"
                "合成一步：硫醚经 PhI(OAc)2 + 氰胺在 DMF、0 °C、1 h 亚胺化，高收率，"
                "**10 g 规模无需柱层析**；硫醚前体 4 步 41% 总收率，只用重结晶，已放大到 100 g",
        "cons": "亚胺化**只在 DMF 中有效**（MeCN 与二氯甲烷均失败），论文以脚注形式承认。"
                "作者自陈活性的透膜性/氢键解释是**假设**。NMR 位移对溶剂极性敏感。"
                "单一骨架、化合物数少，无 LC50，无 pKa / logP / 偶极实测值（logP 仅描述为「相对低」）。"
                "**论文全篇未涉及、但真实存在的风险：S(IV) 在体内被氧化为 S(VI)**",
        "sa_difficulty": "易",
        "drug_case": "Kang 等（RSC Adv. 2023）把氯虫苯甲酰胺的 C(=O)NHCH3 换成 S(=NCN)CH3，配对亚砜/砜/磺酰亚胺同时合成对比",
        "citation_keys": ["kang2023"],
    },
    {
        "id": "AMIDE-19", "category": "2. 酰胺与肽键", "is_frontier": True,
        "original_name": "仲酰胺 (-C(=O)NH-)", "original_smiles": "[1*]C(=O)N[2*]",
        "replacement_name": "2,4-二取代咪唑 (2,4-Imidazole)", "replacement_smiles": "[1*]c1[nH]cc([2*])n1",
        "goals": ["阻断代谢", "专利突破"],
        "pka_note": "环 NH 为氢键**供体**，吡啶型氮为受体且**碱性**（这是真实负债，见 cons）",
        "exit_vector": "平面芳香五元环；酰胺羰基碳成为环 C2，酰胺氮成为环氮，`[1*]` 在酰基一侧",
        "pros": "库里已有 2,4-噁唑与 2,4-噻唑，**咪唑是这个家族里唯一保住酰胺氢键供体（环 N–H）的**，"
                "同时多一个碱性受体氮。所以当噁唑/噻唑替换把活性做死、而供体正是承重那一个时，这是正解。"
                "定量上（神经降解素激活 A50，95% CI）：母体酰胺二肽 4.2 µM、拟肽酰胺先导 7.0 µM、"
                "咪唑 **2.0 µM** 与 2.9 µM —— 相对酰胺先导真实提升约 3.5 倍，Amax 282–318% vs 264%。"
                "小鼠血浆消除半衰期从 **248 min 升到 >1000 min**。"
                "合成是经典的酰胺→咪唑环化脱水：α-溴酮 → 乌洛托品 Delépine → α-氨基酮 → BOP 与酸偶联 → "
                "NH4OAc/AcOH 环化。**也就是先做出酰胺再把它关环，任何已有的酰胺 SAR 点都离等排体只有一步**",
        "cons": "**脑屏障透过性变差**：Pe（×10-3 cm/min）从酰胺先导 1.37 掉到 0.83、最好的那个咪唑只有 0.36；"
                "预测 CNS-MPO 从 5.0 降到 4.84 甚至更低；LLE 降到 3.72。"
                "脑匀浆稳定性也下降（181.6 → 106.3 / 108.6 min）。引入咪唑后东侧片段的 SAR 改变。"
                "全部为体外数据，**咪唑类无体内 PK**。"
                "**论文内部不一致，用前须核**：引言写酰胺先导血浆 t½ = 30 min，而表 3 写 248.25 min —— "
                "「代谢稳定性提升」这个标题在量级上是模糊的",
        "sa_difficulty": "易",
        "drug_case": "Rahman 等（ACS Med. Chem. Lett. 2024）神经降解素激活剂：咪唑把 A50 从 7.0 做到 2.0 µM，血浆 t½ 248→>1000 min",
        "citation_keys": ["rahman2024"],
    },
    {
        "id": "AMIDE-20", "category": "2. 酰胺与肽键", "is_frontier": True,
        "original_name": "顺式酰胺 (cis-amide)", "original_smiles": "[1*]C(=O)N[2*]",
        "replacement_name": "1,5-二取代-1,2,3-三氮唑 (cis-amide 模拟)", "replacement_smiles": "[1*]n1nncc1[2*]",
        "goals": ["阻断代谢", "专利突破"],
        "pka_note": "非酸非碱；N2/N3 为弱受体",
        "exit_vector": "**本库的 1,4-异构体模拟反式酰胺，1,5-异构体模拟顺式酰胺** —— "
                "完全不同的工具，而且是库存不足的那一个。两者分子式与 TPSA 完全相同（30.7），"
                "是一次纯几何改变、性质不变的 SAR 实验，干净得少见",
        "pros": "当结合构象是顺式时（苯胺类、N-烷基酰胺、脯氨酰样键）用它；"
                "或者把它当**证明靶点要哪个转子的阴性对照**。"
                "Kim 等在神经酰胺上做了配对的 1,4/1,5 两个异构体，用抗增殖、鞘磷脂合酶 1 代谢谱与对接，"
                "证明 **1,4（反式）重现生物活性构象而 1,5（顺式）不能** —— 一个干净的实验演示："
                "这一对读出的是转子偏好。两个异构体都是刚性的，转子被锁死，省掉酰胺的旋转熵。"
                "合成的妙处在于：**同一对叠氮 + 炔，CuAAC 给 1,4、RuAAC 给 1,5** —— "
                "酰胺等排体工具箱里最便宜的构象实验",
        "cons": "**在这篇里 1,5 是失活的那一臂** —— 论文的结论是反式才是神经酰胺的活性几何，"
                "所以本行的价值是**诊断工具**，不是效价改良，除非你的靶点确实结合顺式。"
                "综述独立指出 1,5-三氮唑的拟肽实例「稀少」，先例与可借鉴的 SAR 都比 1,4 系列少。"
                "三氮唑作为氢键供体与受体都明显**弱于**它替换掉的酰胺",
        "sa_difficulty": "中",
        "drug_case": "Kim 等（Chem. Asian J. 2025）神经酰胺配对 1,4/1,5 异构体：1,4 重现活性构象，1,5 不能",
        "citation_keys": ["kim2025"],
    },
    {
        "id": "AMIDE-21", "category": "2. 酰胺与肽键", "is_frontier": True,
        "original_name": "仲酰胺 (-C(=O)NH-)", "original_smiles": "[1*]C(=O)N[2*]",
        "replacement_name": "仲硫代酰胺 (-C(=S)NH-)", "replacement_smiles": "[1*]C(=S)N[2*]",
        "goals": ["阻断代谢", "提透膜性/BBB"],
        "pka_note": "N–H 比酰胺 N–H **酸性更强、是更好的供体**；硫是比羰基氧**更弱的受体**",
        "exit_vector": "C=S 键长约多 0.1 Å，旋转位垒**更高**；几何上近乎同形",
        "pros": "**反转的氢键谱**：这是库里唯一一个「保住（甚至加强）供体、同时主动删掉受体」的酰胺替换，"
                "与所有唑类的取舍方向相反。计算工作表明更高的旋转位垒"
                "「显著压缩两侧残基的构象空间」并抑制脯氨酰异构酶型的 C–N 旋转。"
                "抗蛋白酶是真的：环 RGD 大环中引入硫代酰胺给出**血清 t½ 36 h vs 西仑吉肽的 12 h**；"
                "硫代酰胺也能在可切位点阻断 DPP-4。"
                "仲硫代酰胺还能做**反式→顺式光开关**（叔/脯氨酰的不行），白送一个光学手柄。"
                "片段 TPSA 12.0 vs 酰胺 29.1 —— **形状几乎不变而 TPSA 降 17**，"
                "这是少有的酰胺等排体能提供的透膜杠杆。Lawesson 试剂或 P4S10 对现成酰胺一步即可",
        "cons": "硫代酰胺的氧化与水解稳定性都不如酰胺，并可被**脱硫**（代谢与操作上的双重负债 —— "
                "这正是它们极少进临床的标准原因，而这些结构论文没有解决它）。"
                "引入位置会扰动二级结构：把硫代酰胺放进 β-发夹的结构后果是**位点依赖**的。"
                "硫更大，紧口袋里有位阻冲突风险。专利空间老且拥挤。"
                "**诚实定位：这是经典基团，不是新发现**，列进来只因为库里确实没有、且 2021 年那篇量化了每个性质往哪动",
        "sa_difficulty": "易",
        "drug_case": "Lampkin & VanVeller（J. Org. Chem. 2021）量化氢键与几何效应；Verma 等（Chem. Sci. 2018）环 RGD 大环血清 t½ 36 h vs 12 h",
        "citation_keys": ["lampkin2021", "verma2018", "fiore2022", "ecker2022"],
    },

    # =========================================================================
    # 4. 酮与酯
    # =========================================================================
    {
        "id": "KET-07", "category": "4. 酮与羰基", "is_frontier": True,
        "original_name": "酮羰基 (-C(=O)-)", "original_smiles": "[1*]C(=O)[2*]",
        "replacement_name": "2,2-二氟氧杂环丁烷 (α,α-difluorooxetane)", "replacement_smiles": "[1*]C1C([2*])OC1(F)F",
        "goals": ["降cLogP", "提高三维性", "阻断代谢"],
        "pka_note": "α-位氟强烈钝化环氧的碱性，抑制质子化与酸介导开环 —— 正是普通氧杂环丁烷的已知失效模式",
        "exit_vector": "张力四元环保持形状；无供体、受体极弱（片段 TPSA 仅 9.2）；sp3 丰富、三维",
        "pros": "库里把氧杂环丁烷与偕二氟当成两条独立的羰基替换，**这一条是杂合体**，"
                "电子性质与两者都不同。等价地说，它是把 **β-内酯的 C=O 换成 CF2**，"
                "保住张力环形状与环氧的弱受体，同时剥掉氧杂环丁烷的碱性与开环负债。"
                "片段 TPSA 9.2 —— 这是**降极性**方向的羰基替换，与砜或氧化膦方向相反。"
                "合成是便宜的铜催化剂 + 商品二氟卡宾前体**直接插入环氧**，"
                "即从环氧化合物库而非含氟前体出发 —— 这正是以前做不出来的原因；"
                "环氧是整个行业最深的砌块池，TMSCF2Br / 溴二氟乙酸钠都是商品",
        "cons": "**诚实读法：等排性主张建立在计算性质与静电势图上**，论文自己的措辞是"
                "「*potential* surrogates」。虽有报道称脂性与代谢稳定性有实测，"
                "但 Nature Chemistry 付费、ChemRxiv 预印本返回 403，"
                "**本库未读到实际 logP / t½ 数值，定量比较视为未核实**。"
                "作者陈述其化学必须克服的普遍障碍 —— **张力诱导的开环与脱氟** —— "
                "这也正是化合物本身的稳定性风险。完全没有基于靶点的效价数据；这是方法学论文，不是药化战役",
        "sa_difficulty": "中",
        "drug_case": "Tan 等（Nature Chemistry 2025）催化二氟卡宾插入环氧，给出氧杂环丁烷/α,α-二氟氧杂环丁烷/β-内酯的并排静电势图",
        "citation_keys": ["tan2025"],
    },
    {
        "id": "KET-08", "category": "4. 酮与羰基", "is_frontier": True,
        "original_name": "酮羰基 / 砜 (-C(=O)-, -SO2-)", "original_smiles": "[1*]C(=O)[2*]",
        "replacement_name": "甲基氧化膦 (-P(=O)(CH3)-)", "replacement_smiles": "[1*]P(=O)(C)[2*]",
        "goals": ["提水溶性", "阻断代谢", "专利突破"],
        "pka_note": "**不可电离**；P=O 是比 C=O 或 S=O **强得多的氢键受体**",
        "exit_vector": "四面体磷，**彻底打破酰胺平面性**",
        "pros": "当羰基/砜的受体接触是承重的、但溶解度或代谢稳定性不够好时，这是那一招。"
                "Finkbeiner 等把氧化膦、膦酸酯与次膦酸酯与常见基团对标，"
                "并做了一系列**含磷伊马替尼类似物**来展示在真实骨架上的位移。"
                "结论原义：氧化膦**高极性，带来高溶解度与代谢稳定性，"
                "「偶尔以透膜性下降为代价」**。该基团在上市药中代表性极低，专利空间开阔。"
                "二级氧化膦（Me2P(O)H 及其同类）是商品，可在钯催化下与芳基卤偶联；"
                "Chemspace 有约 1520 个氧化膦集合，明确作为砜/磺酰胺替换建立",
        "cons": "**TPSA 会骗人**：片段 TPSA 17.1 比酰胺的 29.1 还低，"
                "严重低估 P=O 的真实极性 —— **分流这类基团要用 EPSA 或实测 logD，不要用 TPSA**。"
                "作者自己的警告是**透膜性下降**。上市药中极少携带此基团，"
                "毒性与 P-脱烷基代谢的先例都很少。"
                "**本篇是 J. Med. Chem. 的 Perspective（综述）**，虽含原始配对数据，但属示例性而非系统 MMP 研究；"
                "本库是经摘要读的结论，表中具体测定值未核实",
        "sa_difficulty": "中",
        "drug_case": "Finkbeiner 等（J. Med. Chem. 2020 Perspective）含磷伊马替尼类似物系列",
        "citation_keys": ["finkbeiner2020"],
    },
    {
        "id": "EST-07", "category": "3. 酯与氨基甲酸酯", "is_frontier": True,
        "original_name": "酯 (-C(=O)O-)", "original_smiles": "[1*]C(=O)O[2*]",
        "replacement_name": "四取代 gem-二氟烯醇醚", "replacement_smiles": "[1*]OC([2*])=C(F)F",
        "goals": ["阻断代谢", "专利突破"],
        "pka_note": "中性，**既不是供体也不是受体**",
        "exit_vector": "像羰基一样平面，C–F 偶极指向原来 C=O 孤对的方向；"
                "片段 TPSA 9.2 vs 酯键 26.3",
        "pros": "这是全批里最激进的一条，而且就是为**酯**准备的：它把受体整个删掉。"
                "酯酶切割需要一个亲电的酰基碳，而二氟烯醇醚**根本没有酰基碳**。"
                "Zhang 等就是在上市药上演示了这一点 —— "
                "**把曲美布汀酯的羰基定点换成 gem-二氟烯醇醚**，并后修饰了其他活性分子。"
                "氮版本（`[1*]N([2*])C(C)=C(F)F`，gem-二氟烯胺）是对应的酰胺替换。"
                "吸引力在于：**你偶联的是本来就要酰化的那个醇或胺** —— "
                "用三氟甲基酮 N-三氟甲磺酰腙做 X–H 直接 gem-二氟烯基化，开放体系，底物谱广，收率高。"
                "四取代成员的专利空间接近空白",
        "cons": "需要两套催化体系 —— 芳基腙用银、烷基腙必须用铑，铑的成本是放大问题。"
                "**这是方法学论文：曲美布汀类似物没有实测 ADME、没有效价、没有水解稳定性数据** —— "
                "上面的代谢稳定性论证是机理推断，不是实测。"
                "强酸下二氟烯醇醚可水解回酯/酰氟。"
                "**受体的丢失会杀死任何以羰基做氢键的 SAR，而对酯来说这很常见**",
        "sa_difficulty": "中",
        "drug_case": "Zhang 等（Chem. Eur. J. 2022）把曲美布汀酯的羰基定点替换为 gem-二氟烯醇醚",
        "citation_keys": ["zhang2022"],
    },

    # =========================================================================
    # 5. 代谢软点封堵与氟调 pKa
    # =========================================================================
    {
        "id": "FRNT-11", "category": "14. 硫(VI)/磷/硼/硅前沿", "is_frontier": True,
        "original_name": "酚羟基 / 巯基 / -SCF3", "original_smiles": "*O",
        "replacement_name": "二氟甲硫基 (-SCF2H)", "replacement_smiles": "*SC(F)F",
        "goals": ["阻断代谢", "提透膜性/BBB"],
        "pka_note": "S–CF2**H** 的质子弱酸性 —— 这使它是一个**亲脂性氢键供体**",
        "exit_vector": "二价硫上的二氟甲基；片段 TPSA 0.0",
        "pros": "保住一条酚会在葡萄糖醛酸化中丢掉的 HBD 向量。"
                "Shen 组 Account 原文：「通常被认为是亲脂性氢键供体，以及羟基/巯基的等排体」；"
                "相对 SCF3（本库 FRNT-10）则是「脂性更低、吸电子更弱、"
                "对酸碱环境稳定性更差……因而更易于调节药物分子的代谢稳定性」。"
                "本库片段模型对比 SCF3：−18 Da、cLogP −0.29。"
                "**这是库里已有 SCF3 那条的「可向下调」兄弟**。"
                "硫醇 + 二氟卡宾（TMSCF2Br、ClCF2H）是便宜路线；"
                "Account 收录五种后期引入试剂，含一个 18F 版本；ArSCF2H 砌块是商品",
        "cons": "同一篇 Account 说它**比 SCF3 对酸碱的化学稳定性更差** —— 制剂与货架期风险。"
                "二价硫本身就是软点，**S-氧化成亚砜/砜会生成新代谢物并摧毁这个 HBD**。"
                "脂性低于 SCF3，所以**买不到同样的 BBB 推力**。"
                "本行主锚点是 Account（综述），不是配对分子对论文",
        "sa_difficulty": "易",
        "drug_case": "Wu & Shen（Acc. Chem. Res. 2021）二氟甲硫基化试剂工具箱，含五种后期引入试剂",
        "citation_keys": ["wu2021", "meanwell2018f"],
    },
    {
        "id": "HAL-15", "category": "8. 卤素与小基团", "is_frontier": True,
        "original_name": "甲氧基 (-OCH3)", "original_smiles": "*OC",
        "replacement_name": "2,2,2-三氟乙氧基 (-OCH2CF3)", "replacement_smiles": "*OCC(F)(F)F",
        "goals": ["阻断代谢", "提透膜性/BBB"],
        "pka_note": "中性；保留醚氧的受体几何（OCF3 会把它丢掉）",
        "exit_vector": "β-CF3 钝化 α-CH2 对 CYP 夺氢的敏感性；"
                "补上本库 HAL-06（-OCHF2）与 HAL-07（-OCF3）之间缺的那一档",
        "pros": "O-脱烷基被减慢，而不必一路走到 OCF3（那样会丢掉 HBA 氧的几何）。"
                "在罗氏 γ-分泌酶调节剂项目里它被用作**「非常规的苯环等排体」**："
                "摘要陈述脂性、溶解度、**代谢稳定性**与血浆游离分数被同时平衡，"
                "而 **CNS 穿透所需的低 P-gp 外排得以保持**，且**降低芳香性避免了光毒性**。"
                "终点是临床候选物 **RO7101556**，体内有效。"
                "**一次退掉两个负债（代谢 + 光毒性）**是它的卖点。"
                "酚 + CF3CH2OTf，或与三氟乙醇钠做 SNAr；三氟乙氧基芳基砌块便宜且丰富",
        "cons": "约 +0.9 cLogP 与 +68 Da 是真实代价 —— 论文说三氟乙氧基还需进一步修饰来"
                "**重新平衡脂性与效价**，即它不是干净地掉进去的。"
                "O-脱烷基是被减弱而非被废除，且释放出的三氟乙醇本身是需要追踪的代谢物",
        "sa_difficulty": "易",
        "drug_case": "Rodríguez Sarmiento 等（J. Med. Chem. 2020）γ-分泌酶调节剂 RO7101556：三氟乙氧基作为非常规苯环等排体",
        "citation_keys": ["rodriguez2020", "johnson2020"],
    },
    {
        "id": "HAL-16", "category": "8. 卤素与小基团", "is_frontier": True,
        "original_name": "芳基甲氧基 (Ar-OCH3)", "original_smiles": "*OC",
        "replacement_name": "三氘代甲氧基 (-OCD3)", "replacement_smiles": "*OC([2H])([2H])[2H]",
        "goals": ["阻断代谢"],
        "pka_note": "与 OCH3 完全相同 —— cLogP 与 TPSA 一字不差，这正是重点",
        "exit_vector": "几何完全不变（+3.0 Da），唯一改变的是 C–H 键的断裂速率",
        "pros": "**这是全批最强的机理论据**。Nat. Rev. Drug Discov. 综述原文："
                "「**O-脱烷基是对氘代最敏感的反应，其次是酰胺 N-脱烷基与烷基氧化。"
                "反之，胺 N-脱烷基是最不敏感的转化，而芳环羟化不受 H→D 取代影响**」。"
                "所以 OCD3 是**氘最该花的地方** —— 赔率严格优于本库已有的 C-CD3 那条（HAL-05，烷基氧化，第三档）。"
                "先例是氘代丁苯那嗪（2017 年首个 FDA 批准的氘代药），"
                "两个软点上的氘让活性 α/β-HTBZ 代谢物抗 CYP2D6 O-脱烷基；"
                "母体丁苯那嗪的问题正是 CYP2D6 O-去甲基导致亚治疗浓度、需每日三次给药。"
                "**硬临床数据**：合用稳态帕罗西汀（强 CYP2D6 抑制剂）时，"
                "氘代丁苯那嗪代谢物暴露仅升高 1.2× Cmax / 1.8× AUC（α-HTBZ）、"
                "2.1× / 5.6×（β-HTBZ）、1.6× / 3.0×（总量），「低于此前丁苯那嗪的报道值」。"
                "CD3I 是商品氘池试剂，酚 + CD3I/K2CO3 即可",
        "cons": "**代谢转移/分流** —— 综述明确点名：封住一个软点会把氧化引到别处。"
                "而且 DDI 数据的诚实读法是：氘代**减弱但没有去除**对 CYP2D6 的依赖"
                "（帕罗西汀下 β-HTBZ 的 AUC 仍有 5.6×）。"
                "综述还说 DKIE 的幅度**「无法先验预测」**，需要 C–D 断裂至少部分是限速步 —— "
                "**这是一个必须实测、不能设计出来的赌注**",
        "sa_difficulty": "易",
        "drug_case": "氘代丁苯那嗪：强 CYP2D6 抑制下代谢物暴露升高幅度低于母体丁苯那嗪的历史报道",
        "citation_keys": ["schneider2021", "dimartino2023"],
    },
    {
        "id": "AMIDE-22", "category": "2. 酰胺与肽键", "is_frontier": True,
        "original_name": "N-甲基酰胺 (-C(=O)NHCH3)", "original_smiles": "*C(=O)NC",
        "replacement_name": "N-三氘代甲基酰胺 (-C(=O)NHCD3)", "replacement_smiles": "*C(=O)NC([2H])([2H])[2H]",
        "goals": ["阻断代谢"],
        "pka_note": "与 N-甲基酰胺完全相同",
        "exit_vector": "几何完全不变（+3.0 Da）",
        "pros": "**这是氘的「选择性」用法，不是暴露量用法 —— 一个代表性不足的、不同的论据**。"
                "地夫可替尼（deucravacitinib，BMS-986165，2022 年 FDA 批准，首个 de novo 设计的氘代药）"
                "的 CD3 就在酰胺氮上。综述原文：途径 =「酰胺 N-脱烷基」，目的 ="
                "**「避免生成非选择性代谢物」**；"
                "「氘代避免了一个非选择性代谢物的生成，保住了母体药对 TYK2 相对 JAK 家族其他成员的极高特异性」。"
                "**N-去甲基代谢物本会是一个泛 JAK 抑制剂** —— 氘代保护的是整个假激酶(JH2)策略赖以成立的同工酶窗口。"
                "酰胺 N-脱烷基在上述 DKIE 敏感度排序里位列**第二**，赔率不错。"
                "CD3NH2·HCl 是商品，标准酰胺偶联即可",
        "cons": "同样有分流风险。一个值得写进库的范围限制：氘对**芳环羟化毫无帮助**、"
                "对**胺（而非酰胺）N-脱烷基帮助极小** —— "
                "所以「把 N-甲基**胺**氘代」这个看上去很顺手的动作是这一招里最弱的版本，而库的使用者一定会去试。"
                "**本库的溯源说明**：BMS 原文的书目经 Crossref 核过、摘要已读，"
                "但摘要本身未提氘；CD3/非选择性代谢物这条理由来自 Nat. Rev. 综述的正文",
        "sa_difficulty": "易",
        "drug_case": "地夫可替尼：酰胺氮上的 CD3 阻断 N-去甲基，避免生成泛 JAK 的非选择性代谢物",
        "citation_keys": ["wrobleski2019", "dimartino2023"],
    },
    {
        "id": "RING-14", "category": "10. 饱和脂环与含氮环", "is_frontier": True,
        "original_name": "N-甲基叔胺 (-N(CH3)-)", "original_smiles": "*N(C)C",
        "replacement_name": "N-(2,2,2-三氟乙基)胺", "replacement_smiles": "*N(C)CC(F)(F)F",
        "goals": ["阻断代谢", "专利突破"],
        "pka_note": "**β-氟是药化里最可预测的 pKa 旋钮**。氟乙胺阶梯："
                "乙胺 10.7 → 2-氟乙胺 ~9.0（Δ −1.7）→ 2,2-二氟乙胺 ~7.5（Δ −3.2）→ "
                "2,2,2-三氟乙胺 ~5.7（Δ −5.0），**每个 β-氟约 −1.7**；"
                "每多隔一个碳衰减约 8–10 倍（γ-F ≈ −0.6，δ-F ≈ −0.2）",
        "exit_vector": "**本库完全没有 N-氟烷基胺行** —— RING-02/12/13 氟化的是**环**，"
                "那是不同的合成问题与不同的出口向量",
        "pros": "一次编辑同时买到三样：pKa 降到 ~6.3 以下把阳离子两亲物带出磷脂沉积区间；"
                "hERG 亲和力随 pKa 与 logD 同降；CF3 还顺带钝化 α-CH2 对 N-脱烷基的敏感性。"
                "**需要约 1–1.5 个单位而不是一个悬崖时，二氟版本（`*N(C)CC(F)F`）才是第一次该试的**。"
                "许多 N-(2,2,2-三氟乙基)哌啶与哌嗪砌块是商品",
        "cons": "最大的一个：**凡是质子化胺在做盐桥的地方都会丢效价** —— "
                "降 5 个单位意味着配体在生理 pH 下是中性的，离子接触直接消失；这是本编辑失败的标准方式。"
                "也会取消溶酶体捕获与胺驱动的水溶性。α-CH2 是被钝化，不是惰性。"
                "CF3CH2I/Br 是差的亲电体，要用 CF3CH2OTf 或三氟乙醛半缩醛还原胺化，或酰胺化后还原。"
                "**本库刻意标注的溯源问题**：引文经 Crossref 核过（标题/作者/卷/页全对），"
                "但上面的 pKa 增量是归属于该汇编的标准文献值，**本次未重读其表格** —— "
                "若要让这些数字在设计决策上承重，请先把论文的表拉出来复核",
        "sa_difficulty": "中",
        "drug_case": "Morgenthaler 等（ChemMedChem 2007）胺碱性汇编：氟乙胺阶梯是 β-氟调 pKa 的标准标定曲线",
        "citation_keys": ["morgenthaler2007", "johnson2020"],
    },
    {
        "id": "HAL-17", "category": "8. 卤素与小基团", "is_frontier": True,
        "original_name": "芳基甲基 (Ar-CH3)", "original_smiles": "*C",
        "replacement_name": "1,1-二氟乙基 (-C(CH3)F2)", "replacement_smiles": "*C(C)(F)F",
        "goals": ["阻断代谢"],
        "pka_note": "中性；片段 TPSA 0.0",
        "exit_vector": "偕二氟**彻底移除苄位 C–H**，同时保留甲基的空间占位，"
                "且比完整 CF3 加的脂性更少；补上本库 HAL-09(-CH3)、HAL-12(-CHF2)、HAL-04(-CF3) 之间缺的那一档"
                "（库里只有端基 CF2H 与全氟乙基 HAL-13，没有单碳 CF2-烷基行）",
        "pros": "**有一个绑在真实优化上的实测代谢稳定性数字**：UT-B 尿素转运体系列里最好的化合物 3k "
                "带 4-(1,1-二氟乙基)苯磺酰基，IC50 = 23 nM（小鼠）/ 15 nM（人），"
                "且**体外代谢稳定性相对 HTS 命中物 1 提升约 40 倍**，"
                "后续在小鼠体内蓄积于肾与尿、降低最大尿浓度。"
                "对应芳基甲基酮的脱氧氟化（DAST / Deoxo-Fluor / XtalFluor-E）即得；"
                "4-(1,1-二氟乙基)苯基与吡啶基砌块是商品",
        "cons": "**那 40 倍是化合物层面的数字，不是基团层面的数字**。"
                "3k 与 1 的差别不止二氟乙基，论文是经一个 11 member 的定向小库到达的 —— "
                "所以这个基团是被牵连进来的，不是被单独分离出来的。"
                "卡片上必须这么标，否则使用者会读成「CF2CH3 买到 40 倍」。"
                "另：脱氧氟化收率低且放大不愉快；这是 2012 年的论文，在本库偏好窗口之外",
        "sa_difficulty": "中",
        "drug_case": "Anderson 等（J. Med. Chem. 2012）UT-B 抑制剂 3k：IC50 23/15 nM，体外代谢稳定性相对 HTS 命中物约 40 倍",
        "citation_keys": ["anderson2012"],
    },
    {
        "id": "ALK-11", "category": "9. 烷基与支链基团", "is_frontier": True,
        "original_name": "叔丁基 (-tBu)", "original_smiles": "*C(C)(C)C",
        "replacement_name": "1,1,1-三氟-2-甲基丙-2-基 (CF3-tBu)", "replacement_smiles": "*C(C)(C)C(F)(F)F",
        "goals": ["阻断代谢"],
        "pka_note": "中性；片段 TPSA 0.0",
        "exit_vector": "**保住季碳**与近乎相同的 A 值几何 —— 本库叔丁基替换里扰动最小的一个",
        "pros": "库里用 ALK-03（1-甲基环丙基）、ALK-04/ALK-10（氧杂环丁烷）、ALK-05（1-CF3-环丙基）、"
                "ALK-06（SiMe3）、ALK-09（gem-二甲基甲醇）、ALK-02（BCP）覆盖叔丁基，"
                "**但没有「一个甲基换成 CF3」这个一对一直换**，而它是其中破坏性最小的选项。"
                "CF3 不能被羟化，于是主代谢位点被封住，而叔丁基当初被选中的季碳形状保留。"
                "开发证据：该基团出现在临床候选物 **GSK3179106** 中 —— "
                "首创的肠道限制型 RET 激酶抑制剂（IBS 适应症），**RET IC50 = 0.3 nM**，体内有效，"
                "该系列为效价、选择性与**致突变性**同时优化",
        "cons": "**七条里代谢证据最弱的一条，卡片上必须直说**：GSK3179106 是被**设计成肠道限制**的，"
                "即刻意不做全身暴露，所以这篇论文**不是** CF3-tBu 降低肝清除的证明，"
                "摘要也没有给 Clint 数字。它只确认该基团用在一个临床候选物里，仅此而已。"
                "化学上它还比 tBu 多 **+0.55 cLogP 与 +54 Da** —— 拿代谢负债换了脂性负债；"
                "氧杂环丁烷那两行（ALK-04/ALK-10）在 logP 上是反方向走的，通常是更好的第一次尝试。"
                "合成瓶颈在 CF3 旁边建季碳（Ruppert–Prakash 加成后脱氧，或三氟甲基酮双甲基化）",
        "sa_difficulty": "难",
        "drug_case": "GSK3179106：首创肠道限制型 RET 抑制剂（IBS），RET IC50 0.3 nM，携带 CF3-叔丁基",
        "citation_keys": ["eidam2018"],
    },

    # =========================================================================
    # 6. 苯环 3D 等排体 — 邻位是最缺的那一半（约占 API 的 12%）
    # =========================================================================
    {
        "id": "FLAT-22", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "邻位苯环 (1,2-Phenylene)", "original_smiles": "[1*]c1ccccc1[2*]",
        "replacement_name": "1,2-二取代立方烷 (1,2-Cubane)", "replacement_smiles": "[1*]C12C3C4C5C3C1([2*])C5C42",
        "goals": ["提高三维性", "阻断代谢", "专利突破"],
        "pka_note": "全碳笼，电子中性；不改变相邻基团的酸碱性",
        "exit_vector": "立方烷的**棱**向量对。本库计算（40 构象 MMFF94 最低能）："
                "两取代碳间距 1.51 Å、取代基首原子间距 3.46 Å、夹角 **80.0°**；"
                "参照苯环邻位 1.41 / 3.15 Å / 68.1° —— 真实但适度的过冲",
        "pros": "立方烷是所有笼中与苯环几何最接近的一个，这是它的棱向量版本。"
                "Nature 那篇的定位：此前药物设计中的立方烷全都「仅作为单取代或对位取代苯环的替代」，"
                "而该工作「实现了邻位、间位与对位取代苯环的理想等排替换」。"
                "张力带来高 C–H 键能 → 代谢稳定性",
        "cons": "**合成难**：由环丁二烯前体构建，1,2 这个取代模式还特别需要**光解 C–H 羧化**。"
                "交叉偶联历史上被金属催化的价键异构化（立方烷→楔烷）挡住，"
                "该文用铜（慢氧化加成/快还原消除）解决了 C–N、C–C(sp3)、C–C(sp2)、C–CF3。"
                "JACS 的梯烷论文独立称 1,2-立方烷「结构上理想……但其应用受限于相对冗长的合成」。"
                "**本库未读到 logP / 溶解度实测**",
        "sa_difficulty": "难",
        "drug_case": "Wiesenfeldt 等（Nature 2023）通用立方烷合成：首次实现邻位/间位/对位苯环的立方烷等排替换",
        "citation_keys": ["wiesenfeldt2023"],
    },
    {
        "id": "FLAT-23", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "间位苯环 (1,3-Phenylene)", "original_smiles": "[1*]c1cccc([2*])c1",
        "replacement_name": "1,3-二取代立方烷 (1,3-Cubane)", "replacement_smiles": "[1*]C12C3C4C5C3C1C5([2*])C42",
        "goals": ["提高三维性", "阻断代谢", "专利突破"],
        "pka_note": "全碳笼，电子中性",
        "exit_vector": "立方烷的**面对角线**向量对。本库计算：2.13 Å / 4.59 Å / **110.2°**；"
                "参照苯环间位 2.39 / 5.07 Å / 120.7° —— 匹配良好，略有压缩",
        "pros": "**间位替代是这个领域稀缺的那一半**。与 1,2 版本相比合成**更容易**："
                "由「一个方便的环丁二烯前体」获得，不需要 1,2 所需的光解 C–H 羧化。"
                "同样的张力/代谢稳定性论据",
        "cons": "立方烷→楔烷的金属催化异构化竞争依然存在；路线长度仍是障碍。"
                "**本库未读到 logP / 溶解度实测**",
        "sa_difficulty": "难",
        "drug_case": "Wiesenfeldt 等（Nature 2023）同篇：1,3 模式由环丁二烯前体直接获得",
        "citation_keys": ["wiesenfeldt2023"],
    },
    {
        "id": "FLAT-24", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "邻位苯环 (1,2-Phenylene)", "original_smiles": "[1*]c1ccccc1[2*]",
        "replacement_name": "cis-2,3-二取代[2]梯烷 (双环[2.2.0]己烷)", "replacement_smiles": "[1*]C1C([2*])C2CCC12",
        "goals": ["提高三维性", "专利突破"],
        "pka_note": "全碳，电子中性",
        "exit_vector": "**本批里邻位匹配最好的一个**（本库计算）：1.55 Å / 3.21 Å / **64.2°**，"
                "参照苯环邻位 68.1°。**顺式相对构型是承重的，不是装饰** —— "
                "反式非对映体给出 119.8°，那是间位样的",
        "pros": "邻位取代环约占 API 的 12%，且是最难替换的。"
                "论文把 [2]梯烷确立为「简化的 1,2-二取代立方烷类似物」，"
                "合成了活性化合物的**配对分子对**并「比较其物理化学性质以及生化与细胞活性」。"
                "合成为「多功能砌块的克级合成」，工业界合作者来自 SpiroChem AG —— 预示砌块供应在路上",
        "cons": "**本库核实到的疑点**：该文的书目/作者/摘要已核，但正文未读到，"
                "所以**确切的位号模式（2,3- 还是 1,2-）是推断**。"
                "有一篇独立的 Enamine 预印本明确报道「2,3-二取代梯烷」并嵌入沙利度胺与奥沙米特，"
                "但那是**预印本，按本库规则不算一手文献**。"
                "另外「[2]梯烷 = 双环[2.2.0]己烷」这个映射是按定义（n = 稠合环丁烷数）推断的，无文献原文背书。"
                "**投合成前值得花十分钟对一下 JACS 的 SI**",
        "sa_difficulty": "中",
        "drug_case": "Adak 等（JACS 2026）把 [2]梯烷确立为邻位苯环等排体，做了活性化合物的配对分子对",
        "citation_keys": ["adak2026", "diepers2024"],
    },
    {
        "id": "FLAT-25", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "邻位苯环 (1,2-Phenylene)", "original_smiles": "[1*]c1ccccc1[2*]",
        "replacement_name": "星烷-1,5 (双降金刚烷)", "replacement_smiles": "[1*]C12CC3CC1([2*])CC3C2",
        "goals": ["提高三维性", "专利突破"],
        "pka_note": "全碳笼，电子中性",
        "exit_vector": "二甲酯的单晶显示它是「邻位二取代苯环的**最优**饱和等排体，"
                "**在取代基呈共面拓扑时**」—— 共面这个限定词正是它区别于其他褶皱邻位笼的地方。"
                "本库计算与之吻合：1.62 Å / 3.24 Å / **63.5°**（苯环邻位 68.1°）",
        "pros": "Org. Lett. 的后续工作称它「在拓扑精确性上优于现有的邻位等排体」，"
                "并展示了该笼在多种反应体系中的稳定性。"
                "**合成是本批邻位选项里规模最好的一个 —— 单次可做到 50 g**："
                "八氢并环戊二烯-2,5-二羧酸二甲酯（DMOD）经锂化后碘氧化的氧化环化，"
                "由正确的立体异构体出发几乎定量",
        "cons": "**路线被立体化学卡住**：endo,endo-顺式 DMOD 只给「不想要的」Claisen 环化产物，"
                "只有 exo,endo-顺式与 exo,exo-顺式可用 —— 所以上游的非对映控制是真实成本。"
                "**本库未读到 logP / 溶解度实测**。"
                "需要注意的分歧：另一路独立检索也找到了星烷，但因为无法从付费正文确认环骨架而**主动放弃**给出 SMILES；"
                "本行采用的 SMILES 经规范秩对称性验证了 1,5 模式的唯一性，但两路把握度不同，使用前宜再核一次",
        "sa_difficulty": "中",
        "drug_case": "Smyrnov 等（Chem. Eur. J. 2023 / Org. Lett. 2024）星烷-1,5-二羧酸二甲酯多克级合成，X-ray 确认共面邻位拓扑",
        "citation_keys": ["smyrnov2023", "smyrnov2024"],
    },
    {
        "id": "FLAT-26", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "邻位苯环 (1,2-Phenylene)", "original_smiles": "[1*]c1ccccc1[2*]",
        "replacement_name": "1,2-二取代双环[1.1.1]戊烷 (1,2-BCP)", "replacement_smiles": "[1*]C12CC(C1)C2[2*]",
        "goals": ["提高三维性", "专利突破"],
        "pka_note": "全碳笼，电子中性",
        "exit_vector": "桥头 + 相邻桥碳。本库计算：1.56 Å / 3.67 Å / **98.9°**，"
                "明显宽于梯烷/星烷 —— **这是较松的邻位模拟，为合成便利而选，不为几何保真而选**",
        "pros": "库里只有 1,3-BCP（对位，FLAT-01）、1-BCP（ALK-02）与 2,2-二氟-BCP（NOVEL-08）。"
                "这一条把药化里采用度最高的那个笼变成**邻位**替代 —— "
                "**最大化复用现有的 BCP 经验、SAR 直觉与供应链**。"
                "论文称这些是「此前**几乎无法获得**的 1,2-二取代双环[1.1.1]戊烷 —— 邻位苯环的饱和类似物」。"
                "合成为 KOtBu/I2/CO2 对环状烯基胺的环化（氮杂系列可放大到 20 g）"
                "**结合氮删除策略**切掉那个氮：2-氮杂双环[2.1.1]己烷 → 氮删除 → 1,2-BCP，"
                "从烯基胺起算老实说约 4–6 步",
        "cons": "该文的**生物学验证做在 2-氮杂双环[2.2.2]辛烷上（本库已有）**，"
                "1,2-BCP 在文中只是一个**合成可及性结果** —— **本库未找到它的任何实测性质**。"
                "氮删除多一步、试剂贵。几何上偏宽，若邻位夹角是承重的，先试梯烷或星烷",
        "sa_difficulty": "中",
        "drug_case": "Stashkevych 等（Angew 2025）经氮删除获得此前几乎无法获得的 1,2-二取代 BCP",
        "citation_keys": ["stashkevych2025"],
    },
    {
        "id": "FLAT-27", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "邻位苯环 (1,2-Phenylene)", "original_smiles": "[1*]c1ccccc1[2*]",
        "replacement_name": "1,5-二取代-2-氧杂双环[2.1.1]己烷 (ortho oxa-BCH)",
        "replacement_smiles": "[1*]C12OCC(C1)C2[2*]",
        "goals": ["降cLogP", "提水溶性", "提高三维性"],
        "pka_note": "醚氧为弱受体；不引入可电离中心",
        "exit_vector": "X-ray 出口向量图对比邻位苯基（缬沙坦、替米沙坦）：r = 1.56–1.57 Å、d ≈ 3.6 Å、"
                "**|θ| ≈ 80°**（芳环 7–8°、1,3-BCP 58°、BCH ~75°）—— **邻位模拟里最三维的一个**，"
                "且作者指出其 φ 角比更早的等排体**更接近苯基**。"
                "注意与本库 FLAT-04 的区别：那条是同一个核的**对位**向量，这条是**邻位**向量",
        "pros": "回报在 logD 而不在几何：氟唑菌酰羟胺 logD **3.5→2.8**、溶解度 **25→155 µM**；"
                "啶酰菌胺 logD **3.6→2.7**、溶解度 **11→152 µM**、人肝微粒体 CLint **26→3** µL/min/mg。"
                "四个配对分子对的 cLogP 平均降约 1 个单位。"
                "**这是邻位家族里把脂性问题一起解决掉的那个版本**",
        "cons": "**洛美他派那一对两个轴都走反了**：溶解度未变，CLint **55→87**。"
                "两个杀菌剂类似物在低浓度下抗真菌效价下降，且**全碳 BCH 类似物更强**"
                "（对轮枝镰孢 MIC 0.031 vs 0.250 mg/mL）—— 加氧不是免费的。"
                "化合物以外消旋体测试。合成偏难：368 nm + 二苯甲酮、4:1 dr，"
                "主异构体只能靠结晶分离（柱层析失败），20 个底物中只有约一半能干净结晶；"
                "**二烯前体在硅胶上与储存时都会分解**",
        "sa_difficulty": "难",
        "drug_case": "Denisenko 等（Nature Chemistry 2023）2-氧杂双环[2.1.1]己烷作为邻位苯基饱和等排体，四个农药/药物配对分子对",
        "citation_keys": ["denisenko2023nc", "diepers2024"],
    },
    {
        "id": "FLAT-28", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "间位苯环 (1,3-Phenylene)", "original_smiles": "[1*]c1cccc([2*])c1",
        "replacement_name": "1,3-二取代金刚烷 (1,3-Adamantane)", "replacement_smiles": "[1*]C12CC3CC(C1)CC([2*])(C3)C2",
        "goals": ["提水溶性", "提高三维性"],
        "pka_note": "全碳笼，电子中性",
        "exit_vector": "论文自己的几何：取代基夹角 **109°**、内部距离 **2.5 Å**、外部 **4.3 Å**，"
                "「与间位芳环取代模式相当吻合」。本库独立计算 2.52 Å / **110.4°**，与之几乎一致",
        "pros": "**合成性/证据比是本批最好的一条**：起点是 **1,3-金刚烷二羧酸，便宜的商品原料**；"
                "关键单酯「2 步克级、无需柱层析」；衍生化走 LMCT 脱羧偶联（Cu(OTf)2 或 Fe(OTf)3，390 nm）"
                "外加 Giese、Minisci、酰胺偶联、酯化 —— **不需要从头合成笼**。"
                "实测配对分子对：一个已知 β-肾上腺素激动剂与其金刚烷类似物相比，"
                "「**溶解度**（CAD 动力学溶解度）与**游离分数**（血清白蛋白结合）均显著改善」。"
                "这还是**第一个能在两个向量上各带一个杂原子取代位点的间位芳环等排体**（C–N/C–O）。"
                "先例：已有 8 个金刚烷类药物获批",
        "cons": "**作者自陈代谢稳定性没有改善** —— 「两个化合物在肝细胞与微粒体中都表现出相似的代谢不稳定性、"
                "高周转」，并明确承认不知道芳环是不是元凶。"
                "LMCT 偶联对**路易斯碱性杂环耐受差**（金属配位），虽然非碱性的如噻吩磺酰胺可以。"
                "金刚烷是**亲脂**核 —— **买到的是形状与溶解度，不是更低的 logP**",
        "sa_difficulty": "易",
        "drug_case": "MacAllister 等（Chem. Sci. 2026，GSK 合作）β-肾上腺素激动剂金刚烷类似物：溶解度与游离分数显著改善，但代谢稳定性未改善",
        "citation_keys": ["macallister2026"],
    },
    {
        "id": "FLAT-29", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "间位苯环 (1,3-Phenylene)", "original_smiles": "[1*]c1cccc([2*])c1",
        "replacement_name": "2,4-二取代双环[2.1.1]己烷 (2,4-BCH)", "replacement_smiles": "[1*]C1CC2([2*])CC1C2",
        "goals": ["提高三维性", "专利突破"],
        "pka_note": "全碳，电子中性",
        "exit_vector": "本库计算：2.31 Å / 4.89 Å / **125.9°** —— 间位匹配良好（苯环间位 120.7°）",
        "pros": "该论文真正的贡献是 **1,2,4-三取代** BCH（三向量：`[1*]C12CC([3*])(CC1[2*])C2`），"
                "而**本库四个二取代 BCH 模式之外完全没有三取代芳环等排体**，"
                "1,2,4-三取代苯环在药物里又极常见 —— 本行先把其中尚缺的二取代对（2,4）收进来。"
                "全批里生物学最强的一条：**BCH-奥拉帕利与 BCH-氟唑帕利**「在一组癌细胞系中保持与奥拉帕利相当的强活性"
                "（**在乳腺与肝细胞中增强**），且 **BCH-奥拉帕利的优选对映体在 PARP1 抑制上超过奥拉帕利**」。"
                "合成为光催化跨环官能团迁移（TFGM），室温、**专一顺式选择性**、官能团耐受广",
        "cons": "**对映体有差别 —— 只有优选对映体超过奥拉帕利**，所以这个骨架带着平面芳环没有的手性负担。"
                "多步序列（TFGM → 环化 → 偶联）。**本库未读到 logP / 溶解度实测**。"
                "该文 DOI 后缀形式异常（`10.1002/anie.7845758`），但本库已直接向 Crossref 核实可解析、元数据吻合",
        "sa_difficulty": "中",
        "drug_case": "Ren 等（Angew 2026）BCH-奥拉帕利：优选对映体 PARP1 抑制超过奥拉帕利，乳腺与肝细胞中活性增强",
        "citation_keys": ["ren2026"],
    },
    {
        "id": "FLAT-30", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "间位苯环 (1,3-Phenylene)", "original_smiles": "[1*]c1cccc([2*])c1",
        "replacement_name": "1,3-二取代楔烷 (1,3-Cuneane)", "replacement_smiles": "[1*]C12C3C4([2*])C3C1C5C4C25",
        "goals": ["提高三维性", "提水溶性", "专利突破"],
        "pka_note": "全碳笼；论文实测该系列羧酸 pKa 基本不动（苯 3.84 / 立方烷 3.96 / 楔烷 3.99）",
        "exit_vector": "计算出口向量角 **134°**、CH2OH···CH2OH 碳间距 **5.23 Å**（间位芳环约 120°）。"
                "姊妹区域化学 **2,6-二取代楔烷** 给出 164° / 5.77 Å，"
                "被提议作为**双平伏式反式-1,4-环己烷**的刚性模拟 —— 那是另一个槽位，"
                "因为反式环己烷的出口向量是平行的、夹角无定义。楔烷 14 的 X-ray 给出 176°（计算 169°）",
        "pros": "**全碳核是很大的溶解度杠杆**，而 pKa 几乎不动：苯 logP 2.02 / 溶解度 1.38 mM，"
                "立方烷 0.02 / 148.8 mM，楔烷 0.72 / **209.8 mM** —— "
                "楔烷脂性低于苯、但比立方烷**更脂也更溶**，坐在两者之间。"
                "合成**从立方烷一步**：Ag(I) 催化重排，区域化学由电子效应控制"
                "（两个吸电子基 → 2,6-楔烷；更富电子的立方烷 → 1,3-楔烷）",
        "cons": "**失败数据很强，而且是论文自己报的**：楔烷-索尼德吉类似物在**两个种属里代谢都更差** —— "
                "人肝微粒体 CLint/t½ 20/70 → **76/19**，鼠 26/53 → **61/23**，"
                "作者明确拿它与 BCHep-索尼德吉的相反走向作对比。"
                "**同一个药、同一个位置、相反的结果 —— 3D 核不可互换**。"
                "该类似物的溶解度低于检测下限，logP 由 4.26 升到 4.74。"
                "据 Diepers & Walker 综述（二手，本库未读原表）：酮洛芬楔烷需约 **100 倍**浓度才抑制 COX-2，"
                "且反向区域异构体**完全无活性**。整体难度还受制于立方烷本身难做",
        "sa_difficulty": "难",
        "drug_case": "Smith 等（JACS 2023）Ag(I) 催化立方烷→楔烷；Fujiwara 等（Chem. Eur. J. 2024）1,3-楔烷作间位苯环的生物学评价",
        "citation_keys": ["smith2023", "fujiwara2024", "diepers2024", "eaton1970"],
    },
    {
        "id": "FLAT-31", "category": "6. 苯环3D等排体(逃离平面)", "is_frontier": True,
        "original_name": "间位苯环 (1,3-Phenylene)", "original_smiles": "[1*]c1cccc([2*])c1",
        "replacement_name": "cis-2,6-二取代[2]梯烷", "replacement_smiles": "[1*]C1CC2CC([2*])C12",
        "goals": ["提高三维性"],
        "pka_note": "全碳，电子中性",
        "exit_vector": "**二面角 θ ≈ 30°，坐在平面芳环（0°）与 BCP（58°）/ BCH（~75°）/ "
                "oxa-BCH（~80°）之间 —— 这是唯一一个能让你「滴定离面多远」的条目**。"
                "**反式**异构体是另一个槽位：一个构象锁死、不能翻环的反式-1,3-环己烷",
        "pros": "补上离面程度阶梯里缺的那一档。d、r、φ2、φ3 其余参数与苯环相近，"
                "所以它是一次几乎只改一个变量的几何实验。"
                "合成：高烯丙基格氏试剂加成到肉桂醛 → 敏化 [2+2]（规模用流动光化学）→ DMP 氧化 → "
                "重氮酮 → 365 nm Wolff 重排 → 酯，约 5–6 步到砌块，百毫克级",
        "cons": "**对使用者要诚实的一条**：作者自己对配对分子对 ADME（梯烷-马扎哌汀 vs 马扎哌汀；"
                "溶解度、透膜性、大鼠肝微粒体 CLint、logP）的结论是"
                "**「所评价的各项参数没有可观察到的差异」** —— 即实测收益为**零**，"
                "本行的理由纯粹是几何，而且数据集很小。"
                "另：两个酸衍生的氧化还原活性酯在脱羧交叉偶联下**开环**；"
                "若干衍生化给出无法分离的非对映体混合物；"
                "论文自身对 Wolff 步骤究竟是 endo 还是 anti 占优**前后不一致**。"
                "流动光化学长时间运行的灯冷却是瓶颈",
        "sa_difficulty": "中",
        "drug_case": "Epplin 等（Nat. Commun. 2022）[2]梯烷作间位芳环与刚性化环己烷；配对 ADME 无可观察差异",
        "citation_keys": ["epplin2022", "diepers2024"],
    },

    # =========================================================================
    # 7. 连接子
    # =========================================================================
    {
        "id": "LINK-08", "category": "12. 连接子 (Linker)", "is_frontier": True,
        "original_name": "柔性 PEG / 烷基 PROTAC 连接子", "original_smiles": "[1*]CCOCCOCC[2*]",
        "replacement_name": "丁-1,3-二炔-1,4-二基 (BADY 连接子)", "replacement_smiles": "[1*]C#CC#C[2*]",
        "goals": ["专利突破"],
        "pka_note": "中性；片段 TPSA 0.0",
        "exit_vector": "4 个原子（本库已有的 -C≡C- 只有 2 个），"
                "且**唯一剩下的自由度就是一个二面角** —— 这是它在连接子里独一无二的地方",
        "pros": "在 BRD4 降解剂（JQ1 + 来那度胺/CRBN）上实测：**DC50 35 nM 与 36 nM，"
                "而柔性连接子的 MZ1 是 200 nM** —— 强 5 倍以上。"
                "SPR 协同性 **α = 31.1**（三元 KD 58 nM、二元 KD 1810 nM），三元复合物 t½ = 81 s —— "
                "短而刚的连接子带来强正协同。"
                "构象论证在这里是**被执行的，不是被断言的**：因为二炔二面角是唯一不确定的自由度，"
                "他们枚举了 **36 个等间隔构象**并把 BRD4 与 CRBN 对齐到每一个上、剔除碰撞 —— "
                "一个 PEG 连接子不允许的、可处理的三元复合物搜索。"
                "附带没人能给的好处：二炔在 **~2200 cm-1** 是拉曼标签，落在细胞静默窗（1800–2800 cm-1）内，"
                "**不加任何标记**就能用受激拉曼散射成像",
        "cons": "LS4（酯出口向量）只给出**部分**降解效果、DC50 98 nM —— **出口向量仍然主导**。"
                "受激拉曼成像需要**低微摩尔**浓度，远高于药理区间。"
                "三元复合物是建模的，不是解出来的。"
                "二炔自带明显的化学稳定性与反应性代谢物问题，而**论文没有触及**。"
                "合成为 Cadiot–Chodkiewicz 偶联，两例分别 63% 与 33%，且两个配体都必须给出芳基出口向量",
        "sa_difficulty": "中",
        "drug_case": "Letsios 等（RSC Chem. Biol. 2026）BRD4 降解剂：DC50 35/36 nM vs MZ1 的 200 nM，SPR α = 31.1",
        "citation_keys": ["letsios2026"],
    },

    # =========================================================================
    # 8. 杂原子前沿 — 硫的碱性阶梯与硼的路易斯酸性旋钮
    # =========================================================================
    {
        "id": "FRNT-12", "category": "14. 硫(VI)/磷/硼/硅前沿", "is_frontier": True,
        "original_name": "砜 / 亚砜 / 磺酰亚胺", "original_smiles": "[1*]S(=O)(=O)[2*]",
        "replacement_name": "NH-亚砜亚胺 (S-环丙基硫亚胺)", "replacement_smiles": "*S(=N)C1CC1",
        "goals": ["提水溶性", "降cLogP", "专利突破"],
        "pka_note": "**实测 pKaH 9.9–11.0**（S-Me 9.9、S-cPr 10.1、S,S-二芳基 10.1 与 10.9、N-Me 11.0），"
                "对比**磺酰亚胺 2.4–2.5** —— 碱性高出 6 个以上对数单位，"
                "把一个中性氢键受体变成落在叔胺区间的可质子化中心。"
                "**库里没有第二个 S(VI)/S(IV) 基团能做这件事**",
        "exit_vector": "S(IV)，亚砜与磺酰亚胺之间缺的那一档；带一个手性硫与一个氮向量（砜给不了）",
        "pros": "**logD 直接塌掉**：S-Me 系列亚砜 1.9 / 砜 2.3 / 磺酰亚胺 1.5 → **硫亚胺 0.5**；"
                "二芳基系列 2.8 / 3.3 / 2.4 → **1.0**。相对砜 ΔlogD −1.0 到 −2.3。"
                "**血浆蛋白结合下降是被低估的那个收益**：伊马替尼系列 93.1%（硫亚胺）"
                "vs 95.8 / 97.5 / 98.2%（磺酰亚胺/亚砜/砜）；hNE 系列 58.1% vs 64.0 / 68.3 / 83.3%。"
                "溶解度 hNE 类似物 114 µg/mL 为系列最高。"
                "微粒体稳定性很高、肝细胞清除低；伊马替尼硫亚胺的肝细胞清除显著低于其亚砜、砜与磺酰亚胺类似物。"
                "合成为对硫醚的 NH 转移（氨基甲酸铵 / PhI(OAc)2），S-环丙基硫醚便宜，无危险试剂",
        "cons": "**两个承重的失败模式 —— 这个基团只在一种取代模式下可开发**。"
                "（1）**透膜性是杀手**：「多数情况下 Caco-2 透膜性很低」，常比亚砜/砜/磺酰亚胺更差；"
                "简单片段 Papp 6 与 28 ×10-6 cm/s，但**伊马替尼类似物 <0.1、外排比 27**，hNE 类似物 <0.5，"
                "PAMPA 0.005–0.046。这是拿透膜性换溶解度与 PPB —— 口服 CNS 不可用，静脉或高剂量外周靶点可以。"
                "（2）**化学稳定性完全由取代基决定**：S-甲基与 S-苯基会烂"
                "（pH 1 下 82% 分解、pH 7.4 下 20%，3 天 40 °C；另一个 pH 10 下 97%；hNE 的 S-Me 类似物 pH 1 下 95%），"
                "**只有 S-环丙基 / S-环丁基稳定**（pH 1/4/7.4/10 分别 5 / <0.1 / 1 / 10%）。"
                "**所以本行只发 S-环丙基的 SMILES —— 一条不带环丙基约束的通用 `[1*]S(=N)[2*]` 会主动误导人。**"
                "（3）N-取代通常毁掉它：N-酰基降低微粒体稳定性；N-苯基微粒体稳定性差、肝细胞清除高、pH 1 下 80% 分解；"
                "N-CN 在 pH 1 下 72%。"
                "（4）**S-氧化成磺酰亚胺是真实代谢途径**：人肝细胞中三个类似物 <5%，"
                "但伊马替尼类似物在**小鼠约 30%** —— 种属依赖，会干扰小鼠 PK/PD。"
                "（5）构型稳定性多数情况下没问题（五个化合物 pH 1–10、24 h 不消旋）**但非普适** —— 一个 N-酰基类似物在 pH 1 下消旋",
        "sa_difficulty": "中",
        "drug_case": "Greenwood 等（J. Med. Chem. 2025）硫亚胺物理化学与体外参数全景：伊马替尼与 hNE 两个配对系列",
        "citation_keys": ["greenwood2025"],
    },
    {
        "id": "FRNT-13", "category": "14. 硫(VI)/磷/硼/硅前沿", "is_frontier": True,
        "original_name": "五氟化硫 (-SF5)", "original_smiles": "*S(F)(F)(F)(F)F",
        "replacement_name": "三氟甲基四氟-λ6-硫烷基 (-SF4CF3)", "replacement_smiles": "*S(F)(F)(F)(F)C(F)(F)F",
        "goals": ["提透膜性/BBB", "专利突破"],
        "pka_note": "强吸电子，可压低相邻胺的 pKa（hERG、磷脂沉积）**而不增加极性**；"
                "**本库未读到该文报告的实测 pKa / logD 数值，故此处不给数字**",
        "exit_vector": "S(VI) 六配位；把 SF5 的一个顶端氟换成 CF3。片段 TPSA 0.0",
        "pros": "库里已有 SF5，这是它脂性更高、吸电子更强的升级版 —— "
                "一个**零 TPSA 成本**的脂性/吸电子旋钮。"
                "该文还解出了反式-SF4CF3 对甲苯磺酸酯的单晶，显示一个不寻常的构象，"
                "即该基团会偏置相邻的二面角",
        "cons": "**本批八条里最弱的一条，本库刻意保留但不给任何数字**。"
                "论文付费且无开放获取版本（OpenAlex 显示 closed），"
                "**摘要称「确立了 CF3SF4 基团对一个标准胺的 pKa 与 log D 的影响」，但本库没有读到那些数值** —— "
                "在有人把 PDF 拉出来之前不要引用具体数字。"
                "**合成难**：需要 SF4/CF3SF4Cl 化学衍生的砌块，非商业常规，含危险氟化硫试剂，基本只有一个实验室在做。"
                "这是物理有机性质论文，不是药化论文，**完全没有生物学**。"
                "另有 2025 年 ChemRxiv 预印本报告 N–SF4CF3 键水解不稳，只应考虑 C-连接版本 —— "
                "**该预印本本库未核实，按未确认处理**",
        "sa_difficulty": "难",
        "drug_case": "Deng 等（J. Org. Chem. 2023）确立 CF3SF4 对标准胺 pKa 与 logD 的影响，并解出反式对甲苯磺酸酯单晶",
        "citation_keys": ["deng2023"],
    },
    {
        "id": "ARYL-14", "category": "7. 芳环与杂芳环", "is_frontier": True,
        "original_name": "噻吩-2-基 / 苯基", "original_smiles": "*c1cccs1",
        "replacement_name": "硒吩-2-基 (Selenophen-2-yl)", "replacement_smiles": "*c1ccc[se]1",
        "goals": ["专利突破", "提透膜性/BBB"],
        "pka_note": "中性芳香杂环；Se 比 S 更大、极化率高得多",
        "exit_vector": "保持噻吩的形状，同时抬高脂性并重塑 π 表面 —— **是真正的效价/选择性旋钮，不是空换**",
        "pros": "一次刻意做成系列的硫族元素行走（2-呋喃 → 2-/3-噻吩 → 2-硒吩），"
                "在 diphenidine 骨架上做，并把硒吩（SePP）一路带到体内。"
                "SePP 显示良好的多药理学（大鼠前脑 NMDAR 结合 + 人 DAT/NET/SERT 抑制）、"
                "**小鼠 PK 中脑穿透良好**，并在 **10 mg/kg 腹腔给药下阻止 Fmr1 敲除小鼠的听源性惊厥、"
                "且不损害运动协调**。用分子体积、tPSA、静电表面、Stockholder 电荷与诱导契合对接做了合理化。"
                "专利空间接近处女地。硒吩、2-溴硒吩与硒吩-2-硼酸都是商品",
        "cons": "**主张是多药理学 + 疗效，不是 ADME 改善** —— "
                "文中没有 Se-vs-S 的头对头 ADME 比较，所以**不要写「改善代谢稳定性」**。"
                "硒的营养/毒性窗口很窄，硒醇代谢物可氧化还原循环；**无慢性毒理**。"
                "只有一个骨架。有机硒的臭味与操作问题要注意，试剂比硫贵",
        "sa_difficulty": "中",
        "drug_case": "Wallach 等（J. Med. Chem. 2026）SePP：含硒多药理学分子，10 mg/kg 阻止 Fmr1 敲除小鼠听源性惊厥",
        "citation_keys": ["wallach2026"],
    },
    {
        "id": "FRNT-14", "category": "14. 硫(VI)/磷/硼/硅前沿", "is_frontier": True,
        "original_name": "苯并氧杂硼戊环 (Benzoxaborole)", "original_smiles": "*c1ccc2c(c1)COB2O",
        "replacement_name": "苯并氧硼杂环己烯 (Benzoxaborinine)", "replacement_smiles": "*c1cccc2c1OCCB2O",
        "goals": ["专利突破"],
        "pka_note": "硼的路易斯酸性是这一族的药效团本身；本行是五元环的一碳同系物",
        "exit_vector": "**重点不在环大小，在晶体学**：hCA I 与 hCA II 加合物显示苯并氧硼杂环己烯"
                "保持与配对苯并氧杂硼戊环**相同的锌结合模式**，但在活性位点中采取**不同的取向** —— "
                "这是一个「同锚点 / 新出口向量」工具",
        "pros": "本库 FRNT-04 是五元苯并氧杂硼戊环（他伐硼罗/克立硼罗/ganfeborole 那一家）。"
                "在被重度专利覆盖的苯并氧杂硼戊环版图里，同锚点换取向意味着**新 SAR 与新鲜专利空间**。"
                "效价也拿到了：7-芳基(硫)脲基苯并氧硼杂环己烯抑制 **hCA IX 与 XII 低于 65 nM**，"
                "最好的化合物在缺氧条件下对人黑色素瘤细胞的抗增殖活性优于 SLC-0111。"
                "合成为 ex novo 路线，标准硼酸酯关环，无危险操作",
        "cons": "**本篇完全没有 DMPK** —— 无 logD、溶解度、微粒体、hERG，无体内数据。"
                "环扩大可能在紧口袋里失配：在 Hall 的研究里，类似的六元他伐硼罗模拟物对白色念珠菌 "
                "MIC 8–16 µM，而他伐硼罗是 1 µM。硼的通用负债（氧化脱硼、质子脱硼）适用",
        "sa_difficulty": "中",
        "drug_case": "Giovannuzzi 等（J. Med. Chem. 2024）hCA I/II 加合物晶体：同锌结合模式、不同活性位点取向；hCA IX/XII <65 nM",
        "citation_keys": ["giovannuzzi2024"],
    },
    {
        "id": "FRNT-15", "category": "14. 硫(VI)/磷/硼/硅前沿", "is_frontier": True,
        "original_name": "苯并氧杂硼戊环 / 萘环-酞嗪酮", "original_smiles": "*c1ccc2c(c1)COB2O",
        "replacement_name": "苯并氧氮杂硼 (环状肟硼酸酯)", "replacement_smiles": "*c1ccc2c(c1)C=NOB2O",
        "goals": ["提水溶性", "专利突破"],
        "pka_note": "**实测硼 pKa 5.5**（水相磷酸缓冲液，3–4% DMSO），"
                "对比苯并氧杂硼戊环（他伐硼罗核）**7.4** 与苯并二氮杂硼 **>14** —— "
                "三个骨架在路易斯酸性上跨越 8 个以上对数单位",
        "exit_vector": "环 **N–O**（与 FRNT-16 的 N–N 构成构造上的近亲）",
        "pros": "**异常的透膜机制**：Caco-2 A→B ≈ 35、B→A ≈ 4，**外排比 ~0.1 —— 表观主动摄入**，"
                "作者归因于 OAT/OATP 对阴离子的摄取，回收率 83–94%。"
                "一个被主动摄入的硼类骨架很少见，值得追。"
                "**血浆蛋白结合低**：约 **30%**（苯并二氮杂硼与酮亚胺版本 ≥90%，他伐硼罗文献值 66%）。"
                "溶解度接近 400 µM 的检测上限。"
                "固体态 **>2 年**无 NMR 可检测分解（酮亚胺版本 >5 个月），湿 DMSO 中 >1 个月仍 >99% —— "
                "**这回答了硼杂环最常被提出的那个质疑**。"
                "抗菌上给出对白色念珠菌/MRSA/大肠杆菌的低微摩尔 MIC。"
                "合成为 2-甲酰基/2-酰基芳基硼酸酯与 NH2OH 的三步缩合",
        "cons": "**人肝细胞稳定性差**：醛亚胺 %Q_H **>75%**，与他伐硼罗同档（而苯并二氮杂硼与本骨架的酮亚胺"
                "低于检测下限 36.1%、>3 h 稳定）—— **DMPK 不是由硼单独决定的**。"
                "**实验室里的大麻烦**：低 pKa 使它电离并配位路易斯碱，"
                "**同时搞砸衍生化与纯化**（而高 pKa 的苯并二氮杂硼能上 Suzuki、Chan–Lam 与酰胺化）—— "
                "这个实际差别决定了药化团队到底能迭代哪一个。"
                "在奥拉帕利等排体上（酞嗪酮 C=O 换成 B–OH）本骨架 **>1000 nM**，而苯并二氮杂硼 0.12 µM。"
                "半硼酸通用负债：**结合二醇与糖类**（作者专门跑了茜素红 S 染料置换糖结合实验，"
                "因为异常紧的糖蛋白结合会是脱靶负债）、B–OH 与醇交换",
        "sa_difficulty": "中",
        "drug_case": "Kazmi 等（J. Med. Chem. 2023）半硼萘类：pKa 5.5、PPB ~30%、Caco-2 外排比 ~0.1 表观主动摄入、固体 >2 年稳定",
        "citation_keys": ["kazmi2023"],
    },
    {
        "id": "FRNT-16", "category": "14. 硫(VI)/磷/硼/硅前沿", "is_frontier": True,
        "original_name": "酞嗪酮羰基 / 萘环 / 喹啉", "original_smiles": "*c1ccc2c(c1)COB2O",
        "replacement_name": "苯并二氮杂硼 (2,3,1-型，环状腙硼酸酯)", "replacement_smiles": "*c1ccc2c(c1)C=NNB2O",
        "goals": ["专利突破", "阻断代谢"],
        "pka_note": "**实测硼 pKa > 14** —— 比苯并氧氮杂硼（5.5）高 8 个以上对数单位，"
                "两个看起来几乎一样的环把苯并氧杂硼戊环（7.4）**从两侧夹住**。"
                "注意与本库 NOVEL de novo 行「1,3,2-二氮杂硼」的区别：那是 N–B–N 连接方式，这是 **2,3,1 的 B–N–N**",
        "exit_vector": "环 **N–N**；部分芳香性，保留 π–π 接触",
        "pros": "**碳基羰基可以被 B–OH 替换的证明**：奥拉帕利等排体把酞嗪酮 C=O 换成 B–OH，"
                "苯并二氮杂硼给出 **PARP2 IC50 0.12 µM**（苯并氧氮杂硼 >1000 nM；奥拉帕利 PARP1 0.51 nM / PARP2 0.13 nM）。"
                "**一个羰基→硼的替换拿到亚微摩尔，是真结果**，而 pKa 解释了这个分裂："
                "部分芳香的苯并二氮杂硼保住 π–π 接触，非芳香的苯并氧氮杂硼既丢了它也丢了 Gly429 氢键。"
                "**人肝细胞稳定性好**：低于检测下限 36.1%、>3 h 稳定。"
                "Caco-2 Papp ≈ **30 ×10-6 cm/s 双向、外排比 1（无外排）**。溶解度接近 400 µM 上限。"
                "**合成易**，且非酸性的本骨架**耐受后期 Suzuki–Miyaura、Chan–Lam 与酰胺化** —— "
                "决定了它是这一对里药化团队真能迭代的那个。固体 >2 年稳定",
        "cons": "**pKa > 14 意味着它做不了共价/配位的丝氨酸或 tRNA-二醇结合** —— "
                "这正是它在模拟他伐硼罗时失败的原因（**MIC > 128 µM**）；"
                "它是萘环/喹啉/酞嗪酮的**形状与 π 等排体，不是共价弹头**。"
                "血浆蛋白结合 ≥90%（苯并氧氮杂硼只有约 30%）。奥拉帕利等排体整体丢了约 10^3 的效价。"
                "半硼酸通用负债同样适用（结合二醇/糖、B–OH 与醇交换）。"
                "**另：该文正文有一处本库核实为错误的表述** —— 它写「目前 FDA 批准的含硼药物没有一个是口服给药的」，"
                "而伊沙佐米（Ninlaro，2015 年批准）就是口服的硼酸酯。引用该句前须改",
        "sa_difficulty": "易",
        "drug_case": "Kazmi 等（J. Med. Chem. 2023）奥拉帕利硼等排体：酞嗪酮 C=O → B–OH 给出 PARP2 IC50 0.12 µM",
        "citation_keys": ["kazmi2023"],
    },
    {
        "id": "FRNT-17", "category": "14. 硫(VI)/磷/硼/硅前沿", "is_frontier": True,
        "original_name": "硼酸 (-B(OH)2)", "original_smiles": "*B(O)O",
        "replacement_name": "双环环状硼酸酯 (Bicyclic boronate)", "replacement_smiles": "*C1Cc2ccccc2OB1O",
        "goals": ["阻断代谢", "专利突破"],
        "pka_note": "硼坐在 **sp3 碳**上并经芳基–O 拴回，是**预组织好的四面体过渡态**构象",
        "exit_vector": "与本库 FRNT-05 硼酸、以及苯并氧杂硼戊环都不同："
                "**几何预组织**正是它买到的那个能力",
        "pros": "这种预组织让它做到无环硼酸做不到的事：**同时抑制丝氨酸型与金属型 β-内酰胺酶**，"
                "包括临床上决定性的 MBL —— NDM-1 与 VIM-1/2。"
                "taniborbactam 被描述为**首个进入临床开发的泛谱 β-内酰胺酶抑制剂**。"
                "**本批临床分量最重的一条**：头孢吡肟/taniborbactam **完成了复杂性尿路感染三期试验 "
                "NCT03840148（本库按 ClinicalTrials.gov API 核实状态为 COMPLETED）**，另有六项完成的一期研究。"
                "同一个环状硼酸酯思路的单环版本 vaborbactam 已随 Vabomere 获 FDA 批准",
        "cons": "**耐药已经被绘出来**：据报道 taniborbactam 对 NDM-1 的 K224 变体失效"
                "（二手来源引 10.1128/aac.01332-23，**本库未核实该 DOI**，使用前请确认）。"
                "**仅静脉给药**。"
                "**临床故事比「三期项目」窄**：VABP/HABP 三期 **NCT06168734 为 WITHDRAWN**（本库经试验 API 核实）。"
                "α-酰胺基硼酸酯是亲电的，可能广谱结合丝氨酸/苏氨酸/半胱氨酸水解酶，"
                "选择性必须被证明而不能假设。"
                "合成为 Matteson 同系化/不对称硼化来建 α-酰胺基硼酸酯，需频哪醇或 MIDA 保护",
        "sa_difficulty": "难",
        "drug_case": "Taniborbactam（VNRX-5133）：首个进入临床开发的泛谱 β-内酰胺酶抑制剂，cUTI 三期完成（NCT03840148）",
        "citation_keys": ["liu2020", "krajnc2019"],
    },
]
